"""Run: python -m price_agent --mode render|refresh|auto."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

from .collector import merge, normalize, research
from .core import analyze
from .report import export, write_json


def run(root, mode, as_of=None, limit=None):
    config = json.loads((root / "config.json").read_text())
    now = datetime.now(ZoneInfo(config["timezone"]))
    as_of = as_of or now.date().isoformat()
    db = json.loads((root / "data/database.json").read_text())
    reviews = json.loads((root / "data/reviews.json").read_text())
    refresh = mode == "refresh" or (mode == "auto" and now.weekday() == 6)
    if refresh:
        count = min(limit or int(os.getenv("MAX_PRODUCTS", config["max_products_per_refresh"])), len(db["products"]))
        if count <= 0:
            raise ValueError("Product limit must be positive")
        log = {"run_at": now.isoformat(), "status": "not_configured", "observations_added": 0,
               "products_in_scope": len(db["products"]), "products_attempted": 0, "attempts": [], "errors": []}
        known_ids = {p["product_id"] for p in db["products"]}
        for path in sorted((root / "data/inbox").glob("*.json")):
            try:
                document = json.loads(path.read_text())
                rows = document if isinstance(document, list) else document["observations"]
                clean = [normalize(r, known_ids, now.isoformat()) for r in rows]
                log["observations_added"] += merge(db, clean)
                log["status"] = "imports_only"
            except (ValueError, KeyError, TypeError) as exc:
                log["errors"].append({"file": path.name, "error": str(exc)[:200]})
        if os.getenv("OPENAI_API_KEY"):
            log["status"] = "web_research_completed"
            # Every product in the configured slice is attempted; failures don't erase good data.
            for product in db["products"][:count]:
                log["products_attempted"] += 1
                try:
                    rows, attempt = research(product, config, now.isoformat())
                    log["observations_added"] += merge(db, rows)
                    log["attempts"].append(attempt)
                except Exception as exc:
                    # Fail closed and record the exception class; never dump remote payloads or secrets.
                    log["errors"].append({"product_id": product["product_id"], "error": type(exc).__name__})
                # Checkpoint after each product so a runner interruption retains completed work.
                write_json(root / "data/database.json", db)
            incomplete_coverage = any(a["rejected"] or len({o["platform"] for o in db["observations"]
                if o["product_id"] == a["product_id"] and o["observed_at"] == now.isoformat()}) < 6
                for a in log["attempts"])
            if log["errors"] or count < len(db["products"]) or incomplete_coverage:
                log["status"] = "partial_web_research"
            if not log["attempts"]:
                log["status"] = "web_research_failed"
        elif log["errors"]:
            log["status"] = "import_errors"
        db["refresh_log"].append(log)
        write_json(root / "data/database.json", db)
    analysis = analyze(db, reviews, config, as_of)
    digest = export(root, db, analysis)
    summary = os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(digest)
    print(json.dumps({"as_of": as_of, "observations": len(db["observations"]),
                      "qualified_opportunities": sum(p["actionable"] for p in analysis["pairs"]),
                      "last_collection_status": db["refresh_log"][-1]["status"]}))
    return analysis


def main():
    parser = argparse.ArgumentParser(description="Research cross-border price spreads with evidence gates.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--mode", choices=("render", "refresh", "auto"), default="render")
    parser.add_argument("--as-of", help="Override report date for reproducible offline rendering only (YYYY-MM-DD).")
    parser.add_argument("--limit", type=int, help="Maximum product families researched in this refresh.")
    args = parser.parse_args()
    if args.as_of and args.mode != "render":
        parser.error("--as-of is only supported with --mode render")
    run(args.root.resolve(), args.mode, args.as_of, args.limit)


if __name__ == "__main__":
    main()
