"""Bounded keyword matching for supplied headlines."""
import re

from .sources import MARKET_SOURCE_IDS, TECH_SOURCE_IDS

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


_TECH = keyword_pattern(("artificial intelligence", "AI", "semiconductor", "semiconductors",
                         "chips", "chipmaker", "data center", "data centre", "cloud", "antitrust",
                         "technology", "cybersecurity", "software", "robotics", "chip", "OpenAI"))
_MARKET = keyword_pattern(MARKET_TERMS)
_MACRO = keyword_pattern((*_DIRECT_INDEX_TERMS, "RBI", "SEBI", "rupee", "bond yields", "CPI",
                          "inflation", "GDP", "Fed", "monetary policy", "repo rate", "FII", "FPI"))
_INDIA = keyword_pattern((*_DIRECT_INDEX_TERMS, "India", "Indian", "rupee", "SEBI", "RBI"))
_MATERIAL = re.compile(
    r"\b(?:earnings|acquir\w+|merger|launch\w*|invest\w*|funding|policy|regulat\w+|"
    r"ban(?:s|ned)?|tariff\w*|rate\w*|outage\w*|breach\w*|surge\w*|rise\w*|drop\w*|"
    r"fall\w*|record|approval|inflation|growth|profit\w*)\b", re.I)


def important_candidates(items, market_ids):
    """Rank only sourced market and technology stories, ahead of any display limit."""
    result = {"markets": [], "technology": []}
    for item in items:
        if item.kind == "discovery" or not item.url.startswith("https://"):
            continue
        text = f"{item.title} {item.summary}"
        material = bool(_MATERIAL.search(text))
        dedicated = item.source_id in TECH_SOURCE_IDS
        tech = dedicated or (bool(_TECH.search(item.title)) and material
                             and not re.search(r"\b(?:shares?|stock|share price)\b", item.title, re.I))
        market = (bool(_MARKET.search(text)) or item.item_id in market_ids) and (
            material or bool(_INDIA.search(text)) or item.kind == "official" or item.item_id in market_ids)
        if tech:
            result["technology"].append((3 * material + 3 * dedicated + bool(_TECH.search(item.title))
                                         + (item.kind == "official"), item))
        elif market:
            result["markets"].append((2 * material + 2 * bool(_INDIA.search(item.title)) + 4 * bool(_MACRO.search(item.title))
                                      + 2 * (item.source_id in MARKET_SOURCE_IDS)
                                      + (item.item_id in market_ids) + bool(item.summary), item))
    return {category: sorted(ranked, key=lambda entry: (entry[0], entry[1].published_at), reverse=True)
            for category, ranked in result.items()}
