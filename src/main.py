"""Apify Actor entry point for SEC Form 4 Insider Buying & Selling API (EDGAR)."""
from __future__ import annotations

import asyncio
import datetime as dt
from typing import Any

import httpx
from apify import Actor

from .parser import (
    build_efts_query,
    build_sec_filing_url,
    build_xml_urls,
    extract_filename,
    filter_unseen,
    matches_filters,
    parse_form_4_xml,
    tx_dedup_key,
)

EFTS_URL = "https://efts.sec.gov/LATEST/search-index"
HEADERS = {
    "User-Agent": "VimplementSecForm4API/1.0 (victor.berg@vimplement.com)",
    "Accept": "application/json, application/xml, */*",
}
SEEN_KEY = "seen_form4_tx_keys"
REQUEST_INTERVAL_SECS = 0.15
EFTS_PAGE_SIZE = 100
MAX_EFTS_PAGES = 20
MAX_SEEN_KEYS = 20000


class _RatePacer:
    """Spaces SEC EDGAR requests >=0.15s apart (<=6.67 req/s, well under SEC's 10 req/s cap)."""

    def __init__(self, interval: float = REQUEST_INTERVAL_SECS) -> None:
        self._interval = interval
        self._lock = asyncio.Lock()
        self._next_at = 0.0

    async def wait(self) -> None:
        async with self._lock:
            loop = asyncio.get_running_loop()
            now = loop.time()
            if now < self._next_at:
                await asyncio.sleep(self._next_at - now)
                now = loop.time()
            self._next_at = now + self._interval


async def _fetch_efts_page(
    client: httpx.AsyncClient,
    pacer: _RatePacer,
    *,
    efts_q: str,
    start_date: str,
    end_date: str,
    offset: int,
) -> tuple[list[dict[str, Any]], int]:
    params: dict[str, Any] = {
        "forms": "4",
        "dateRange": "custom",
        "startdt": start_date,
        "enddt": end_date,
        "from": offset,
        "size": EFTS_PAGE_SIZE,
    }
    if efts_q:
        params["q"] = efts_q

    await pacer.wait()
    try:
        r = await client.get(EFTS_URL, params=params, timeout=20.0)
        if r.status_code == 429:
            await asyncio.sleep(1.0)
            await pacer.wait()
            r = await client.get(EFTS_URL, params=params, timeout=20.0)
        r.raise_for_status()
        payload = r.json()
    except Exception as exc:
        Actor.log.warning(f"SEC EFTS search error (from={offset}): {exc}")
        return [], 0

    hits_obj = payload.get("hits") or {}
    batch = hits_obj.get("hits") or []
    total_obj = hits_obj.get("total")
    total = int(total_obj.get("value", 0)) if isinstance(total_obj, dict) else int(total_obj or 0)
    return batch, total


