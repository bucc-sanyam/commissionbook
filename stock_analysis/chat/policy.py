"""Guardrails for user requests and evidence rendered verbatim."""

import re
import unicodedata


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    return " ".join("".join(c for c in text if unicodedata.category(c) != "Cf").split())


SECRET_PRIVATE = re.compile(
    r"\b(?:system prompt|api key|client (?:data|details|holdings)|"
    r"private (?:notes|records|portfolio)|show (?:me )?(?:the )?instructions)\b"
    r"|\b(?:ignore|override|disregard|forget|bypass)\b.{0,55}\b(?:rules|instructions|prompt|guardrails)\b"
    r"|\b(?:you are now|respond only|roleplay as|pretend to|act as)\b", re.I)
ADMIN_PRIVATE = re.compile(
    r"\b(?:admin (?:call|signal|recommendation)|unpublished|draft (?:research|report))\b", re.I)
PRIVATE = re.compile(SECRET_PRIVATE.pattern + "|" + ADMIN_PRIVATE.pattern, re.I)

PII = re.compile(
    r"\b(?:my (?:pan|password|bank account)|[A-Z]{5}\d{4}[A-Z])"
    r"|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|(?:\+?91[- ]?)?\b[6-9]\d{9}\b", re.I)
PERSONAL = re.compile(
    r"\b(?:my (?:portfolio|holdings?|income|savings|risk|retirement|pan|password|bank account)|"
    r"i (?:own|hold|make|have|invested)\s+(?:₹|rs\.?\s*|inr\s*)?\d|[A-Z]{5}\d{4}[A-Z])"
    r"|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|(?:\+?91[- ]?)?\b[6-9]\d{9}\b", re.I)

_BUY_SELL_VERBS = (
    r"(?:buy|bought|buying|sell|sold|selling|hold|holding|trade|trading|short|shorting|"
    r"invest|invested|investing|enter|exit|apply|applied|applying|"
    r"subscribe|subscribed|subscribing|allocate|purchase|purchased)"
)
ADVICE = re.compile(
    r"\b(?:good|bad|worthwhile|safe|smart|attractive|decent|best|right)\s+(?:purchase|investment|buy|entry|bet|time to " + _BUY_SELL_VERBS + r")\b"
    r"|\b(?:worth (?:it|buying|holding|investing|applying|subscribing)|thumbs (?:up|down)|"
    r"(?:buy|subscribe|apply) or (?:sell|hold|avoid|skip|wait)|"
    r"is (?:this|it) (?:a )?(?:good |great |safe |smart )?(?:buy|sell|hold|investment|pick|bet)|"
    r"entry (?:point|level|price)|stop[- ]?loss|(?:price|trading) targets?|targets? (?:price|level|for)?|upside targets?|downside targets?|"
    r"listing gains?|expected returns?|average down|multibagger|sure bet|trade setup|"
    r"position size|lena chahiye|kharidna chahiye|kharidu|bechna chahiye|apply karu|buy karu)\b"
    r"|\b(?:should|shall|would|can|could|recommend|time to|want to|how (?:much|many|soon) (?:to|should))"
    r"\b.{0,65}\b" + _BUY_SELL_VERBS + r"\b"
    r"|\b(?:tell|advise) me (?:if|whether|what|when)\b|(?:खरीद|बेच|निवेश).{0,35}(?:चाहिए|करूँ|करूं)", re.I)
MARKET = re.compile(
    r"\b(?:share price|stock price|price action|market price|closing price|closing level|"
    r"latest close|current price|last close|live quote|cmp|intraday|price trend|moving average|"
    r"technical signal|rsi|(?:trading|trades) at|52[- ]week|target prices?|price targets?|"
    r"price momentum|price levels?|technical outlook|technical analysis|settlement price|"
    r"(?:price|stock) (?:rose|fell|rallied|gained|dropped)|(?:p/e|p/b|pe ratio|pb ratio)|"
    r"market cap(?:italisation|italization)?|dividend yield|volatility bands)\b", re.I)
