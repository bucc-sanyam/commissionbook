"""Bounded keyword matching for supplied headlines."""
import re

MARKET_TERMS = (
    "nifty", "nifty 50", "nifty50", "sensex", "bank nifty", "nifty bank", "banknifty",
    "banking", "banks", "private bank", "psu bank", "credit", "rbi", "repo rate",
    "monetary policy", "inflation", "cpi", "gdp", "fii", "fpi", "rupee", "bond yield",
    "crude", "oil", "brent", "federal reserve", "us fed", "fed rate", "fomc", "sebi",
    "budget", "gst", "tariff", "wall street", "s&p 500", "nasdaq", "stocks", "shares",
    "markets", "gold",
)
_DIRECT_INDEX_TERMS = ("nifty", "nifty 50", "nifty50", "sensex", "bank nifty", "nifty bank", "banknifty")
_INDEX_PRIORITY_TERMS = ("banking", "banks", "private bank", "psu bank", "rbi", "repo rate", "fii", "rupee", "federal reserve", "us fed", "fomc")


def keyword_pattern(keywords):
    parts = [re.escape(k.strip()) for k in keywords if k and k.strip()]
    return re.compile(r"(?<!\w)(?:" + "|".join(parts) + r")(?!\w)", re.IGNORECASE) if parts else None


def match_assets(items, assets, *, per_asset):
    result = {}
    for asset in assets:
        pattern = keyword_pattern(asset.keywords)
        result[asset.asset_id] = [item.item_id for item in items if pattern and pattern.search(item.title + " " + item.summary)][:per_asset]
    return result


def market_items(items, *, limit):
    pattern = keyword_pattern(MARKET_TERMS)
    direct_pat = keyword_pattern(_DIRECT_INDEX_TERMS)
    priority_pat = keyword_pattern(_INDEX_PRIORITY_TERMS)
    official = [i for i in items if i.kind == "official"]
    pub = [i for i in items if i.kind != "official" and pattern and pattern.search(i.title + " " + i.summary)]
    direct_pub = [i for i in pub if direct_pat and direct_pat.search(i.title + " " + i.summary)]
    prio_pub = [i for i in pub if i not in direct_pub and priority_pat and priority_pat.search(i.title + " " + i.summary)]
    other_pub = [i for i in pub if i not in direct_pub and i not in prio_pub]
    ordered_pub = direct_pub + prio_pub + other_pub
    # Cap official releases so Indian equity, banking, and global macro headlines are never crowded out.
    official_cap = max(limit - len(ordered_pub), min(len(official), max(4, limit // 4)))
    selected = ordered_pub[: max(0, limit - official_cap)] + official[:official_cap]
    if len(selected) < limit:
        seen = {i.item_id for i in selected}
        selected.extend(i for i in ordered_pub + official if i.item_id not in seen)
    return selected[:limit]
