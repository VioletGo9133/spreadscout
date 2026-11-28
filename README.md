# SpreadScout

**Cross-border price intelligence, in your browser.** Built for [VioletGo9133/spreadscout](https://github.com/VioletGo9133/spreadscout).

An English-language research agent that compares retail prices on **eBay, Amazon, Temu, Shopee and AliExpress** with **1688 supply leads**, maintains a versioned database, and produces a daily digest.

**Included:** Python collector, JSON/CSV/SQLite database, searchable dashboard, weekly refresh and daily report workflows, optional Telegram/GitHub notifications, evidence review gates, and automated tests. Python 3.11+; no third-party Python packages required.

**Current data:** 40 product families, 35 sourced public observations collected on November 27, 2026, and **zero verified executable opportunities**. These are real research leads, not simulated quotes. The project is ready to configure; live API collection and delivery require your own credentials. No paid API has been called during project preparation.

## Run locally

```bash
python -m unittest discover -s tests -v
python -m price_agent --mode render
```

Open `site/index.html` directly, or run `python -m http.server 8000 --directory site`. The dashboard works offline, filters the full tables and exports the visible rows as CSV.

The default `render` command never calls a paid service. To research new observations, set `OPENAI_API_KEY` in your environment, then run:

```bash
python -m price_agent --mode refresh --limit 2
```

Start with two families to check access, latency and cost. Omit `--limit` to use the configured cap of 40. Each family can make one Responses API request with up to 8 web tool calls and 6,000 output tokens. This is a request cap, **not a dollar spending limit**. Set a project budget in your API account. The default model is configurable through `OPENAI_MODEL` or `config.json`.

## Deploy on GitHub

1. The source repository is `VioletGo9133/spreadscout`, on branch `main`.
2. The website is published from `site/` using the **Publish Dashboard** workflow. Changes to the website trigger publication automatically. Search products, filter marketplaces, open source details, and download the filtered table as CSV.
3. Add repository secret **`OPENAI_API_KEY`** under Settings → Secrets and variables → Actions. Do not put keys in source files, database rows or the dashboard.
4. Ensure Actions has permission to write repository contents. Run **Actions → Price Agent → Run workflow → refresh**. Set the repository variable `MAX_PRODUCTS=2` for the first trial, then `40` for the initial full watchlist.
5. Review the run summary, `reports/latest.md`, `data/database.json` and the per-platform coverage. A successful process can still report restricted sources or incomplete research.

The workflow runs at **07:00 America/New_York every day**. On **Sunday**, it researches the configured watchlist; on other days it rebuilds the report from saved observations. Daily reports are not daily market rescans. The IANA time zone follows daylight saving time. GitHub schedules may be delayed; they are not an exact delivery guarantee.

No API key means **`not_configured`**, no fabricated updates, and no change to price observation dates. Blocked pages and provider errors remain visible in the refresh log. Updating a report does not make an old quote fresh.

### Daily push

The digest always appears in `reports/latest.md` and the workflow summary. To receive messages directly from the GitHub deployment, configure one or both:

| Destination | Configuration | What happens |
|---|---|---|
| Telegram | Secrets `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` | Sends the daily report to that chat after the run |
| GitHub notifications | Create an issue, subscribe to it, and set variable `DIGEST_ISSUE_NUMBER` | Appends the daily report as a comment; delivery follows your GitHub notification settings |

Push delivery is inactive until a destination is configured. A separately enabled ChatGPT digest can read the repository report without putting a ChatGPT credential in GitHub.

### Hosted dashboard

Set Settings → Pages → Source to **GitHub Actions**, then run **Publish Dashboard**. Website commits and successful Price Agent runs publish updated tables automatically. Everything in `site/`, including source URLs and public research notes, is included in the website. The local dashboard also works offline.

## How an opportunity qualifies

The agent has separate research and reviewed layers. Model-generated observations **cannot approve themselves**.

1. Normalize prices by the actual product unit; compare the same variant, material, dimensions and pack contents.
2. Confirm the destination checkout, in-stock status, applicable 1688 quantity tier, MOQ and factory identity. A proxy's `from` price is insufficient.
3. Use current exchange-rate evidence for non-USD prices. Unknown FX blocks conversion.
4. Calculate procurement and landed costs, then subtract platform/payment fees, fulfillment/storage, ads and expected returns. Missing costs block contribution estimates; explicitly verified zero costs are allowed.
5. Require a reviewed gross multiple of at least **20×**, positive contribution, at least **8 consecutive comparable weekly demand and traffic windows**, and **3 independent verified suppliers** for the qualified opportunity list.

Contribution is not accounting net profit: fixed overhead is excluded. An MOQ's total procurement cash is shown separately. Eight weeks establishes only the observed period, not year-round stability.

Read [the methodology](docs/METHODOLOGY.md) for thresholds and [the data contract](docs/DATA_CONTRACT.md) for imports, manual evidence and review examples.

## Data coverage and limitations

Default destination markets are US for eBay/Amazon/Temu/AliExpress and Singapore for Shopee. Country is part of the comparison, not an interchangeable currency label.

The collector searches public pages with the OpenAI Responses API web-search tool. It retains source links present in tool citations, validates domains and data types, and records observations as unverified. Citation matching establishes a retrieved source, **not that every extracted fact is correct**. Manual review remains required. Marketplace logins, unavailable pages and personalized checkout prices can prevent collection; the agent does not bypass them.

Original 1688 quotes, factory identity and sustained demand were not verified in the initial research. Amazon public access was restricted; most Temu observations are indexed snapshots; one AliExpress lead is historical third-party data. Shopee prices remain in SGD. A 66.5× sewing-clip lead comes from an anomalous high eBay listing and an unconfirmed proxy from-price; it is not a recommended trade.

The 40 families are an extensible starting universe, **not all products on these marketplaces**. Add product families to `data/database.json` and increase the cap intentionally. Coverage has one row per family × six platforms, including supply. Authorized exports can be placed in `data/inbox/*.json`; they still require separate review. Broad SKU coverage and reliable sales histories require licensed marketplace data or your own seller exports.

## Files

| Path | Purpose |
|---|---|
| `config.json` | Markets, model, request caps, opportunity thresholds |
| `data/database.json` | Canonical append-only price observations and collection log |
| `data/reviews.json` | Human-reviewed matches, supplier evidence, FX and weekly sales history |
| `data/*.csv` | Spreadsheet-friendly products, observations, comparisons and coverage |
| `data/prices.sqlite` | Queryable export; regenerated from JSON |
| `reports/YYYY-MM-DD.md` | Daily report history |
| `site/` | Static English dashboard |
| `.github/workflows/` | CI, daily/weekly agent and optional Pages deployment |

Repeated retrieval of an identical cached observation is deduplicated; it cannot create eight weeks of demand history. Original observations stay in the database. New reviewed matches reference exact observation IDs, so old approvals do not automatically transfer to changed prices.

## Documentation references

- [OpenAI web search and source citations](https://developers.openai.com/api/docs/guides/tools-web-search)
- [GitHub workflow schedules and time zones](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onschedule)
- [GitHub Pages custom workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

API-backed collection and remote workflow execution must be validated after secrets and the target repository are configured. Offline tests exercise price arithmetic, review gates, source validation, history quality, deduplication and database exports.
