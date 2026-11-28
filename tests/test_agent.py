import copy
from datetime import date, timedelta
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from price_agent.core import COST_KEYS, analyze, compare, stability
from price_agent.collector import extract_response, merge, normalize
from price_agent.__main__ import run
from price_agent.report import csv_value

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config.json").read_text())


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.retail = {"observation_id": "R", "product_id": "P001", "platform": "eBay", "side": "retail",
                       "currency": "USD", "price": 25, "pack_quantity": 50, "in_stock": True,
                       "quoted_at": "2026-11-27", "source_url": "https://www.ebay.com/itm/1"}
        self.supply = {"observation_id": "S", "product_id": "P001", "platform": "1688", "side": "supply",
                       "currency": "USD", "price": .02, "pack_quantity": 1, "moq": 100,
                       "in_stock": True, "quoted_at": "2026-11-27", "source_url": "https://detail.1688.com/offer/1.html"}
        self.review = {"exact_spec": True, "variant_and_pack": True, "retail_checkout_confirmed": True,
                       "supplier_tier_confirmed": True, "factory_quote_confirmed": True,
                       "supplier_business_id": "company-1", "order_quantity_pieces": 100,
                       "destination_market": "US", "reviewed_at": "2026-11-27",
                       "evidence_url": "https://example.com/review/1", "buyer_shipping_revenue_usd": 0,
                       "costs_usd_per_retail_pack": {k: 1 for k in COST_KEYS}}

    def result(self):
        return compare(self.retail, self.supply, self.review, CONFIG, {}, "2026-11-27")

    def test_pack_normalization_and_contribution(self):
        result = self.result()
        self.assertEqual(result["verified_multiple"], 25)
        self.assertEqual(result["contribution_usd_per_pack"], 16)
        self.assertEqual(result["inventory_purchase_usd"], 2)
        self.assertEqual(result["landed_cost_usd_per_pack"], 5)

    def test_unknown_pack_is_not_one(self):
        self.retail["pack_quantity"] = None
        self.assertIsNone(self.result()["research_multiple"])
        self.assertIsNone(self.result()["verified_multiple"])

    def test_unknown_cost_is_not_zero(self):
        self.review["costs_usd_per_retail_pack"]["ads"] = None
        self.assertIsNone(self.result()["contribution_usd_per_pack"])

    def test_stock_moq_staleness_and_proxy_block_formal_ratio(self):
        for field, value in (("in_stock", False), ("moq", 101), ("quoted_at", None),
                             ("quoted_at", "2026-09-24"), ("source_url", "https://1688inter.com/p/1")):
            with self.subTest(field=field, value=value):
                saved = self.supply[field]
                self.supply[field] = value
                self.assertIsNone(self.result()["verified_multiple"])
                self.supply[field] = saved

    def test_sgd_is_not_usd(self):
        self.retail["currency"] = "SGD"
        self.assertIsNone(self.result()["research_multiple"])
        result = compare(self.retail, self.supply, self.review, CONFIG,
                         {"SGD": {"usd_per_unit": .75, "as_of": "2026-11-27", "source_url": "https://example.com/fx"}}, "2026-11-27")
        self.assertEqual(result["verified_multiple"], 18.75)

    def test_future_and_expired_reviews_block(self):
        for d in ("2026-12-01", "2026-10-01"):
            self.review["reviewed_at"] = d
            self.assertIsNone(self.result()["verified_multiple"])


class HistoryTests(unittest.TestCase):
    def reviews(self):
        end = date(2026, 11, 27)
        return {"demand_history": [{"product_id": "P001", "listing_url": "https://www.ebay.com/itm/1",
                    "variant_key": "50clips", "market": "US", "platform": "eBay", "reviewed": True,
                    "source_url": "https://example.com/export", "week_end": (end-timedelta(weeks=i)).isoformat(),
                    "window_days": 7, "demand_metric": "units_sold_7d", "units_sold_7d": 100,
                    "visits_7d": 1000, "unit_price_usd": .5} for i in range(8)],
                "suppliers": [{"product_id": "P001", "business_id": str(i), "factory_verified": True,
                    "sample_accepted": True, "lead_time_days": 7, "verified_at": "2026-11-27",
                    "evidence_url": "https://example.com/company"} for i in range(3)]}

    def test_eight_consecutive_weeks_and_independent_companies(self):
        reviews = self.reviews()
        self.assertTrue(stability("P001", reviews, CONFIG, "2026-11-27")["stable"])
        reviews["suppliers"][1]["business_id"] = "0"
        self.assertFalse(stability("P001", reviews, CONFIG, "2026-11-27")["stable"])

    def test_duplicates_gaps_and_cumulative_counts_do_not_create_stability(self):
        reviews = self.reviews()
        reviews["demand_history"] = [reviews["demand_history"][0]] * 8
        self.assertFalse(stability("P001", reviews, CONFIG, "2026-11-27")["stable"])

    def test_unknown_traffic_blocks_stability(self):
        reviews = self.reviews()
        for r in reviews["demand_history"]:
            r.pop("visits_7d")
        result = stability("P001", reviews, CONFIG, "2026-11-27")
        self.assertFalse(result["stable"])
        self.assertIsNone(result["traffic_cv"])
        reviews = self.reviews()
        reviews["demand_history"].pop(3)
        self.assertFalse(stability("P001", reviews, CONFIG, "2026-11-27")["stable"])
        reviews = self.reviews()
        for r in reviews["demand_history"]:
            r["demand_metric"] = "cumulative_sold"
        self.assertFalse(stability("P001", reviews, CONFIG, "2026-11-27")["stable"])