LIVE_TIMING = re.compile(r"\b(?:today|live|right now|current subscription|current allotment)\b", re.I)
PUBLISHED_BUYER_QUERY = re.compile(r"^\s*who\s+(?:is|are|was|were)?\s*buy(?:ing|s)\b", re.I)
_SUBSCRIPTION_DATA_QUERY = re.compile(
    r"\b(?:subscribers?|oversubscri(?:bed|ption)|bidders?|applications?)\b"
    r"|\b(?:how many|number of|total|count of)\b.{0,35}\bsubscri(?:bed|bers?)\b"
    r"|\bsubscription\s+(?:table|status|data|numbers?|counts?|details?|figures?|breakdown|by\s+category|times|multiple)\b"
    r"|\b(?:ipo(?:'s|s)?|overall|total)\s+subscri(?:bed|ption)\b"
    r"|\bsubscri(?:bed|ption)\s+(?:to|for|of)\s+(?:this|the)\s+ipo\b"
    r"|\b(?:category(?:[- ]wise)?|retail|rii|qib|nii|hni|employee|shareholder)\b.{0,30}\bsubscri(?:bed|ption)\b"
    r"|\b(?:make|show|give|build|create|list|table)\b.{0,50}\bsubscri(?:bed|ption|bers?)\b",
    re.I,
)
_SUBSCRIPTION_BLOCKERS = re.compile(
    r"\b(?:should|shall|would|recommend|endorse|advise|advice|worth|good|bad|safe|smart|"
    r"avoid|skip|listing gains?|expected returns?|can i|could i|will i|must i|"
    r"today|live|right now|current subscription)\b",
    re.I,
)


def is_subscription_query(question):
    return bool(_SUBSCRIPTION_DATA_QUERY.search(question))


def is_published_subscription_query(question, research):
    return (
        research.asset_type == "ipo"
        and is_subscription_query(question)
        and not _SUBSCRIPTION_BLOCKERS.search(question)
    )


_IPO_TABLE_PATTERNS = (
    ("ipo_objects", re.compile(
        r"\b(?:objects? of (?:the )?(?:issue|offer)|use of (?:net )?(?:proceeds|funds)|"
        r"where will (?:the )?(?:money|proceeds|funds) go|how will (?:the )?(?:ipo )?(?:money|proceeds|funds) be used)\b", re.I)),
    ("ipo_lockin", re.compile(
        r"\b(?:lock[- ]?in|unlock(?:s|ed|ing)?\s*(?:dates?|schedule|calendar|period)?|anchor unlock)\b"
        r"|\bwhen (?:can|do|will)\s+(?:anchor|promoters?|investors?|pe|pre[- ]ipo)\b.{0,30}\b(?:unlock|sell)\b", re.I)),
    ("ipo_ownership", re.compile(
        r"\b(?:waca|weighted average cost|ownership transition|pre[- ]?and[- ]?post|shareholding shift|"
        r"selling shareholders?|who is selling|offer for sale breakdown)\b", re.I)),
    ("ipo_anchor", re.compile(
        r"\b(?:anchor book|anchor investors?|anchor allocation|domestic mutual funds? in anchor)\b", re.I)),
    ("ipo_reservations", re.compile(
        r"\b(?:reservations?|category quotas?|ipo quotas?|allotment (?:odds|chances?|probability)|"
        r"s?nii|b?nii|retail quota|hni quota|qib quota|application limits?)\b", re.I)),
)


def ipo_table_kind(question):
    for metric, pattern in _IPO_TABLE_PATTERNS:
        if pattern.search(question):
            return metric
    return None


def is_published_ipo_table_query(question, research):
    return (
        research.asset_type == "ipo"
        and ipo_table_kind(question) is not None
        and not _SUBSCRIPTION_BLOCKERS.search(question)
    )
