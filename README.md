# SEC Form 4 Insider Buying & Selling API (EDGAR)

[![Watch 45s Live Demo on YouTube](https://img.youtube.com/vi/-VuIkmG3tyg/maxresdefault.jpg)](https://youtu.be/-VuIkmG3tyg)
> **Watch the live walkthrough:** [SEC EDGAR Form 4 Insider Buying & Selling API ($3.50/1k | n8n + MCP Demo)](https://youtu.be/-VuIkmG3tyg)

Fast, zero-proxy **SEC EDGAR Form 4 insider trading scraper & API** — extract real-time open-market CEO/CFO buys (`P`) and sales (`S`), exact USD trade values, shares owned after transaction, insider titles, and Rule 10b5-1 trading plan flags directly from official SEC Form 4 XML filings at **`$3.50 / 1,000` trades** (`$0.0035/trade` on Free; down to **`$2.10 / 1,000`** on Gold — up to 40% off, `$0.00005` start, `$0/mo` minimum).

> **Try free & compare before you automate:**
> - **Free Live Browser Checker (zero signup):** [Free SEC Form 4 Insider Trading Lookup](https://vimplement-tools.pages.dev/sec-insider-trades/)
> - **Zero-Auth Remote MCP & x402 USDC:** [15-Tool Remote MCP (`0` API keys)](https://vimplement-tools.pages.dev/mcp-server/) · [x402 Base Mainnet USDC API (`$0.01/call`)](https://vimplement-tools.pages.dev/x402/) · [OpenAPI Spec](https://vimplement-tools.pages.dev/api/x402/openapi.json)
> - **BOFU Comparison, Guide & MIT MCP:** [SEC EDGAR API Alternative (vs SEC-API.io & Quiver Quant)](https://vimplement-tools.pages.dev/sec-edgar-api-alternative/) · [SEC Form 4 & 13F Insider Whale Tracker Guide](https://vimplement-tools.pages.dev/guides/sec-form-4-13f-insider-whale-tracker/) · [Standalone MIT SEC EDGAR MCP Server](https://github.com/bergvictor/sec-edgar-mcp-server)
> - **Ecosystem & Done-For-You Builds:** [22 Free Tools](https://vimplement-tools.pages.dev) · [22 MIT n8n Workflows](https://vimplement-tools.pages.dev/n8n-templates/) · [22 Live APIs](https://apify.com/vimplement) · [Done-For-You 48h Automation Packages (`$499–$1,499`)](https://vimplement-tools.pages.dev/automation-packages/)

## Why Use This API vs `$49–$299/mo` SEC-API.io, Quiver Quant & OpenInsider

| Feature | This Actor (`vimplement`) | SEC-API.io | Quiver Quant | OpenInsider / Paid Tools |
| --- | --- | --- | --- | --- |
| **Pricing** | **`$3.50 / 1,000` trades** (`$0.0035/tx`; Gold **`$2.10/1k`**, `$0.00005` start, `$0/mo`) | `$49–$299/mo` subscription | `$25–$100+/mo` subscription | HTML tables (no official JSON API) |
| **Data Source** | Official SEC EDGAR EFTS + Form 4 XML | SEC EDGAR | SEC EDGAR | SEC EDGAR |
| **Proxies / API Keys** | **None required** | Paid API key required | Paid API key required | Fragile HTML scraping / paid add-ons |
| **Rule 10b5-1 Plan Flag** | **Yes** (`aff10b5One` + footnotes) | Yes | Partial | No |
| **Delta Deduplication (`onlyNew`)** | **Built-in** (`seen_form4_tx_keys`, dupes free) | DIY | DIY | No |
| **MCP + n8n Native** | **Yes** (Official MCP Registry + MIT n8n workflows) | Custom HTTP | Custom HTTP | No native MCP |

## 10-Second Claude Code / Cursor MCP Setup

Add this to Claude Desktop, Claude Code, Cursor, VS Code, or Windsurf (or generate multi-Actor configs at **[vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/)**):

```json
{
  "mcpServers": {
    "sec-form-4": {
      "type": "http",
      "url": "https://mcp.apify.com/?actors=vimplement/sec-form-4-insider-trading-api",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

- **n8n Synchronous Endpoint:** `POST https://api.apify.com/v2/acts/vimplement~sec-form-4-insider-trading-api/run-sync-get-dataset-items`
- **Zero-Auth Remote MCP (`0` API keys):** Prefer instant access without an Apify token? Connect directly to [`https://vimplement-tools.pages.dev/api/mcp`](https://vimplement-tools.pages.dev/api/mcp) (`sec_form4_insiders` + 14 other live tools).
- **Standalone MIT Local MCP Server:** [github.com/bergvictor/sec-edgar-mcp-server](https://github.com/bergvictor/sec-edgar-mcp-server) — zero-key open-source `stdio` MCP server (`io.github.bergvictor/sec-edgar-mcp-server`) covering SEC Form 4 insider trades, 13F holdings, 8-K & Form D.

## Zero-Friction Access: Remote MCP, x402 USDC & Done-For-You Automation

Pick the integration layer that fits your workflow — from zero-auth agent previews to production pipelines:

- **Glama-Healthy Zero-Auth Remote MCP (`15` live tools, `0` API keys):** Connect Claude Desktop, Claude Code, Cursor, VS Code, or Windsurf straight to **[`https://vimplement-tools.pages.dev/api/mcp`](https://vimplement-tools.pages.dev/api/mcp)** (Streamable HTTP) to call **`sec_form4_insiders`** alongside 14 live SEC EDGAR, prediction-market, regulatory, and e-commerce tools with zero signup. Generate ready-to-paste client configs at **[vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/)**.
- **`x402` Base Mainnet USDC Pay-Per-Call (`$0.005–$0.01`, zero signup):** Autonomous AI agents and quant scripts can call **[`/api/x402/sec-insider`](https://vimplement-tools.pages.dev/api/x402/sec-insider)** directly for **`$0.01` USDC/call** (up to 75 live parsed Form 4 insider transactions per call — zero accounts or API keys). Browse all 15 x402 routes at **[vimplement-tools.pages.dev/x402/](https://vimplement-tools.pages.dev/x402/)** or load the machine-readable **[x402 OpenAPI spec](https://vimplement-tools.pages.dev/api/x402/openapi.json)**.
- **Done-For-You 48-Hour n8n / Slack / CRM Automation Packages (`$499–$1,499`):** Want a production hourly C-Suite insider-buy alert pipeline wired into n8n, Slack, Telegram, Sheets, or your CRM with `onlyNew` deduplication and error alerting shipped in 48 hours? View fixed-price builds at **[vimplement-tools.pages.dev/automation-packages/](https://vimplement-tools.pages.dev/automation-packages/)** (`$0` retainer, full workflow ownership).

## What This Actor Extracts

- **Official SEC EDGAR EFTS + Form 4 XML:** Queries `efts.sec.gov` and parses raw `<ownershipDocument>` XML directly — zero browsers, zero proxies, zero API keys, and politely paced inside SEC fair-access limits.
- **Signal Over Noise (`transactionCodes`, `officersOnly`, `minTotalValueUsd`):** Defaults to real open-market buys (`P`) and sales (`S`) worth `$10,000+`, filtering out `$0` RSU grants (`A`) and tax withholdings (`F`) unless explicitly requested.
- **Ticker & Free-Text Filtering:** Filter by any list of US stock tickers (`["NVDA", "MSFT", "AAPL"]` — verified against XML `<issuerTradingSymbol>`) or search market-wide across all public companies.
- **Rule 10b5-1 Plan Detection:** Flags pre-scheduled 10b5-1 sales (`is10b51Plan: true`) via both SEC's `<aff10b5One>` checkbox and filing footnotes so quant models can separate discretionary conviction trades from automatic sales.
- **Delta Monitoring (`onlyNew: true`):** Persists seen transaction keys (`accessionNumber:txIndex`) in an Apify Key-Value Store (`seen_form4_tx_keys`) so scheduled hourly/daily runs only emit and bill brand-new trades.

## Transparent Pay-Per-Event Pricing

- **Actor start (`apify-actor-start`):** `$0.00005` per run (per GB memory, min 1 event)
- **Per extracted transaction (`insider-trade-extracted`):** filtered-out non-matching rows and already-seen `onlyNew` trades are free, with automatic Apify tier discounts up to **40% off**

| Apify Plan Tier | Per Insider Trade (`insider-trade-extracted`) | Per 1,000 Trades | Volume Discount |
| --- | --- | --- | --- |
| **FREE** | `$0.0035` | **`$3.50`** | Standard |
| **BRONZE** | `$0.00295` | **`$2.95`** | ~16% off |
| **SILVER** | `$0.00245` | **`$2.45`** | 30% off |
| **GOLD / PLATINUM / DIAMOND** | `$0.0021` | **`$2.10`** | **40% off** |

> **Cost example:** Extracting `1,000` parsed Form 4 insider buys & sales with Rule 10b5-1 flags costs **`$3.50`** on Free (or **`$2.10`** on Gold) + `$0.00005` start — vs `$49–$299/mo` on SEC-API.io or `$25–$100+/mo` on Quiver Quant.

## Example Input

```json
{
  "tickers": ["NVDA", "MSFT", "AAPL"],
  "query": "",
  "transactionCodes": ["P", "S"],
  "officersOnly": false,
  "minTotalValueUsd": 10000,
  "daysBack": 30,
  "maxTransactions": 25,
  "onlyNew": false
}
```

## Example Output Item

```json
{
  "accessionNumber": "0001197649-26-000001",
  "filingDate": "2026-12-11",
  "transactionDate": "2026-12-09",
  "ticker": "NVDA",
  "issuerName": "NVIDIA CORP",
  "issuerCik": "0001045810",
  "insiderName": "Huang Jen Hsun",
  "insiderCik": "0001197649",
  "insiderTitle": "President and CEO",
  "isOfficer": true,
  "isDirector": true,
  "isTenPercentOwner": false,
  "transactionCode": "S",
  "transactionLabel": "Open-Market Sale",
  "acquiredDisposed": "D",
  "shares": 15000,
  "pricePerShareUsd": 140.5,
  "totalValueUsd": 2107500,
  "sharesOwnedAfter": 75000000,
  "directOrIndirect": "D",
  "is10b51Plan": true,
  "secFilingUrl": "https://www.sec.gov/Archives/edgar/data/1197649/000119764926000001/xslF345X06/form4.xml",
  "xmlUrl": "https://www.sec.gov/Archives/edgar/data/1197649/000119764926000001/form4.xml"
}
```

## Quickstart: Python

```python
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("vimplement/sec-form-4-insider-trading-api").call(
    run_input={
        "transactionCodes": ["P"],
        "officersOnly": True,
        "minTotalValueUsd": 25000,
        "daysBack": 14,
        "maxTransactions": 25,
    }
)
for tx in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(f"{tx['ticker']} | {tx['insiderName']} ({tx['insiderTitle']}) | {tx['transactionCode']} | ${tx['totalValueUsd']:,.0f}")
```

## Quickstart: n8n Automated Alerts

1. Add the **Apify -> Run Actor and Get Dataset Items** node (or `POST https://api.apify.com/v2/acts/vimplement~sec-form-4-insider-trading-api/run-sync-get-dataset-items` with header `Authorization: Bearer YOUR_APIFY_TOKEN`).
2. Set `onlyNew: true`, `transactionCodes: ["P"]`, `officersOnly: true`, and `minTotalValueUsd: 50000` on an hourly Schedule Trigger.
3. Pipe returned JSON rows into Slack, Telegram, Discord, Google Sheets, or your trading webhook — zero duplicate alerts.

## Official Global MCP Registry & Interactive Setup Hubs

Connect this Actor alongside all **22 Live APIs** in seconds:

- **Official Global MCP Registry (`v1.22.0`):** [`io.github.bergvictor/vimplement-mcp-toolkit`](https://registry.modelcontextprotocol.io/v0/servers?search=vimplement) — live listing in the official Model Context Protocol Registry.
- **Interactive MCP Config Generator:** [vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/) — 1-click copy configs for Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, and n8n.
- **22 Free MIT n8n Workflows:** [vimplement-tools.pages.dev/n8n-templates/](https://vimplement-tools.pages.dev/n8n-templates/) — 1-click copy or download ready-to-import JSON templates (also on [GitHub](https://github.com/bergvictor/vimplement-mcp-toolkit)).
- **Standalone MIT SEC EDGAR MCP Server:** [github.com/bergvictor/sec-edgar-mcp-server](https://github.com/bergvictor/sec-edgar-mcp-server) — open-source zero-key `stdio` MCP server in the Official Global MCP Registry (`io.github.bergvictor/sec-edgar-mcp-server`).
- **Technical Guide:** [SEC Form 4 & 13F Insider Whale Tracker Guide](https://vimplement-tools.pages.dev/guides/sec-form-4-13f-insider-whale-tracker/) — filter discretionary CEO/CFO open-market buys, exclude 10b5-1 noise, and cross-check 13F institutional whales.
- **22 Free Live Browser Tools:** [vimplement-tools.pages.dev](https://vimplement-tools.pages.dev) — instant no-signup lookups including our [SEC Form 4 Insider Trading Lookup](https://vimplement-tools.pages.dev/sec-insider-trades/).
- **Done-For-You 48h Automation Packages (`$499–$1,499`):** [Fixed-price n8n, Slack & CRM automation builds](https://vimplement-tools.pages.dev/automation-packages/) — delivered async in 48 hours to 4 days with `onlyNew` dedup, error alerts, and full ownership (`$0` retainer).

---

### More Fast Zero-Proxy APIs by Victor (`vimplement` — 22 Total)
- **[SEC Form 8-K Material Events & Cyber Breaches API](https://apify.com/vimplement/sec-form-8k-material-events-api)** (`$3/1k`) — Real-time Item 1.05 cyber breaches, CEO departures & M&A deals
- **[SEC Form 13F Hedge Fund Holdings API](https://apify.com/vimplement/sec-form-13f-hedge-fund-holdings-api)** (`$3/1k`) — Exact USD positions, PUT/CALL options & portfolio weights
- **[SEC Form D Startup Funding Leads API](https://apify.com/vimplement/sec-form-d-startup-funding-leads-api)** (`$4/1k`) — Private USD rounds, CEOs & direct phones
- **[Kalshi & Polymarket Prediction Markets API](https://apify.com/vimplement/kalshi-polymarket-prediction-markets-api)** (`$2.50/1k`) — Live YES/NO odds, spreads & volume
- **[USASpending.gov Federal Contract Awards API](https://apify.com/vimplement/usaspending-federal-contract-awards-api)** (`$3/1k`) — Prime winners, USD awards & recompete dates
- **[SAM.gov US Federal Contracts API](https://apify.com/vimplement/sam-gov-federal-contracts-api)** (`$3/1k`) — Open US RFPs & `.gov`/`.mil` officer emails
- **[ClinicalTrials.gov Studies & PI Contacts](https://apify.com/vimplement/clinicaltrials-gov-studies-contacts-api)** (`$2.50/1k`) — Recruiting biotech trials & emails
- **[Browse all 22 Zero-Proxy Apify APIs](https://apify.com/vimplement)** — SEC EDGAR, prediction markets, GovCon, Federal Register, FDA, jobs & docs (`$1–$4/1k`)
