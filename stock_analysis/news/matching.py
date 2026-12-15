"""Bounded keyword matching for supplied headlines."""
import re

from .sections import SECTIONS
from .sources import INDIA_SOURCE_IDS, MARKET_SOURCE_IDS, TECH_SOURCE_IDS, WORLD_SOURCE_IDS


def keyword_pattern(keywords):
    parts = [re.escape(k.strip()) for k in keywords if k and k.strip()]
    return re.compile(r"(?<!\w)(?:" + "|".join(parts) + r")(?!\w)", re.IGNORECASE) if parts else None


def match_assets(items, assets, *, per_asset):
    result = {}
    for asset in assets:
        pattern = keyword_pattern(asset.keywords)
        result[asset.asset_id] = [item.item_id for item in items if pattern and pattern.search(item.title + " " + item.summary)][:per_asset]
    return result


# Index attribution requires a broad subject in the headline itself. A mention of
# a benchmark in the description of an individual company's story isn't evidence.
_WRAPPER = re.compile(r"^(?:(?:stock )?markets?|sensex|nifty(?: 50)?|bank nifty|precious metals?|commodit(?:y|ies)(?: watch)?)"
                      r"(?: today| live| updates?| highlights?)*\s*[:|]\s*", re.I)
_REGION = re.compile(r"^(?:india(?:n|['’]s)?|domestic|asian?|global|world|us|u\.s\.?|european) ", re.I)
_EQUITY_TRADING = re.compile(
    r"\b(?:ipos?|fpos?|multibagger|stock(?! market| index| exchange)|stocks to (?:buy|watch)|"
    r"buzzing stocks?|stocks? in focus|top stocks?|\d+\s+stocks?\b|200[- ]?dma|50[- ]?dma|"
    r"shares? (?:of|price|target)|target price|price target|buyback|dividend|bonus issue|"
    r"promoters?|q[1-4](?:fy\d+)?|net (?:profit|loss)|quarterly (?:results|earnings|revenue|profits?)|"
    r"earnings (?:report|beat|miss|guidance)|(?:beats?|misses) on earnings|"
    r"index inclusion|joins? (?:the )?nifty|(?:out|under)performs? (?:the )?(?:nifty|sensex))\b", re.I)
_ISSUER = re.compile(
    r"(?:" + _EQUITY_TRADING.pattern + r"|"
    r"\b(?:(?:revenue|profits?|sales) (?:jump\w*|grow\w*|rose|rise\w*|fall\w*|surge\w*)|"
    r"(?:venture|seed|series [a-z]) (?:capital|funding|round)|funding round)\b)", re.I)
_FUNDRAISING = re.compile(r"\b(?:raises?|raised|raising|secures?|secured|bags?) (?:another |over |nearly )?"
                          r"(?:funds?\b|capital\b|funding\b|(?:[$€£₹]|rs\.? |usd |inr )\s*\d)", re.I)
_NON_INDEX = re.compile(
    r"\b(?:ltd|limited|corp|inc|stake|earnings|jewell?ers?|jewell?ery|miners?|mining|gold loans?|technologies|"
    r"penalt(?:y|ies)|fines?|fraud|constituents?|probes?|investigat\w+|suspends?|appoints?|"
    r"predict\w*|forecasts?|tomorrow|breakout|resistance|(?:may|could|likely to|expected to) "
    r"(?:open|close|rise|fall|rally|jump|drop|gain|reach|test|cross))\b", re.I)
_BANK = re.compile(r"(?:bank\s*nifty|nifty (?:private |psu )?bank|(?:private |psu |public sector )?banks|"
                   r"banking (?:sector|index|stocks|shares|system)|bank (?:stocks|shares|credit|deposits|lending)|"
                   r"credit growth|deposit growth)\b", re.I)
_BENCHMARK = re.compile(r"(?:(?:gift |nse )?nifty(?:50)?|(?:bse )?sensex)\b", re.I)
_BROAD = re.compile(r"(?:equities|shares|stocks|(?:stock |equity )?markets?|benchmark indices|"
                    r"wall street|nasdaq|s&p 500|dow jones|fiis?|fpis?|foreign investors|"
                    r"sebi|(?:union )?budget|gdp|gst|tariffs?|(?:brent )?crude|oil prices?)\b", re.I)
_MONETARY = re.compile(r"(?:rbi|reserve bank of india|fed(?:eral reserve)?|fomc|mpc|monetary policy|"
                       r"(?:repo|interest|policy) rates?|(?:retail |wholesale )?inflation|cpi|wpi|"
                       r"rupee|inr|(?:government |treasury )?(?:bonds|bond yields?))\b", re.I)
