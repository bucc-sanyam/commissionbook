"""Bounded keyword matching for supplied headlines."""
import re

MARKET_TERMS = ("nifty", "sensex", "bank nifty", "nifty bank", "rbi", "repo rate", "monetary policy",
                "inflation", "cpi", "gdp", "fii", "fpi", "rupee", "bond yield", "crude", "federal reserve",
                "us fed", "fomc", "sebi", "budget", "gst")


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
    return ([i for i in items if i.kind == "official"] +
            [i for i in items if i.kind != "official" and pattern.search(i.title)])[:limit]
