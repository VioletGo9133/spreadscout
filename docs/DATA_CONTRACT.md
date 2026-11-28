# Data contract

The canonical source is `data/database.json`. Generated CSV, SQLite, dashboard and analysis files can be recreated with `python -m price_agent --mode render`.

## Import an authorized observation

Place an array, or `{"observations": [...]}`, in `data/inbox/<name>.json`. Refresh imports it before web research. Imported rows are unverified and duplicate economic observations are ignored. Supported source domains are listed in `price_agent/collector.py`; extend them deliberately for an authorized provider.

```json
{
  "product_id": "P001",
  "platform": "1688",
  "market": "CN",
  "currency": "CNY",
  "price": null,
  "price_high": null,
  "pack_quantity": null,
  "spec": "Fill from the actual quote",
  "variant_key": null,
  "source_url": "https://detail.1688.com/offer/REPLACE_WITH_OFFER_ID.html",
  "original_1688_url": null,
  "quoted_at": null,
  "in_stock": null,
  "sold_display": null,
  "moq": null,
  "notes": "Replace placeholders with source-backed values before importing"
}
```

The example is a schema guide, not a real quote. `price` is the total price for `pack_quantity` comparable pieces; `moq` and planned order quantity are **pieces**, not cartons. Preserve original currency. `quoted_at` is `YYYY-MM-DD` supported by evidence; do not default it to retrieval time. Prices, quantities and MOQ must be positive numbers or null. All prices are public listing/quote observations until reviewed.

## Review a comparison

`data/reviews.json` has four top-level keys: `matches`, `suppliers`, `demand_history`, `fx`. Keep it in version control so review changes are auditable.

Each match references `retail_id` and `supply_id` from the database. Required fields for a formal multiple:

- `exact_spec`, `variant_and_pack`, `retail_checkout_confirmed`, `supplier_tier_confirmed`, `factory_quote_confirmed`: reviewed booleans, all true.
- `destination_market`: configured retail market (`US` or `SG`).
- `reviewed_at`: review date; `evidence_url`: HTTPS evidence link.
- `supplier_business_id`: matches a recently verified factory in `suppliers` for the same product.
- `order_quantity_pieces`: at least the supplier MOQ.

For contribution, also supply `buyer_shipping_revenue_usd` and `costs_usd_per_retail_pack` with all eight keys from `price_agent/core.py:COST_KEYS`. Zero must be an affirmative estimate, not a missing-value fill. Reviews do not waive price-date, source-domain, stock, FX or quantity checks.

Each supplier record contains `product_id`, `business_id`, `factory_verified`, `sample_accepted`, `lead_time_days`, `verified_at`, and `evidence_url`. The core validates these fields but cannot independently verify a business license.

Each demand record contains `product_id`, `listing_url`, `variant_key`, `market`, `platform`, `reviewed`, `source_url`, `week_end`, `window_days: 7`, `demand_metric: "units_sold_7d"`, `units_sold_7d`, `visits_7d` (listing visits in that same 7-day window), and `unit_price_usd`. Use consistent weekly endpoints. Do not transform an unbounded cumulative sold counter into weekly demand without timestamped, comparable evidence.

FX entries are keyed by currency, e.g. `SGD`, with `usd_per_unit`, `as_of`, and `source_url`. No sample numeric FX rate is supplied as current data.

## Query the database

```sql
SELECT p.name, o.platform, o.currency, o.price, o.pack_quantity, o.source_url
FROM observations o JOIN products p USING (product_id)
WHERE p.product_id = 'P001'
ORDER BY o.observed_at DESC;

SELECT * FROM comparisons WHERE actionable = 1;
```

SQLite retains full records in `details_json` alongside indexed columns. CSV exports escape leading spreadsheet formulas. Dashboard rendering uses DOM text nodes, not HTML copied from product listings.
