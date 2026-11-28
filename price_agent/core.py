"""Normalization and review gates. No network or model calls here."""
from datetime import date, timedelta
from math import isfinite
from statistics import mean, pstdev
from urllib.parse import urlparse

PLATFORMS = ("eBay", "Amazon", "Temu", "Shopee", "AliExpress", "1688")
COST_KEYS = ("china_freight", "international_freight", "duty_and_unrecoverable_tax",
             "platform_and_payment_fee", "fulfillment_and_storage", "ads",
             "expected_return_loss", "packaging_and_inspection")


def number(value, positive=False):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and isfinite(value) and (value > 0 if positive else value >= 0))


def https_url(value):
    try:
        p = urlparse(value)
        return p.scheme == "https" and bool(p.hostname) and not p.username and not p.password
    except (ValueError, TypeError):
        return False


def fresh(value, as_of, days):
    try:
        age = (date.fromisoformat(as_of) - date.fromisoformat(value[:10])).days
        return 0 <= age <= days
    except (ValueError, TypeError):
        return False


def unit_price(obs):
    if number(obs.get("price"), True) and number(obs.get("pack_quantity"), True):
        return obs["price"] / obs["pack_quantity"]
    return None


def rate(currency, fx, as_of, max_age=8):
    if currency == "USD":
        return 1.0
    q = fx.get(currency, {})
    if (number(q.get("usd_per_unit"), True) and fresh(q.get("as_of"), as_of, max_age)
            and https_url(q.get("source_url"))):
        return q["usd_per_unit"]
    return None


def compare(retail, supply, review, config, fx, as_of):
    """Cost inputs are USD per retail pack, not per supplier piece."""
    ru, su = unit_price(retail), unit_price(supply)
    rr = rate(retail.get("currency"), fx, as_of, config["max_quote_age_days"])
    sr = rate(supply.get("currency"), fx, as_of, config["max_quote_age_days"])
    same_currency = retail.get("currency") == supply.get("currency")
    rough = (ru / su if same_currency else ru * rr / (su * sr)) if (
        ru is not None and su is not None and (same_currency or (rr and sr))
        and retail.get("lead_usable", True) and supply.get("lead_usable", True)) else None
    reasons = []
    checks = {
        "exact_spec_not_reviewed": review.get("exact_spec") is True,
        "variant_and_pack_not_reviewed": review.get("variant_and_pack") is True,
        "checkout_not_confirmed": review.get("retail_checkout_confirmed") is True,
        "supplier_tier_not_confirmed": review.get("supplier_tier_confirmed") is True,
        "factory_quote_not_confirmed": review.get("factory_quote_confirmed") is True,
        "review_evidence_missing": https_url(review.get("evidence_url")),
        "review_stale": fresh(review.get("reviewed_at"), as_of, config["max_quote_age_days"]),
        "wrong_product_or_side": retail.get("product_id") == supply.get("product_id")
            and retail.get("side") == "retail" and supply.get("side") == "supply",
        "market_not_confirmed": review.get("destination_market") == config["retail_markets"].get(retail.get("platform")),
        "unit_price_missing": ru is not None and su is not None,
        "ineligible_source_record": retail.get("lead_usable", True) and supply.get("lead_usable", True),
        "fx_missing": rr is not None and sr is not None,
        "retail_not_in_stock": retail.get("in_stock") is True,
        "supply_not_in_stock": supply.get("in_stock") is True,
        "retail_quote_stale_or_unknown": fresh(retail.get("quoted_at"), as_of, config["max_quote_age_days"]),
        "supply_quote_stale_or_unknown": fresh(supply.get("quoted_at"), as_of, config["max_quote_age_days"]),
        "supplier_identity_unverified": bool(review.get("supplier_business_id")),
    }
    host = urlparse(supply.get("source_url", "")).hostname or ""
    checks["original_1688_quote_missing"] = host == "1688.com" or host.endswith(".1688.com")
    qty, moq = review.get("order_quantity_pieces"), supply.get("moq")
    checks["moq_or_order_quantity_missing"] = number(qty, True) and number(moq, True) and qty >= moq
    reasons.extend(k for k, ok in checks.items() if not ok)
    formal = rough if not reasons else None
    costs = review.get("costs_usd_per_retail_pack", {})
    missing = [k for k in COST_KEYS if not number(costs.get(k))]
    revenue_extra = review.get("buyer_shipping_revenue_usd")
    if not number(revenue_extra):
        missing.append("buyer_shipping_revenue_usd")
    contribution = margin = landed = inventory = None
    if formal is not None and not missing:
        procurement = su * sr * retail["pack_quantity"]
        landed = procurement + costs["china_freight"] + costs["international_freight"] + costs["duty_and_unrecoverable_tax"] + costs["packaging_and_inspection"]
        revenue = retail["price"] * rr + revenue_extra
        contribution = revenue - procurement - sum(costs[k] for k in COST_KEYS)
        margin = contribution / revenue
        inventory = qty * su * sr
    return {
        "product_id": retail["product_id"], "retail_id": retail["observation_id"],
        "supply_id": supply["observation_id"], "retail_platform": retail["platform"],
        "research_multiple": rough, "verified_multiple": formal,
        "contribution_usd_per_pack": contribution, "contribution_margin": margin,
        "landed_cost_usd_per_pack": landed, "inventory_purchase_usd": inventory,
        "blocked_by": reasons, "missing_costs": missing,
        "status": "verified" if formal is not None else "unverified_lead",
        "high_spread": formal is not None and formal >= config["min_gross_multiple"],
        "profitable": contribution is not None and contribution > 0,
    }