_BULLION = re.compile(r"(?:(?:mcx|spot|comex) )?(?:gold|silver|bullion)\b"
                      r"(?=$|[, :/-]*(?:and |& )?(?:gold|silver|price\w*|rates?|futures?|trades?|"
                      r"on|at|hits?|rall\w+|ris\w+|gains?|surge\w*|slip\w*|fall\w*|drop\w*|jump\w*|"
                      r"climb\w*|touch\w*|steady|muted|flat|weak\w*|recover\w*|rebound\w*|extend\w*|"
                      r"soar\w*|tumble\w*|plunge\w*|edge\w*|dip\w*|tick\w*|hold\w*|pause\w*|"
                      r"retreat\w*|advance\w*|settle\w*|close\w*|open\w*|up|down|cross\w*|today|"
                      r"slides?|eases?)\b)", re.I)
_SECTOR = re.compile(r"\b(?:bank(?:ing)?|energy|it|auto|financial|metal|oil|pharma|tech|realty|"
                     r"indian|global|asian?|domestic|us|world|european)\s+(?:shares|stocks)\b", re.I)
_NAMED_LENDER = re.compile(
    r"\b(?!(?:central|reserve|world|private|state|public|psu|nifty|"
    r"investment|commercial|national|indian|asia|us|european|the)\b)"
    r"(?-i:[A-Z][a-z]+|[A-Z]{2,6})(?:\s+(?-i:[A-Z][a-z]+)){0,2}\s+bank\s+"
    r"(?:shares|stocks?|rose|rises|falls|fell|gains?|jumps?|leads?|drops?|hits?|"
    r"weighs?|drags?|slips?|sinks?|tumbles?|slides?|climbs?|surges?|rall\w*|advances?|"
    r"declines?|dips?|reports?|posts?|buys?|sells?|profits?|cuts?|raises?|plans?|faces?)\b",
    re.I,
)
_CAUSE_ENTITY = re.compile(
    r"\bas\s+(?!(?:indian|global|asian?|us|u\.s\.|european|domestic|bank(?:ing)?|psu|private|public|"
    r"it|auto|metal|oil|energy|pharma|realty|fii|fpi|rbi|fed|gold|silver|bullion|crude|rupee|"
    r"inflation|rates?|yields?|markets?|equities|shares|stocks|investors|traders|buyers|sellers|"
    r"heavyweights|sectors?|broad|central|bond|treasury|global|macro|trade)\b)"
    r"(?-i:[A-Z][A-Za-z0-9&.-]{1,})(?:\s+(?-i:[A-Z][A-Za-z0-9&.-]{1,})){0,2}\s+"
    r"(?:rose|rises|falls|fell|drops?|slips?|gains?|surges?|jumps?|weighs?|drags?|sinks?|tumbles?|slides?|rall\w*|leads?|led)\b",
    re.I,
)


def is_stock_specific(text):
    """Company news is still matched separately by match_assets."""
    if not text:
        return False
    if _ISSUER.search(text) or _FUNDRAISING.search(text) or _NAMED_LENDER.search(text) or _CAUSE_ENTITY.search(text):
        return True
    # Distinguish e.g. "Tata shares rise" from "Indian shares rise".
    return bool(re.search(r"\b[\w&.-]+ shares\b", _SECTOR.sub("", text), re.I))


def _is_equity_ticker_story(text):
    if not text:
        return False
    if _EQUITY_TRADING.search(text) or _NAMED_LENDER.search(text) or _CAUSE_ENTITY.search(text):
        return True
    return bool(re.search(r"\b[\w&.-]+ shares\b", _SECTOR.sub("", text), re.I))


def _subject(title):
    subject = _WRAPPER.sub("", " ".join(title.split())).casefold().removeprefix("the ")
    return _REGION.sub("", subject)


def index_eligible(title, index_id=None):
    """Return whether a title can support this index, or either index if unspecified."""
    if not title or index_id not in (None, "idx_nifty50", "idx_banknifty"):
        return False
    if is_stock_specific(title) or _NON_INDEX.search(title):
        return False
    subject = _subject(title)
    if _MONETARY.match(subject) or _BULLION.match(subject):
        return True
    if _BANK.match(subject):
        return index_id != "idx_nifty50" or bool(re.search(r"\b(?:nifty ?50|sensex)\b", subject, re.I))
    if _BENCHMARK.match(subject) or _BROAD.match(subject):
        return index_id != "idx_banknifty" or bool(_BANK.search(subject))
    return False


