# Validation status

Prepared November 27, 2026 (America/New_York).

- 17 Python unit/integration tests passed: pack arithmetic, missing costs, MOQ, stock, quote/review freshness, currency conversion, independent supplier identities, demand-window continuity, citation binding, unverified model output, deduplication, domain checks, CSV escaping and offline exports.
- JavaScript syntax check passed with `node --check site/app.js`.
- All three GitHub workflow files parsed as YAML.
- Offline generation produced JSON, CSV, SQLite, a daily Markdown report and dashboard data from 35 sourced observations across 40 tracked families.
- The English spreadsheet snapshot was rendered and inspected; formula-error scan found no errors.

The SpreadScout website was also checked in the managed browser: the 40-product table, search, product detail dialog, Shopee currency filter, CSV download and verified-only empty state worked. The desktop layout was visually reviewed. No mobile viewport test has been completed.

Live OpenAI API requests and configured push delivery still require credentials. GitHub Actions execution and Pages publication are verified separately during deployment.

The included tests use synthetic fixtures for edge cases. The database itself contains public-source research observations, not those synthetic fixtures. Tests do not prove marketplace data coverage, factory identity or future profitability.