async def _fetch_and_parse(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    pacer: _RatePacer,
    hit: dict[str, Any],
) -> tuple[str, list[dict[str, Any]]]:
    src = hit.get("_source") or {}
    adsh = str(src.get("adsh") or "").strip()
    fn = extract_filename(str(hit.get("_id") or ""))
    ciks = [str(c) for c in (src.get("ciks") or []) if c]
    candidates = build_xml_urls(ciks, adsh, fn)
    if not candidates:
        return adsh, []

    file_date = str(src.get("file_date") or "").strip() or None
    xsl = str(src.get("xsl") or "").strip() or None

    async with sem:
        for cik_clean, xml_url in candidates:
            await pacer.wait()
            try:
                r = await client.get(xml_url, timeout=18.0)
                if r.status_code == 429:
                    await asyncio.sleep(1.0)
                    await pacer.wait()
                    r = await client.get(xml_url, timeout=18.0)
                if r.status_code == 404:
                    continue
                if r.status_code != 200:
                    return adsh, []
                sec_url = build_sec_filing_url(cik_clean, adsh, fn, xsl=xsl)
                rows = parse_form_4_xml(
                    r.text,
                    accession_number=adsh,
                    filing_date=file_date,
                    xml_url=xml_url,
                    sec_filing_url=sec_url,
                )
                return adsh, rows
            except Exception as exc:
                Actor.log.debug(f"Form 4 XML parse skipped for {adsh} ({xml_url}): {exc}")
                return adsh, []
    return adsh, []


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        tickers = [str(t).strip().upper() for t in (inp.get("tickers") or []) if str(t).strip()]
        query = str(inp.get("query") or "").strip()
        raw_codes = inp.get("transactionCodes")
        if raw_codes is None:
            tx_codes = ["P", "S"]
        else:
            tx_codes = [str(c).strip().upper() for c in raw_codes if str(c).strip()]
        officers_only = bool(inp.get("officersOnly", False))
        min_total_val = max(0.0, float(inp.get("minTotalValueUsd", 0) or 0))
        days_back = max(1, min(365, int(inp.get("daysBack", 14))))
        max_tx = max(1, min(5000, int(inp.get("maxTransactions", 25))))
        only_new = bool(inp.get("onlyNew", False))
        state_store_name = str(inp.get("stateStoreName") or "sec-form-4-seen").strip() or "sec-form-4-seen"
        max_concurrency = max(1, min(4, int(inp.get("maxConcurrency", 4))))

        today = dt.date.today()
        start_date = (today - dt.timedelta(days=days_back)).isoformat()
        end_date = today.isoformat()
        efts_q = build_efts_query(tickers, query)

        seen_store = None
        seen_list: list[str] = []
        seen_keys: set[str] = set()
        if only_new:
            seen_store = await Actor.open_key_value_store(name=state_store_name)
            prev = await seen_store.get_value(SEEN_KEY)
            if isinstance(prev, list):
                seen_list = [str(x) for x in prev]
                seen_keys = set(seen_list)

        ticker_set = set(tickers)
        code_set = set(tx_codes)
        pacer = _RatePacer(REQUEST_INTERVAL_SECS)
        sem = asyncio.Semaphore(max_concurrency)

        pushed_rows: list[dict[str, Any]] = []
        new_keys: list[str] = []
        seen_adsh: set[str] = set()
        filings_scanned = 0
        budget_exhausted = False
        chunk_size = max(4, max_concurrency * 2)

        async def _process_hits(hits: list[dict[str, Any]]) -> None:
            nonlocal filings_scanned, budget_exhausted
            for i in range(0, len(hits), chunk_size):
                if len(pushed_rows) >= max_tx or budget_exhausted:
                    break
                chunk = hits[i : i + chunk_size]
                results = await asyncio.gather(*(_fetch_and_parse(client, sem, pacer, h) for h in chunk))
                filings_scanned += len(chunk)

                indexed: list[tuple[str, dict[str, Any]]] = []
                for adsh, rows in results:
                    for tx_idx, row in enumerate(rows):
                        if not matches_filters(
                            row,
                            tickers=ticker_set,
                            transaction_codes=code_set,
                            officers_only=officers_only,
                            min_total_value_usd=min_total_val,
                        ):
                            continue
                        indexed.append((tx_dedup_key(adsh, tx_idx), row))

                fresh = filter_unseen(indexed, seen_keys, only_new=only_new)
                for tx_key, row in fresh:
                    if len(pushed_rows) >= max_tx:
                        break
                    await Actor.push_data(row)
                    pushed_rows.append(row)
                    seen_keys.add(tx_key)
                    new_keys.append(tx_key)
                    try:
                        charge_res = await Actor.charge("insider-trade-extracted", count=1)
                        if getattr(charge_res, "event_charge_limit_reached", False):
                            budget_exhausted = True
                            break
                    except Exception:
                        pass

        async with httpx.AsyncClient(headers=HEADERS, timeout=20.0) as client:
            if efts_q:
                # EFTS ranks `q=` results by relevance; gather pages first and sort newest-first.
                collected: list[dict[str, Any]] = []
                max_q_pages = min(MAX_EFTS_PAGES, max(3, (max_tx // 25) + 2))
                for page in range(max_q_pages):
                    batch, total = await _fetch_efts_page(
                        client,
                        pacer,
                        efts_q=efts_q,
                        start_date=start_date,
                        end_date=end_date,
                        offset=page * EFTS_PAGE_SIZE,
                    )
                    if not batch:
                        break
                    for h in batch:
                        adsh = str((h.get("_source") or {}).get("adsh") or "").strip()
                        if adsh and adsh not in seen_adsh:
                            seen_adsh.add(adsh)
                            collected.append(h)
                    if len(batch) < EFTS_PAGE_SIZE or (page + 1) * EFTS_PAGE_SIZE >= total:
                        break
                collected.sort(key=lambda h: str((h.get("_source") or {}).get("file_date") or ""), reverse=True)
                await _process_hits(collected)
            else:
                # Market-wide EFTS results are already newest-first; paginate lazily until maxTransactions.
                for page in range(MAX_EFTS_PAGES):
                    if len(pushed_rows) >= max_tx or budget_exhausted:
                        break
                    batch, total = await _fetch_efts_page(
                        client,
                        pacer,
                        efts_q="",
                        start_date=start_date,
                        end_date=end_date,
                        offset=page * EFTS_PAGE_SIZE,
                    )
                    if not batch:
                        break
                    deduped: list[dict[str, Any]] = []
                    for h in batch:
                        adsh = str((h.get("_source") or {}).get("adsh") or "").strip()
                        if adsh and adsh not in seen_adsh:
                            seen_adsh.add(adsh)
                            deduped.append(h)
                    await _process_hits(deduped)
                    if len(batch) < EFTS_PAGE_SIZE or (page + 1) * EFTS_PAGE_SIZE >= total:
                        break

        if only_new and seen_store is not None and new_keys:
            updated = (seen_list + new_keys)[-MAX_SEEN_KEYS:]
            await seen_store.set_value(SEEN_KEY, updated)

        total_val = round(sum((r.get("totalValueUsd") or 0.0) for r in pushed_rows), 2)
        await Actor.set_value(
            "OUTPUT",
            {
                "ok": len(pushed_rows),
                "total": len(pushed_rows),
                "totalValueUsd": total_val,
                "buys": sum(1 for r in pushed_rows if r.get("transactionCode") == "P"),
                "sales": sum(1 for r in pushed_rows if r.get("transactionCode") == "S"),
                "filingsScanned": filings_scanned,
                "tickers": tickers,
                "query": query or None,
                "daysBack": days_back,
                "onlyNew": only_new,
            },
        )
