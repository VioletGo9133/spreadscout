# Comparison and stability methodology

## Comparable units

`pack_quantity` counts the product being compared, not every accessory. One tieback plus one hook is one tieback. A counting chain is not one loose stitch marker. Mixed-size packs need an explicit composition review. An unknown quantity stays null.

`research_multiple = retail price per unit / supplier price per unit`, with both prices converted into a common currency where needed. It is a triage statistic, not a same-SKU conclusion. Current reviewed prices from the original 1688 domain are necessary for `verified_multiple`.

## Contribution per retail pack

```
procurement = supplier unit price in USD × retail pack quantity
revenue = retail pack price in USD + buyer shipping revenue
landed cost = procurement + China freight + international freight
              + duty/unrecoverable tax + packaging/inspection
contribution = revenue - procurement - all eight cost components
contribution margin = contribution / revenue
inventory purchase = planned order quantity in pieces × supplier unit price in USD
```

The eight costs are China freight, international freight, duties/unrecoverable taxes, platform/payment fees, fulfillment/storage, ads, expected return loss, and packaging/inspection. Inputs are **USD per retail pack**. Rates, fees and taxes must reflect the actual destination and selling arrangement; the project supplies no made-up defaults. Recoverable taxes and buyer sales taxes must be treated consistently in reviewed revenue and cost inputs. The inventory figure excludes freight and downstream costs.

## Review and freshness

The default age limit is 8 days for retail quotes, supply quotes, comparison reviews and FX. Retrieval time and quote time are separate. A cached page read today does not establish today's price. Supplier verification expires after 90 days. Reviews carry evidence URLs and independent supplier business IDs.

All imported or model-extracted observations are unverified. A reviewer must inspect the original listing/quote, fill in accurate quote dates and stock evidence, then add a match review. Structured flags record a reviewer decision; they are not independent guarantees of correctness. Keep supporting quotes and source exports accessible and append corrected observations instead of silently changing history.

## Stability

Require 8 consecutive, non-overlapping 7-day windows for the **same listing, variant, market and demand metric**. Only reviewed `units_sold_7d` measurements count. The same windows must include comparable `visits_7d` traffic measurements; missing traffic blocks a stability qualification. Cumulative counters, seller ratings, review totals, cached pages and missing weeks do not substitute for sales windows.

Default observed-period limits: price coefficient of variation ≤ 0.25; weekly demand CV ≤ 0.35; traffic CV ≤ 0.35; mean of the latest four weeks / mean of the first four ≥ 0.80 for both sales and traffic; positive sales in every window. CV uses population standard deviation / mean. If several sufficiently observed listings exist, all must meet these limits. Price comparisons across different listings do not become a time series.

Supply maturity requires at least 3 distinct business IDs with factory verification, an accepted sample, documented lead time and recent evidence. Three stores controlled by one company count once. These thresholds are configurable operating rules, not statistically proven success guarantees.

A category is ranked only after at least 3 tracked products have sufficient history and meet the observed stability criteria. The score is the average of `100 / (1 + price CV + demand CV + traffic CV)` for eligible product series. Show sample coverage beside the score; it does not establish stability for the whole category. At least 52 comparable weeks are needed to begin assessing annual seasonality.

## Seed interpretation

The seed preserves 35 observations collected on November 27, 2026. Unknown timestamps, quantities, costs and stock are null; the invalid USD 0 supplier quote is null. Original supplier pages were not verified. Family-level comparisons can therefore appear in the research queue while all verified multiples and category ranks remain empty.