def market_items(items, *, limit):
    def priority(item):
        subject = _subject(item.title)
        # Stable within a tier so the collector's newest-first ordering survives.
        return (item.kind == "discovery" or item.source_id == "gn_in_biz",
                not (_BENCHMARK.match(subject) or _BANK.match(subject) or _BULLION.match(subject)),
                not bool(item.summary) and item.kind != "official")

    return sorted((item for item in items if index_eligible(item.title)), key=priority)[:limit]


_TECH = keyword_pattern((
    "artificial intelligence", "AI", "machine learning", "LLM", "generative AI",
    "semiconductor", "semiconductors", "chips", "chipmaker", "GPU", "data center",
    "data centre", "cloud", "antitrust", "technology", "cybersecurity", "ransomware",
    "hackers", "software", "robotics", "quantum", "space", "satellite", "telecom",
    "5G", "6G", "OpenAI", "Anthropic", "Nvidia", "Apple", "Microsoft", "Google",
    "Meta", "autonomous", "driverless", "open source", "startup", "fintech", "UPI",
    "digital public infrastructure", "deep tech", "chip",
))
_INDIA = keyword_pattern((
    "India", "Indian", "New Delhi", "Delhi", "Mumbai", "Bengaluru", "Chennai", "Kolkata",
    "Hyderabad", "Parliament", "Lok Sabha", "Rajya Sabha", "Supreme Court", "Cabinet",
    "NITI", "ISRO", "Railways", "NPCI", "UPI", "Ministry", "Centre", "Modi",
))
_PUBLIC = keyword_pattern((
    "government", "policy", "court", "parliament", "cabinet", "election", "elections",
    "climate", "health", "education", "infrastructure", "transport", "energy", "trade",
    "diplomacy", "conflict", "talks", "ceasefire", "floods", "earthquake", "sanctions",
    "law", "treaty", "treaties", "reforms", "economy", "summit", "security", "defence",
    "defense", "border", "tariff", "tariffs", "deal", "export", "exports", "import",
    "imports", "budget", "employment", "jobs", "manufacturing", "agriculture", "farmers",
))
_MATERIAL = re.compile(
    r"\b(?:acquir\w+|merger|launch\w*|invest\w*|funding|policy|regulat\w+|"
    r"ban(?:s|ned)?|tariff\w*|rate\w*|outage\w*|breach\w*|record|approv\w*|inflation|growth|"
    r"unveil\w*|deploy\w*|build\w*|develop\w*|warn\w*|rule\w*|strike\w*|deal\w*|pact\w*)\b", re.I)
_PROMO = re.compile(
    r"\b(?:best deals?|coupon|discounts?|horoscope|wordle|quizzes|gift guide|crossword|"
    r"how to watch|shopping guide|sponsored|promo code|unboxing|podcast|as it happened|"
    r"review:|hands-on)\b", re.I)


def important_candidates(items, market_ids):
    """Give each item a single section before shortlisting and cross-source deduplication."""
    result = {key: [] for key, _ in SECTIONS}
    for item in items:
        title = item.title
        if (item.kind == "discovery" or not item.url.startswith("https://")
                or _PROMO.search(title) or _is_equity_ticker_story(title)):
            continue
        domestic = item.source_id in INDIA_SOURCE_IDS or bool(_INDIA.search(title))
        dedicated = item.source_id in TECH_SOURCE_IDS
        material = bool(_MATERIAL.search(title))
        score = 2 * bool(item.summary) + material
        if index_eligible(title, None):
            category = "markets"
            score += 2 * (item.source_id in MARKET_SOURCE_IDS) + (item.item_id in market_ids) + (item.kind == "official")
        elif dedicated or _TECH.search(title):
            category = "technology"
            score += 2 * dedicated + bool(_TECH.search(title))
        elif is_stock_specific(title):
            continue
        elif domestic and (item.source_id in INDIA_SOURCE_IDS or _PUBLIC.search(title)):
            category = "india"
            score += 2 * bool(_PUBLIC.search(title)) + (item.source_id in INDIA_SOURCE_IDS)
        elif item.source_id in WORLD_SOURCE_IDS or (item.source_id in {"bbc_business", "cnbc_world"} and (_PUBLIC.search(title) or material)):
            category = "world"
            score += 2 * bool(_PUBLIC.search(title)) + (item.source_id in WORLD_SOURCE_IDS)
        else:
            continue
        result[category].append((score, item))
    return {section: sorted(ranked, key=lambda pair: (pair[0], pair[1].published_at), reverse=True)
            for section, ranked in result.items()}