def stability(product_id, reviews, config, as_of):
    """Use reviewed weekly demand windows, never cumulative sold counters."""
    records = reviews.get("demand_history", [])
    series = {}
    for r in records:
        if (r.get("product_id") != product_id or r.get("reviewed") is not True
                or r.get("demand_metric") != "units_sold_7d" or r.get("window_days") != 7
                or not https_url(r.get("source_url")) or not number(r.get("units_sold_7d"))
                or not number(r.get("unit_price_usd"), True) or not r.get("variant_key")):
            continue
        try:
            end = date.fromisoformat(r["week_end"])
        except (ValueError, KeyError):
            continue
        if end > date.fromisoformat(as_of):
            continue
        key = (r.get("listing_url"), r.get("variant_key"), r.get("market"), r.get("platform"))
        if not https_url(key[0]) or not key[2] or not key[3]:
            continue
        series.setdefault(key, {})[end] = r
    candidates = []
    for rows in series.values():
        ordered = sorted(rows)
        end = ordered[-1]
        if not fresh(end.isoformat(), as_of, 8):
            continue
        selected = []
        while end in rows:
            selected.append(rows[end])
            end -= timedelta(days=7)
        n = len(selected)
        if n < config["min_history_weeks"]:
            continue
        selected = selected[:config["min_history_weeks"]][::-1]
        prices = [r["unit_price_usd"] for r in selected]
        demand = [r["units_sold_7d"] for r in selected]
        if min(demand) <= 0:
            continue
        pcv, dcv = pstdev(prices)/mean(prices), pstdev(demand)/mean(demand)
        ratio = mean(demand[-4:]) / mean(demand[:4])
        visits = [r.get("visits_7d") for r in selected]
        tcv = traffic_ratio = None
        if all(number(v, True) for v in visits):
            tcv = pstdev(visits) / mean(visits)
            traffic_ratio = mean(visits[-4:]) / mean(visits[:4])
        candidates.append({"weeks": n, "price_cv": pcv, "demand_cv": dcv,
                           "recent_demand_ratio": ratio, "traffic_cv": tcv,
                           "recent_traffic_ratio": traffic_ratio})
    business_ids = {s.get("business_id") for s in reviews.get("suppliers", [])
        if s.get("product_id") == product_id and s.get("factory_verified") is True
        and s.get("sample_accepted") is True and number(s.get("lead_time_days"), True)
        and fresh(s.get("verified_at"), as_of, 90) and https_url(s.get("evidence_url"))
        and s.get("business_id")}
    result = {"product_id": product_id, "history_weeks": 0, "price_cv": None, "demand_cv": None,
              "recent_demand_ratio": None, "traffic_cv": None, "recent_traffic_ratio": None,
              "independent_suppliers": len(business_ids),
              "stable": False, "score": None, "seasonality": "Not established; requires at least 52 comparable weeks."}
    if candidates:
        # Conservative: all sufficiently observed listings must meet the limits.
        result.update(max(candidates, key=lambda c: c["demand_cv"] + c["price_cv"] + (c["traffic_cv"] if c["traffic_cv"] is not None else 1000)))
        result["history_weeks"] = min(c["weeks"] for c in candidates)
        result["stable"] = all(c["price_cv"] <= config["max_weekly_price_cv"]
            and c["demand_cv"] <= config["max_weekly_demand_cv"]
            and c["recent_demand_ratio"] >= config["min_demand_recent_ratio"]
            and c["traffic_cv"] is not None and c["traffic_cv"] <= config["max_weekly_traffic_cv"]
            and c["recent_traffic_ratio"] >= config["min_traffic_recent_ratio"] for c in candidates)
        result["stable"] = result["stable"] and len(business_ids) >= config["min_independent_suppliers"]
        if result["traffic_cv"] is not None:
            result["score"] = round(100 / (1 + result["price_cv"] + result["demand_cv"] + result["traffic_cv"]), 1)
    return result


