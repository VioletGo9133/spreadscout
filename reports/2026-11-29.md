# SpreadScout Daily Brief — 2026-11-29

**0 qualified opportunities · 40 product families · 80 stored observations**

Latest collection attempt: 2026-11-29 — **partial_public_source_weekly_research**.

Scope: eBay, Amazon, Temu and AliExpress in the US; Shopee in Singapore; 1688 supply in China. This is a configured watchlist, not an exhaustive marketplace census.

## Weekly collection status

Public-source research was performed on November 29, 2026 (America/New_York) because no Sunday Price Agent collection appeared in Actions or the refresh log. The latest Price Agent run, [46182021445](https://github.com/VioletGo9133/spreadscout/actions/runs/46182021445), ran on November 28 and rendered saved data. Its logs showed no collection API key and no optional push destination. This does not establish current secret configuration.

- 40/40 configured families searched on all six platforms: 240 primary family-platform search attempts, plus targeted verification searches.
- 62 distinct product/detail URLs attempted. This is search/retrieval coverage, not 240 verified prices.
- 45 observations appended, including unavailable, historical and excluded leads; total 80. All 35 original records and their IDs/prices/dates remain intact.
- Three identical rechecks (O020, O030, O031) were deduplicated; their original dates were retained.
- Actual quote dates remain unknown unless previously documented. Newly retrieved caches are not fresh quotes.
- Full search audit: [research log](../data/research/2026-11-29.json). The watchlist is extensible; families are not exact SKUs and this is not exhaustive marketplace coverage.

| Platform / target market | Stored observations after refresh | Actual coverage and gaps |
|---|---:|---|
| eBay / US | 47 | Public listings and cached/ended offers. Destination checkout not verified. |
| Amazon / US | 0 | Pricing blocked by robots; unrelated subdomains discarded. |
| Temu / US | 19 | Indexed snapshots; five selected detail pages had no readable content. Wrong-market and struck-through prices were not imported as US purchase quotes. |
| AliExpress / US | 1 | No direct listing results; only the retained third-party historical seed quote. |
| Shopee / Singapore | 5 | Public-page leads in SGD; variant and checkout checks incomplete. |
| 1688 / China | 8 | No original factory quote verified. Three original detail URLs inaccessible; two proxy details inaccessible. Existing proxy records remain distinct from original 1688 quotes. |

Pages deployment [46182043255](https://github.com/VioletGo9133/spreadscout/actions/runs/46182043255) succeeded on November 28 and its log confirmed [the website URL](https://violetgo9133.github.io/spreadscout/). Publication of this November 29 refresh requires a separately successful deployment; the earlier success alone does not establish it.

## Selected research leads — not qualified

All supply prices below are third-party sourcing-agent references, not confirmed factory or ex-factory prices. Indicative arithmetic uses displayed USD per-unit figures only, assumes the proxy from-tier applies, and is not an exact-product verified spread.

| Product | Platform / market | Retail pack price and freshness | Supply reference / MOQ | Indicative ratio | Missing or conflicting checks |
|---|---|---|---|---:|---|
| Sewing clips | eBay / US | [USD 11.29 / 50](https://www.ebay.com/itm/297648681229), page rechecked Nov 29; quote date unknown | [From USD 0.02 each / MOQ 100](https://1688inter.com/p/816410912498), Nov 27 proxy; inaccessible on recheck | 11.3x reference only | Color unselected; applicable supplier tier, exact size/weight, original factory identity and checkout missing. |
| Bath brush dispenser | Temu / US | [USD 5.74 / one](https://www.temu.com/pet-grooming-system-bath-brush-random--massage-brush-cat-and-dog-bath-brush-with-built-in-storage-gentle-pet-brush-built-in-shampoo-dispenser-massage-bath-brush-multi-functional-massage-comb-and-cleaning-tool-ergonomic-handle-g-607304296568236.html), retained Nov 27 index; detail unreadable Nov 29 | [From USD 0.30 each / MOQ 1](https://1688inter.com/p/1076847824072), unchanged proxy | 19.1x stored reference only | Capacity, dimensions, tier, original factory and current retail checkout unknown. |
| Bath brush dispenser | eBay / US | [USD 8.49 / one](https://www.ebay.com/itm/177942726588), detail rechecked Nov 29 | Same USD 0.30 proxy / MOQ 1 | Withheld | Title says silicone; item specifics say plastic/rubber. Color unselected. |
| Flea comb | Shopee / Singapore | [SGD 4.15 / one](https://shopee.sg/Fleas-Comb-Pet-Hair-Comb-Cat-Dog-Stainless-Steel-Comfort-Flea-Removal-Hair-Grooming-Massage-Brush-Pet-Needle-Comb-i.368320991.27900001460), unchanged on recheck | [USD 0.13–0.19 each / MOQ 100](https://1688inter.com/p/634901058457), retained proxy; inaccessible | Withheld | No source-backed SGD/USD FX; variants, tooth spacing and applicable tier unknown. |
| Sewing clips | AliExpress / US target | [USD 6.28 / 50](https://ms.pricearchive.org/aliexpress.com/item/1005012872328620), third-party history dated Sep 24, 2026 | USD 0.02 proxy / MOQ 100 | No current ratio | Historical price, direct listing and US destination checkout unverified. |

The automatic research queue below includes historical arithmetic for traceability. In particular, its AliExpress 6.3x figure is **not a current opportunity**. All positive-contribution claims are withheld: procurement, China freight, international freight, duty/unrecoverable tax, platform/payment fees, fulfillment/storage, ads, expected returns, packaging and inspection are not completely evidenced. Contribution excludes fixed business overhead.

## Changes and next verification priorities

The displayed sewing-clip price is USD 11.29 versus the saved USD 11.67; this is not a proven same-variant decline. The old apparent 66.5x sewing-clip lead is now excluded because the title and five-pack imagery conflict. The USD 6.60 sewing-clip listing is out of stock and conflicts between 50 and 100 pieces. A new USD 15.28 pet-comb reference is ended and has dimensions different from the supplier proxy. These issues are recorded without deleting past observations.

**Category stability: Not enough data for every category.** Reviewed weekly sales windows: 0. Reviewed weekly traffic windows: 0. Independently verified factories with sample/lead-time evidence: 0. No category can be ranked as most stable; cumulative sold counts, watchers and store ratings do not fill these gaps.

Next: resolve the exact sewing-clip and bath-brush specifications and pack contents; obtain original 1688 tier/MOQ quotes and legal factory identities; verify destination checkout and source-backed FX; collect all contribution costs; then build at least eight consecutive reviewed comparable weekly sales AND traffic windows and verify three independent factories with sample and lead-time evidence. Eight weeks would still not establish year-round stability.

Full tables: [observations](../data/observations.csv), [comparisons](../data/comparisons.csv), [40-family × 6-platform coverage](../data/coverage.csv), and [canonical repository](https://github.com/VioletGo9133/spreadscout).


## Qualified opportunities

None established. A displayed price spread alone does not establish a purchasable, profitable or stable opportunity.

## Research queue — unverified

These are family-level ratios for triage. Exact specifications, factory quotes, stock and costs still require review. Out-of-stock and anomalous listings can appear here and must not be treated as recommendations.

| Product | Platform | Indicative ratio | Evidence IDs | Blocking checks |
|---|---|---:|---|---:|
| Dog bath brush dispenser | Temu | 19.1x | O019 / O031 | 15 |
| Sewing clips | eBay | 11.3x | Qd2503b89f70d18ec3bf6 / O028 | 15 |
| Sewing clips | Temu | 6.4x | O001 / O028 | 15 |
| Sewing clips | AliExpress | 6.3x | O007 / O028 | 15 |
| Sewing clips | Temu | 1.5x | O003 / O028 | 15 |

## Category stability

| Category | Products with sufficient history | Stable products | Status |
|---|---:|---:|---|
| Bathroom & cleaning | 0/5 | 0 | History or stability criteria not met |
| Cable organization | 0/5 | 0 | History or stability criteria not met |
| Garden supports | 0/5 | 0 | History or stability criteria not met |
| Hair accessories | 0/5 | 0 | History or stability criteria not met |
| Home protection | 0/5 | 0 | History or stability criteria not met |
| Packaging & office | 0/5 | 0 | History or stability criteria not met |
| Pet grooming | 0/5 | 0 | History or stability criteria not met |
| Sewing & crafts | 0/5 | 0 | History or stability criteria not met |

Stability requires at least 8 consecutive, comparable weekly demand and traffic windows and 3 independently verified suppliers. It describes the observed period; year-round stability needs seasonal history. Missing costs remain unknown. Contribution excludes fixed business overhead.

Full tables: `data/observations.csv`, `data/comparisons.csv`, `data/coverage.csv`. Evidence URLs and caveats are retained in the database and dashboard.
