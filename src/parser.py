"""Pure SEC EDGAR Form 4 XML parsing, URL, filter, and deduplication helpers."""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any

TX_CODE_LABELS: dict[str, str] = {
    "P": "Open-Market Purchase",
    "S": "Open-Market Sale",
    "M": "Option Exercise / Conversion",
    "A": "Grant / Award",
    "F": "Tax Withholding",
    "G": "Gift",
    "D": "Disposition to Issuer",
    "C": "Conversion of Derivative",
    "X": "Option Exercise",
    "J": "Other Acquisition / Disposition",
    "K": "Equity Swap",
    "I": "Discretionary Transaction",
    "V": "Voluntarily Reported",
    "W": "Will / Laws of Descent",
    "L": "Small Acquisition",
    "Z": "Voting Trust Deposit / Withdrawal",
}

_EMPTY_TICKERS = {"", "NONE", "N/A", "NA", "NOT APPLICABLE"}
_RE_10B51 = re.compile(r"10b5-1", re.IGNORECASE)
_RE_10B51_NEG = re.compile(r"\b(?:not|no|never|without)\b[^.;]{0,45}10b5-1", re.IGNORECASE)


def _txt(node: ET.Element | None, path: str) -> str | None:
    if node is None:
        return None
    el = node.find(path)
    if el is None or el.text is None:
        return None
    val = el.text.strip()
    return val or None


def _bool(raw: str | None) -> bool:
    return (raw or "").strip().lower() in {"1", "true", "yes"}


def _num(raw: str | None) -> float | None:
    if not raw:
        return None
    cleaned = raw.replace(",", "").replace("$", "").strip()
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def _clean_ticker(raw: str | None) -> str | None:
    if not raw:
        return None
    val = raw.strip().strip("[]()").upper()
    if ":" in val:
        val = val.split(":", 1)[1].strip()
    return None if val in _EMPTY_TICKERS else val


def extract_filename(hit_id: str) -> str:
    raw = str(hit_id or "").strip()
    return raw.split(":", 1)[1].strip() if ":" in raw else ""


def build_xml_urls(ciks: list[str], accession_number: str, filename: str) -> list[tuple[str, str]]:
    adsh_nodash = str(accession_number or "").replace("-", "").strip()
    fn = str(filename or "").strip()
    if not adsh_nodash or not fn:
        return []
    urls: list[tuple[str, str]] = []
    seen: set[str] = set()
    for cik in ciks:
        cik_clean = str(cik or "").strip().lstrip("0")
        if not cik_clean or cik_clean in seen:
            continue
        seen.add(cik_clean)
        urls.append((cik_clean, f"https://www.sec.gov/Archives/edgar/data/{cik_clean}/{adsh_nodash}/{fn}"))
    return urls


def build_sec_filing_url(
    cik_clean: str,
    accession_number: str,
    filename: str = "",
    xsl: str | None = None,
) -> str | None:
    cik_num = str(cik_clean or "").strip().lstrip("0")
    adsh = str(accession_number or "").strip()
    adsh_nodash = adsh.replace("-", "")
    if not cik_num or not adsh_nodash:
        return None
    xsl_clean = str(xsl or "").strip()
    fn_clean = str(filename or "").strip()
    if xsl_clean and fn_clean:
        return f"https://www.sec.gov/Archives/edgar/data/{cik_num}/{adsh_nodash}/{xsl_clean}/{fn_clean}"
    return f"https://www.sec.gov/Archives/edgar/data/{cik_num}/{adsh_nodash}/{adsh}-index.htm"


def build_efts_query(tickers: list[str], query: str) -> str:
    ticker_part = " OR ".join(f'"{t}"' for t in tickers)
    if ticker_part and query:
        return f"({ticker_part}) {query}"
    return ticker_part or query


def tx_dedup_key(accession_number: str, tx_index: int) -> str:
    return f"{accession_number}:{tx_index}"


def _detect_10b51(root: ET.Element) -> bool:
    if _bool(_txt(root, "aff10b5One")):
        return True
    for fn in root.findall("footnotes/footnote"):
        text = "".join(fn.itertext()).strip()
        if text and _RE_10B51.search(text) and not _RE_10B51_NEG.search(text):
            return True
    return False


