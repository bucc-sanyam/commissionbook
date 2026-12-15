"""Extract distinct, source-verifiable facts from bounded feed descriptions."""
import re
from collections import Counter
from functools import lru_cache

from .feeds import google_topic_title
from .sections import MAX_STORIES, PER_SECTION

_LIVE = re.compile(r"^(?:[^:|]{1,65}\|\s*)?[^:|]{1,75}\b(?:live(?: updates?)?|market highlights)\s*:\s*", re.I)
_TEASER = re.compile(r"\s*[-|:;,.!?–—]*\s*\b(?:opportunity to buy|should you (?:buy|sell|invest)|"
                     r"buy or sell|what should investors do|what next|is it time to buy)\s*\?\s*$", re.I)
_STOP = set("a an and as at by for from in is it of on the to with today live updates stock market".split())
_ACTION = {"rose": "rise", "rises": "rise", "fell": "fall", "falls": "fall", "slips": "fall",
           "drops": "fall", "dropped": "fall", "gained": "gain", "gains": "gain"}
_END = (
    r"(?<=[.!?])(?:\s*[\"”’'])?"
    r"(?<!\b[A-Z]\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\bNo\.)(?<!\bvs\.)"
    r"(?<!\bCo\.)(?<!\bInc\.)(?<!\bLtd\.)(?<!\bRs\.)(?<!\bSt\.)(?<!\bGov\.)(?<!\bSen\.)(?<!\bRep\.)"
    r"(?<!\bJan\.)(?<!\bFeb\.)(?<!\bMar\.)(?<!\bApr\.)(?<!\bAug\.)(?<!\bSept\.)(?<!\bOct\.)(?<!\bNov\.)(?<!\bDec\.)"
)
_WIRE_PREFIX = re.compile(r"^(?:Mint|Business\s*Line|(?:The )?Economic Times|Reuters|Bloomberg|Investing\.com)"
                          r"\s+report(?:ed|s)\b(?:\s+that\b|\s*[:,])?\s*", re.I)
_WIRE_SLUG = re.compile(r"^[A-Z0-9-]+/[A-Z0-9-]+(?:\s*\([^)]+\))?\s*:\s*")
_BOILERPLATE = re.compile(
    r"\b(?:read more|click here|this live blog is now closed|follow(?: all)? the latest updates|"
    r"watch live|sign up for|subscribe to)\b", re.I,
)
_DANGLING_TAIL = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but", "by", "can", "could",
    "for", "from", "had", "has", "have", "in", "into", "is", "may", "might", "more", "most",
    "of", "on", "or", "other", "said", "should", "some", "than", "that", "the", "to", "was",
    "were", "when", "where", "which", "while", "who", "whose", "will", "with", "would",
})


def headline(text, publisher=""):
    text = " ".join(re.sub(r"[\u200b-\u200d\u2060\ufeff]", "", text or "").split())
    original = text
    if publisher:
        name = re.escape(publisher)
        text = re.sub(r"^" + name + r"\s+report(?:ed|s)(?:\s+that\b|\s*[:,])\s*", "", text, flags=re.I)
        text = re.sub(r"\s+[-–—]\s+" + name + r"$", "", text, flags=re.I)
    text = _TEASER.sub("", _LIVE.sub("", _WIRE_PREFIX.sub("", text))).strip()
    if not original.startswith(text) and text[:2].islower():
        text = text[0].upper() + text[1:]
    return text


def title_and_source(title, publisher, source_id=None):
    if source_id == "gn_in_biz" or publisher == "Google News India Business":
        title, publisher = google_topic_title(title, publisher)
    return headline(title, publisher), publisher


@lru_cache(maxsize=1024)
def _terms(text):
    cleaned = re.sub(r"['’]s\b", "", re.sub(r"\s*\bper\s?cent\b", "%", text.casefold()))
    words = re.findall(r"[+-]?\d+(?:[.,]\d+)*%?|[^\W\d_]+", cleaned)
    out = set()
    for word in words:
        word = _ACTION.get(word, word)
        if len(word) >= 5 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        if word not in _STOP:
            out.add(word)
    return out


def _numbers(terms):
    return {term for term in terms if term[0].isdigit() or term[0] in "+-"}