def analyze(db, reviews, config, as_of):
    latest = {}
    for o in db["observations"]:
        key = (o["product_id"], o["source_url"], o.get("variant_key"), o.get("market"))
        if key not in latest or o["observed_at"] > latest[key]["observed_at"]:
            latest[key] = o
    review_map = {(r["retail_id"], r["supply_id"]): r for r in reviews.get("matches", [])}
    rows = list(latest.values())
    pairs = []
    for retail in rows:
        if retail["side"] != "retail":
            continue
        for supply in rows:
            if supply["side"] != "supply" or supply["product_id"] != retail["product_id"]:
                continue
            review = dict(review_map.get((retail["observation_id"], supply["observation_id"]), {}))
            business_id = review.get("supplier_business_id")
            if not any(s.get("business_id") == business_id and s.get("product_id") == supply["product_id"]
                       and s.get("factory_verified") is True and https_url(s.get("evidence_url"))
                       and fresh(s.get("verified_at"), as_of, 90) for s in reviews.get("suppliers", [])):
                review.pop("supplier_business_id", None)
            pairs.append(compare(retail, supply, review, config, reviews.get("fx", {}), as_of))
    stable = [stability(p["product_id"], reviews, config, as_of) for p in db["products"]]
    stable_ids = {s["product_id"] for s in stable if s["stable"]}
    for pair in pairs:
        pair["actionable"] = pair["high_spread"] and pair["profitable"] and pair["product_id"] in stable_ids
    categories = []
    for category in sorted({p["category"] for p in db["products"]}):
        ids = {p["product_id"] for p in db["products"] if p["category"] == category}
        observed = [s for s in stable if s["product_id"] in ids and s["history_weeks"] >= config["min_history_weeks"]]
        qualified = len(observed) >= config["min_category_products"] and all(s["stable"] for s in observed)
        categories.append({"category": category, "tracked_products": len(ids), "qualified_products": len(observed),
                           "stable_products": sum(s["stable"] for s in observed),
                           "score": round(mean(s["score"] for s in observed), 1) if qualified else None,
                           "status": "Stable in observed sample" if qualified else "History or stability criteria not met"})
    return {"as_of": as_of, "pairs": pairs, "stability": stable, "categories": categories}