class CollectorTests(unittest.TestCase):
    def row(self):
        return {"product_id": "P001", "platform": "eBay", "market": "US", "currency": "USD",
                "price": 10, "pack_quantity": 50, "source_url": "https://www.ebay.com/itm/1",
                "verified": True, "notes": "Example fixture", "quoted_at": None}

    def response(self, cited=True):
        return {"status": "completed", "output": [{"type": "web_search_call", "action": {"sources": [{"url": self.row()["source_url"]}] if cited else []}},
                    {"type": "message", "content": [{"type": "output_text", "text": json.dumps({"observations": [self.row()], "coverage": []})}]}]}

    def test_model_cannot_promote_reviewed_status(self):
        rows, _, _ = extract_response(self.response(), {"product_id": "P001"}, "2026-11-27")
        self.assertFalse(rows[0]["verified"])
        self.assertIsNone(rows[0]["quoted_at"])

    def test_uncited_source_rejected(self):
        rows, rejected, _ = extract_response(self.response(False), {"product_id": "P001"}, "2026-11-27")
        self.assertEqual(rows, [])
        self.assertTrue(rejected)

    def test_no_search_or_incomplete_output_fails(self):
        payload = self.response()
        payload["status"] = "incomplete"
        with self.assertRaises(ValueError):
            extract_response(payload, {"product_id": "P001"}, "2026-11-27")
        payload = self.response()
        payload["output"].pop(0)
        with self.assertRaises(ValueError):
            extract_response(payload, {"product_id": "P001"}, "2026-11-27")

    def test_retrieval_does_not_refresh_price_history(self):
        a = normalize(self.row(), {"P001"}, "2026-11-27")
        b = normalize(self.row(), {"P001"}, "2026-12-04")
        db = {"observations": [a]}
        self.assertEqual(merge(db, [b]), 0)
        self.assertEqual(db["observations"][0]["observed_at"], "2026-11-27")

    def test_invalid_numeric_and_spoofed_domain_rejected(self):
        for patch_values in ({"price": 0}, {"pack_quantity": True}, {"price": float("nan")},
                             {"source_url": "https://ebay.com.example.org/item"}):
            row = self.row() | patch_values
            with self.assertRaises(ValueError):
                normalize(row, {"P001"}, "2026-11-27")


class IntegrationTests(unittest.TestCase):
    def test_seed_has_no_fabricated_verified_opportunities(self):
        db = json.loads((ROOT / "data/database.json").read_text())
        # Test the preserved research seed, independent of later authorized reviews.
        db["observations"] = [o for o in db["observations"] if o["observation_id"].startswith("O")]
        analysis = analyze(db, {}, CONFIG, "2026-11-27")
        self.assertGreaterEqual(len(db["products"]), 40)
        self.assertEqual(len(db["observations"]), 35)
        self.assertFalse(any(p["actionable"] or p["verified_multiple"] is not None for p in analysis["pairs"]))
        self.assertFalse(any(c["score"] is not None for c in analysis["categories"]))

    def test_no_key_run_is_explicit_and_exports_database(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "data/inbox").mkdir(parents=True)
            for file in ("config.json", "data/database.json", "data/reviews.json"):
                (root / file).write_bytes((ROOT / file).read_bytes())
            before_count = len(json.loads((root / "data/database.json").read_text())["observations"])
            with patch.dict("os.environ", {"OPENAI_API_KEY": ""}):
                run(root, "refresh")
            db = json.loads((root / "data/database.json").read_text())
            self.assertEqual(db["refresh_log"][-1]["status"], "not_configured")
            self.assertEqual(len(db["observations"]), before_count)
            self.assertTrue((root / "data/prices.sqlite").exists())
            self.assertIn("not_configured", (root / "reports/latest.md").read_text())

    def test_spreadsheet_formula_injection_is_escaped(self):
        self.assertTrue(csv_value("=HYPERLINK(\"bad\")").startswith("'"))
        self.assertEqual(csv_value(None), "")
        self.assertEqual(csv_value(0), 0)


if __name__ == "__main__":
    unittest.main()
