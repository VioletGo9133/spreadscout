"""Deterministic tables, daily digest and a queryable SQLite export."""
import csv
import json
import sqlite3
from pathlib import Path

from .core import PLATFORMS


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def csv_value(value):
    if value is None:
        return ""
    if isinstance(value, (list, dict)):
        value = json.dumps(value, ensure_ascii=False)
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def write_csv(path, rows, fields):
    with Path(path).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: csv_value(row.get(k)) for k in fields})


def md(value):
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def make_digest(db, analysis):
    names = {p["product_id"]: p["name"] for p in db["products"]}
    qualified = [p for p in analysis["pairs"] if p["actionable"]]
    qualified.sort(key=lambda p: p["contribution_usd_per_pack"], reverse=True)
    research = sorted((p for p in analysis["pairs"] if p["research_multiple"] is not None),
                      key=lambda p: p["research_multiple"], reverse=True)
    log = db["refresh_log"][-1]
    text = [f"# SpreadScout Daily Brief — {analysis['as_of']}", "",
            f"**{len(qualified)} qualified opportunities · {len(db['products'])} product families · {len(db['observations'])} stored observations**", "",
            f"Latest collection attempt: {md(log['run_at'])} — **{md(log['status'])}**.", "",
            "Scope: eBay, Amazon, Temu and AliExpress in the US; Shopee in Singapore; 1688 supply in China. This is a configured watchlist, not an exhaustive marketplace census.", "",
            "## Qualified opportunities", ""]
    if qualified:
        text += ["| Product | Retail platform | Verified multiple | Contribution / retail pack |", "|---|---|---:|---:|"]
        for p in qualified[:20]:
            text.append(f"| {md(names[p['product_id']])} | {p['retail_platform']} | {p['verified_multiple']:.1f}x | USD {p['contribution_usd_per_pack']:.2f} |")
    else:
        text.append("None established. A displayed price spread alone does not establish a purchasable, profitable or stable opportunity.")
    text += ["", "## Research queue — unverified", "",
             "These are family-level ratios for triage. Exact specifications, factory quotes, stock and costs still require review. Out-of-stock and anomalous listings can appear here and must not be treated as recommendations.", "",
             "| Product | Platform | Indicative ratio | Evidence IDs | Blocking checks |", "|---|---|---:|---|---:|"]
    for p in research[:10]:
        text.append(f"| {md(names[p['product_id']])} | {p['retail_platform']} | {p['research_multiple']:.1f}x | {p['retail_id']} / {p['supply_id']} | {len(p['blocked_by'])} |")
    text += ["", "## Category stability", "", "| Category | Products with sufficient history | Stable products | Status |", "|---|---:|---:|---|"]
    for c in analysis["categories"]:
        text.append(f"| {md(c['category'])} | {c['qualified_products']}/{c['tracked_products']} | {c['stable_products']} | {c['status']} |")
    text += ["", "Stability requires at least 8 consecutive, comparable weekly demand and traffic windows and 3 independently verified suppliers. It describes the observed period; year-round stability needs seasonal history. Missing costs remain unknown. Contribution excludes fixed business overhead.", "",
             "Full tables: `data/observations.csv`, `data/comparisons.csv`, `data/coverage.csv`. Evidence URLs and caveats are retained in the database and dashboard.", ""]
    return "\n".join(text)


def export(root, db, analysis):
    data = root / "data"
    site = root / "site"
    reports = root / "reports"
    for folder in (data, site, reports):
        folder.mkdir(exist_ok=True, parents=True)
    coverage = []
    for p in db["products"]:
        for platform in PLATFORMS:
            rows = [o for o in db["observations"] if o["product_id"] == p["product_id"] and o["platform"] == platform]
            coverage.append({"product_id": p["product_id"], "product": p["name"], "platform": platform,
                             "observations": len(rows), "latest_retrieval": max((o["observed_at"] for o in rows), default=None),
                             "status": "Unverified observations available" if rows else "No usable observations"})
    payload = {"generated_for": analysis["as_of"], "database": db, "analysis": analysis, "coverage": coverage}
    write_json(site / "data.json", payload)
    # Embedded script makes the dashboard work when opened directly from a downloaded ZIP.
    safe_payload = json.dumps(payload, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    (site / "data.js").write_text("window.PRICE_DATA = " + safe_payload + ";\n", encoding="utf-8")
    write_json(data / "analysis.json", analysis)
    write_csv(data / "observations.csv", db["observations"], list(db["observations"][0]) if db["observations"] else ["observation_id"])
    write_csv(data / "products.csv", db["products"], list(db["products"][0]))
    write_csv(data / "comparisons.csv", analysis["pairs"], list(analysis["pairs"][0]) if analysis["pairs"] else ["product_id"])
    write_csv(data / "coverage.csv", coverage, list(coverage[0]) if coverage else ["product_id", "platform"])
    write_csv(data / "categories.csv", analysis["categories"], list(analysis["categories"][0]))
    target = data / "prices.sqlite"
    temporary = data / "prices.sqlite.tmp"
    temporary.unlink(missing_ok=True)
    with sqlite3.connect(temporary) as con:
        con.execute("CREATE TABLE products (product_id TEXT PRIMARY KEY, name TEXT, category TEXT, details_json TEXT)")
        con.execute("CREATE TABLE observations (observation_id TEXT PRIMARY KEY, product_id TEXT, platform TEXT, currency TEXT, price REAL, pack_quantity REAL, observed_at TEXT, quoted_at TEXT, source_url TEXT, details_json TEXT)")
        con.execute("CREATE TABLE comparisons (retail_id TEXT, supply_id TEXT, product_id TEXT, research_multiple REAL, verified_multiple REAL, contribution_usd_per_pack REAL, actionable INTEGER, details_json TEXT)")
        for p in db["products"]:
            con.execute("INSERT INTO products VALUES (?, ?, ?, ?)", (p["product_id"], p["name"], p["category"], json.dumps(p)))
        for o in db["observations"]:
            con.execute("INSERT INTO observations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", tuple(o.get(k) for k in ("observation_id", "product_id", "platform", "currency", "price", "pack_quantity", "observed_at", "quoted_at", "source_url")) + (json.dumps(o),))
        for p in analysis["pairs"]:
            con.execute("INSERT INTO comparisons VALUES (?, ?, ?, ?, ?, ?, ?, ?)", tuple(p[k] for k in ("retail_id", "supply_id", "product_id", "research_multiple", "verified_multiple", "contribution_usd_per_pack", "actionable")) + (json.dumps(p),))
        con.execute("CREATE INDEX observations_product ON observations(product_id, platform)")
    temporary.replace(target)
    digest = make_digest(db, analysis)
    (reports / "latest.md").write_text(digest, encoding="utf-8")
    (reports / f"{analysis['as_of']}.md").write_text(digest, encoding="utf-8")
    return digest