def parse_form_4_xml(
    xml_text: str,
    *,
    accession_number: str,
    filing_date: str | None = None,
    xml_url: str | None = None,
    sec_filing_url: str | None = None,
) -> list[dict[str, Any]]:
    root = ET.fromstring(xml_text)

    issuer = root.find("issuer")
    issuer_cik_raw = _txt(issuer, "issuerCik")
    issuer_cik = issuer_cik_raw.zfill(10) if issuer_cik_raw else None
    issuer_name = _txt(issuer, "issuerName") or ""
    ticker = _clean_ticker(_txt(issuer, "issuerTradingSymbol"))

    owner_names: list[str] = []
    insider_cik: str | None = None
    is_officer = False
    is_director = False
    is_ten_pct = False
    officer_title: str | None = None
    other_text: str | None = None

    for owner in root.findall("reportingOwner"):
        name = _txt(owner, "reportingOwnerId/rptOwnerName")
        if name and name not in owner_names:
            owner_names.append(name)
        if not insider_cik:
            ocik = _txt(owner, "reportingOwnerId/rptOwnerCik")
            if ocik:
                insider_cik = ocik.zfill(10)
        rel = owner.find("reportingOwnerRelationship")
        is_officer = is_officer or _bool(_txt(rel, "isOfficer"))
        is_director = is_director or _bool(_txt(rel, "isDirector"))
        is_ten_pct = is_ten_pct or _bool(_txt(rel, "isTenPercentOwner"))
        if not officer_title:
            officer_title = _txt(rel, "officerTitle")
        if not other_text:
            other_text = _txt(rel, "otherText")

    insider_title = officer_title
    if not insider_title:
        roles = [r for flag, r in ((is_director, "Director"), (is_ten_pct, "10% Owner")) if flag]
        insider_title = " / ".join(roles) if roles else other_text

    resolved_filing_date = (
        filing_date
        or _txt(root, "periodOfReport")
        or _txt(root, "ownerSignature/signatureDate")
    )
    resolved_sec_url = sec_filing_url or build_sec_filing_url(issuer_cik or insider_cik or "", accession_number)
    is_10b51 = _detect_10b51(root)
    insider_name = ", ".join(owner_names)

    rows: list[dict[str, Any]] = []
    for tx in root.findall("nonDerivativeTable/nonDerivativeTransaction"):
        code = (_txt(tx, "transactionCoding/transactionCode") or "").upper()
        shares = _num(_txt(tx, "transactionAmounts/transactionShares/value"))
        price = _num(_txt(tx, "transactionAmounts/transactionPricePerShare/value"))
        total_val = round(shares * price, 2) if (shares is not None and price is not None) else None
        acq_disp = (_txt(tx, "transactionAmounts/transactionAcquiredDisposedCode/value") or "").upper() or None
        dir_ind = (_txt(tx, "ownershipNature/directOrIndirectOwnership/value") or "").upper() or None

        rows.append(
            {
                "accessionNumber": accession_number,
                "filingDate": resolved_filing_date,
                "transactionDate": _txt(tx, "transactionDate/value"),
                "ticker": ticker,
                "issuerName": issuer_name,
                "issuerCik": issuer_cik,
                "insiderName": insider_name,
                "insiderCik": insider_cik,
                "insiderTitle": insider_title,
                "isOfficer": is_officer,
                "isDirector": is_director,
                "isTenPercentOwner": is_ten_pct,
                "transactionCode": code,
                "transactionLabel": TX_CODE_LABELS.get(code, code),
                "acquiredDisposed": acq_disp,
                "shares": shares,
                "pricePerShareUsd": price,
                "totalValueUsd": total_val,
                "sharesOwnedAfter": _num(_txt(tx, "postTransactionAmounts/sharesOwnedFollowingTransaction/value")),
                "directOrIndirect": dir_ind,
                "is10b51Plan": is_10b51,
                "secFilingUrl": resolved_sec_url,
                "xmlUrl": xml_url,
            }
        )
    return rows


def matches_filters(
    row: dict[str, Any],
    *,
    tickers: set[str],
    transaction_codes: set[str],
    officers_only: bool,
    min_total_value_usd: float,
) -> bool:
    if tickers:
        row_ticker = str(row.get("ticker") or "").upper()
        tokens = {t for t in re.split(r"[,;/\s]+", row_ticker) if t}
        if not (tokens & tickers):
            return False
    if transaction_codes:
        if str(row.get("transactionCode") or "").upper() not in transaction_codes:
            return False
    if officers_only and not row.get("isOfficer"):
        return False
    if min_total_value_usd > 0:
        val = row.get("totalValueUsd")
        if val is None or val < min_total_value_usd:
            return False
    return True


def filter_unseen(
    indexed_rows: list[tuple[str, dict[str, Any]]],
    seen_keys: set[str],
    *,
    only_new: bool,
) -> list[tuple[str, dict[str, Any]]]:
    out: list[tuple[str, dict[str, Any]]] = []
    batch_seen: set[str] = set()
    for tx_key, row in indexed_rows:
        if tx_key in batch_seen or (only_new and tx_key in seen_keys):
            continue
        batch_seen.add(tx_key)
        out.append((tx_key, row))
    return out