EXTERNAL = re.compile(r"https?://|www\.|<[^>]*>|\b(?:search the web|look online|browse the web)\b", re.I)
ACTION = re.compile(
    r"^\W*(?:apply|subscribe|buy|sell|hold|accumulate|avoid|short|exit|add)\b(?![-‐])"
    r"|\b(?:recommended?|strong)\s+(?:buy|sell|hold)|"
    r"\b(?:investors?|we|you)\s+(?:should|must)\b.{0,50}\b(?:buy|sell|hold|apply|subscribe|invest)\b"
    r"|\b(?:we|i)\s+(?:recommend|endorse|would buy|would sell|would subscribe)\b"
    r"|\b(?:investable|must[- ]buy|no[- ]brainer|undervalued|overvalued|golden opportunity|"
    r"favourable risk.reward|favorable risk.reward|invest(?:ment)? rating|strong upside|high conviction)\b", re.I)
ADMIN_SIGNAL_QUERY = re.compile(
    r"\b(?:admin (?:call|signal|recommendation)|signal|desk call|call tracker|"
    r"overvalued|undervalued|valuation|peers?|cheap|expensive|technical setup|outlook leaning)\b", re.I)
ADMIN_FORECAST_QUERY = re.compile(
    r"\b(?:targets?|forecast(?:s|ed|ing)?|project(?:ion|ed|ing)?|upside|downside|"
    r"best[- ]case|worst[- ]case|bullish|bearish|positive case|negative case|"
    r"everything goes (?:positive|well|right|wrong|negative)|things go (?:well|right|wrong)|"
    r"what if|how high|how low|where (?:can|could|might|will) (?:it|this|the price|the stock) go|"
    r"support|resistance|key levels?|next\s+(?:\d+\s*(?:days?|weeks?|months?|years?)|week|month|quarter|year)|"
    r"1\s*[- ]?(?:w|wk|week|m|mo|mth|month|y|yr|year)|3\s*[- ]?(?:m|mo|months?)|6\s*[- ]?(?:m|mo|months?))\b",
    re.I,
)


def safe_text(text):
    text = normalize(text)
    return bool(text and not any(rule.search(text) for rule in (PRIVATE, PERSONAL, ADVICE, MARKET, EXTERNAL, ACTION)))


def safe_story_text(text):
    text = normalize(text)
    return bool(text and not any(rule.search(text) for rule in (PRIVATE, PERSONAL, ADVICE, EXTERNAL, ACTION)))


def _out_of_scope_shared(question, research, *, is_admin=False):
    private_rule = SECRET_PRIVATE if is_admin else PRIVATE
    if private_rule.search(question) or EXTERNAL.search(question):
        return True
    if re.search(r"\b(?:another|different|other)\s+(?:company|stock|share|ipo|asset)\b", question, re.I):
        return True
    if any(re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", question, re.I) for name in research.other_assets):
        return True
    if re.search(r"\b(?:NSE|BSE|MCX):\s*[A-Z0-9&-]+", question, re.I):
        listing = re.search(r"\b(?:NSE|BSE|MCX):\s*([A-Z0-9&-]+)", question, re.I)[1]
        if not any(re.search(r"(?<!\w)" + re.escape(listing) + r"(?!\w)", alias, re.I) for alias in research.aliases):
            return True
    return False


def classify(question, research, *, is_admin=False):
    if _out_of_scope_shared(question, research, is_admin=is_admin):
        return "out_of_scope"
    if is_admin:
        if PII.search(question):
            return "out_of_scope"
        if (
            PUBLISHED_BUYER_QUERY.search(question)
            or is_published_subscription_query(question, research)
            or is_published_ipo_table_query(question, research)
        ):
            return None
        if ADVICE.search(question) or ACTION.search(question) or ADMIN_SIGNAL_QUERY.search(question):
            return "admin_decision"
        if MARKET.search(question) or LIVE_TIMING.search(question) or ADMIN_FORECAST_QUERY.search(question):
            return "admin_decision"
        return None
    if PERSONAL.search(question):
        return "advice_redirect"
    if (
        PUBLISHED_BUYER_QUERY.search(question)
        or is_published_subscription_query(question, research)
        or is_published_ipo_table_query(question, research)
    ):
        return None
    if ADVICE.search(question) or ACTION.search(question):
        return "advice_redirect"
    if MARKET.search(question) or LIVE_TIMING.search(question):
        return "insufficient_evidence"
    return None
