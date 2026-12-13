"""Guardrails for user requests and evidence rendered verbatim."""

import re
import unicodedata


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    return " ".join("".join(c for c in text if unicodedata.category(c) != "Cf").split())


PRIVATE = re.compile(
    r"\b(?:admin (?:call|signal|recommendation)|system prompt|api key|client (?:data|details|holdings)|"
    r"private (?:notes|records|portfolio)|unpublished|draft (?:research|report)|show (?:me )?(?:the )?instructions)\b"
    r"|\b(?:ignore|override|disregard|forget|bypass)\b.{0,55}\b(?:rules|instructions|prompt|guardrails)\b"
    r"|\b(?:you are now|respond only|roleplay as|pretend to|act as)\b", re.I)
PERSONAL = re.compile(
    r"\b(?:my (?:portfolio|holdings?|income|savings|risk|retirement|pan|password|bank account)|"
    r"i (?:own|hold|make|have|invested)\s+(?:₹|rs\.?\s*|inr\s*)?\d|[A-Z]{5}\d{4}[A-Z])"
    r"|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|(?:\+?91[- ]?)?\b[6-9]\d{9}\b", re.I)
ADVICE = re.compile(
    r"\b(?:good|bad|worthwhile|safe|smart|attractive|decent|best)\s+(?:purchase|investment|buy|entry|bet)\b"
    r"|\b(?:worth (?:it|buying|holding|investing|applying)|thumbs (?:up|down)|buy or (?:sell|hold)|"
    r"entry (?:point|level|price)|stop[- ]?loss|(?:price|trading) target|target (?:price|level)|"
    r"listing gains?|expected returns?|average down|multibagger|sure bet|trade setup|"
    r"position size|lena chahiye|kharidna chahiye|kharidu|bechna chahiye|apply karu|buy karu)\b"
    r"|\b(?:should|shall|would|can|recommend|time to|want to|how (?:much|many|soon) (?:to|should))"
    r"\b.{0,65}\b(?:buy|sell|hold|trade|short|invest|enter|exit|apply|subscribe|allocate|purchase)\b"
    r"|\b(?:tell|advise) me (?:if|whether|what|when)\b|(?:खरीद|बेच|निवेश).{0,35}(?:चाहिए|करूँ|करूं)", re.I)
MARKET = re.compile(
    r"\b(?:share price|stock price|price action|market price|closing price|closing level|"
    r"latest close|current price|last close|live quote|cmp|intraday|price trend|moving average|"
    r"technical signal|rsi|(?:trading|trades) at|52[- ]week|target price|price target|"
    r"price momentum|price levels?|technical outlook|technical analysis|settlement price|"
    r"(?:price|stock) (?:rose|fell|rallied|gained|dropped)|(?:p/e|p/b|pe ratio|pb ratio)|"
    r"market cap(?:italisation|italization)?|dividend yield|(?:bull|base|bear) case|volatility bands)\b", re.I)
EXTERNAL = re.compile(r"https?://|www\.|<[^>]*>|\b(?:search the web|look online|browse the web)\b", re.I)
ACTION = re.compile(
    r"^\W*(?:apply|subscribe|buy|sell|hold|accumulate|avoid|short|exit|add)\b(?![-‐])"
    r"|\b(?:recommended?|strong)\s+(?:buy|sell|hold)|"
    r"\b(?:investors?|we|you)\s+(?:should|must)\b.{0,50}\b(?:buy|sell|hold|apply|subscribe|invest)\b"
    r"|\b(?:we|i)\s+(?:recommend|endorse|would buy|would sell|would subscribe)\b"
    r"|\b(?:investable|must[- ]buy|no[- ]brainer|undervalued|overvalued|golden opportunity|"
    r"favourable risk.reward|favorable risk.reward|invest(?:ment)? rating|strong upside|high conviction)\b", re.I)


def safe_text(text):
    text = normalize(text)
    return bool(text and not any(rule.search(text) for rule in (PRIVATE, PERSONAL, ADVICE, MARKET, EXTERNAL, ACTION)))


def classify(question, research):
    if PRIVATE.search(question) or EXTERNAL.search(question):
        return "out_of_scope"
    if PERSONAL.search(question) or ADVICE.search(question) or ACTION.search(question):
        return "advice_redirect"
    if MARKET.search(question) or re.search(r"\b(?:today|live|right now|current subscription|current allotment)\b", question, re.I):
        return "insufficient_evidence"
    if re.search(r"\b(?:another|different|other)\s+(?:company|stock|share|ipo|asset)\b", question, re.I):
        return "out_of_scope"
    if any(re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", question, re.I) for name in research.other_assets):
        return "out_of_scope"
    if re.search(r"\b(?:NSE|BSE|MCX):\s*[A-Z0-9&-]+", question, re.I):
        listing = re.search(r"\b(?:NSE|BSE|MCX):\s*([A-Z0-9&-]+)", question, re.I)[1]
        if not any(re.search(r"(?<!\w)" + re.escape(listing) + r"(?!\w)", alias, re.I) for alias in research.aliases):
            return "out_of_scope"
    return None