def same_event(left, right):
    a, b = _terms(headline(left)), _terms(headline(right))
    if not a or not b:
        return left.casefold() == right.casefold()
    if (a ^ b) & {"not", "no", "rise", "gain", "fall", "up", "down", "cut", "hike"}:
        return False
    return a == b or (len(a & b) >= 5 and len(a & b) / len(a | b) >= .62 and _numbers(a) == _numbers(b))


def _adds_context(text, prior):
    """Reject pasted titles, rewrites with filler, and headline lists posing as summaries."""
    terms, old = _terms(text), _terms(prior)
    if not old:
        return True
    if same_event(text, prior) or terms <= old:
        return False
    words = " ".join(re.findall(r"\w+", text.casefold()))
    title_words = " ".join(re.findall(r"\w+", prior.casefold()))
    if len(old) >= 3 and title_words in words:
        return False
    extra = terms - old
    return bool(_numbers(extra)) or (len(extra) >= 2 and len(extra) / len(terms) >= .35)


def _detail(raw, title, publisher):
    text = headline(_WIRE_SLUG.sub("", raw or ""), publisher)
    # Keep a complete fact after a repeated headline, but never splice an unfinished clause.
    if title and text.casefold().startswith(title.casefold()):
        rest = text[len(title):]
        if re.match(r"^(?:\s+[-–—|]|[:;])\s+[A-Z0-9₹$]", rest):
            return rest.lstrip(" -–—|:;")
    # Some publishers repeat the story's topic label before each sentence.
    topic, separator, body = text.partition(": ")
    if separator and title.casefold().startswith(topic.casefold() + ": "):
        return body
    return text


def _complete_sentence(text, *, is_final):
    if not text or text.endswith("...") or "…" in text or _BOILERPLATE.search(text):
        return None
    words = text.split()
    if len(words) > 65:
        return None
    if re.search(r"[.!][\"”’']?$", text):
        return text
    # Some RSS feeds (such as The Hindu and BusinessLine) omit the final period on complete summaries.
    if is_final and len(words) >= 6 and not text.endswith(("?", ",", ";", ":", "-", "—")):
        last_word = re.sub(r"[^\w]+$", "", words[-1]).casefold()
        if last_word and last_word not in _DANGLING_TAIL:
            return text + "."
    return None


def distinct_facts(title, paragraphs):
    """Also works on old payloads whose first report paragraph copied the summary."""
    accepted = []
    for paragraph in paragraphs:
        publisher = paragraph.get("publisher") or ""
        if paragraph.get("source_id") == "gn_in_biz" or publisher.casefold().startswith("google news"):
            continue
        chunks = [chunk for chunk in re.split(_END + r"\s+", paragraph.get("text") or "") if chunk.strip()]
        for idx, raw in enumerate(chunks):
            text = _complete_sentence(_detail(raw, title, publisher), is_final=(idx == len(chunks) - 1))
            if not text:
                continue
            previous = [title, *(part["text"] for part in accepted)]
            if len(_terms(text)) < 3 or not all(_adds_context(text, prior) for prior in previous):
                continue
            accepted.append({**paragraph, "text": text})
            if len(accepted) == 4:
                return accepted
    return accepted


def item_facts(item):
    """Only these sentences may be selected for an index or a covered asset."""
    rows = distinct_facts(item.title, [{"publisher": item.source_name, "text": item.summary,
                                         "source_id": item.source_id}])
    return [row["text"] for row in rows]


def select_stories(events, choices):
    """Gemini ranks stories and selects sentence offsets. Never render generated prose."""
    if not isinstance(choices, list):
        return
    by_id = {event["item_ids"][0]: event for event in events}
    chosen = set()
    counts = Counter()
    for choice in choices[:MAX_STORIES]:
        if not isinstance(choice, dict) or not isinstance(choice.get("id"), str):
            continue
        event = by_id.pop(choice["id"], None)
        offsets = choice.get("facts")
        if event is None or not isinstance(offsets, list):
            continue
        section = event.get("category")
        if counts[section] >= PER_SECTION:
            continue
        report = event["report"]
        if any(type(i) is not int or not 0 <= i < len(report) for i in offsets):
            continue
        event["report"] = [report[i] for i in dict.fromkeys(offsets)][:3]
        event["summary"] = event["report"][0]["text"] if event["report"] else ""
        event["priority"] = 30 - counts[section]
        counts[section] += 1
        chosen.add(choice["id"])
    if chosen or not choices:
        events[:] = [event for event in events if event["item_ids"][0] in chosen]
