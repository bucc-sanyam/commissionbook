# Phase 05 · Briefing engine (`stock_analysis/news/`)

## Goal

Add a Flask-free engine that does three things:

1. Collects the past day's market news from official and publisher RSS feeds, with GDELT as an optional extra source.
2. Matches items to each covered asset.
3. Asks Gemini, with no tools, for a structured impact assessment of Nifty 50, Bank Nifty and every asset. The model may cite only portal-assigned item IDs.

The engine returns a JSON-ready dict. Phase 06 stores and renders it.

Follow `stock_analysis/AGENTS.md`: keep the engine independent of Flask and `portal/`, pass inputs explicitly, and expose a small public entry point. Vercel deploys only `stock_analysis/**/*.py` (see `vercel.json` `includeFiles`), so prompts and schemas must be Python constants, not `.txt` or `.json` files.

## Compliance and safety

- **No Google Search grounding.** Gemini API terms allow grounded results to be shown only to the user who sent the prompt, together with Google Search Suggestions, and forbid caching, storing or modifying them. The portal stores the briefing and shows it to every client. The model therefore sees only items that the portal fetched itself.
- **URLs come only from fetched items.** Remove any URL that appears in model text. Drop item IDs that were not supplied.
- **No investment advice.** The model gives no buy, sell or hold calls, price targets, stop-losses, odds or predicted levels. A post-filter enforces this (see Validation).
- **Headlines only.** Store each item's title, link, source and time plus a summary of at most 300 characters. Never fetch or store full article text. Use a descriptive User-Agent such as `AlderVaneResearchBot/1.0 (+https://alder-vane.vercel.app)`. If a publisher blocks it, drop that feed. Never spoof a browser.
- **Secrets.** The key travels only in the `x-goog-api-key` header. Never log it or put it in exception text, and never send it to the browser. Use `store: false`, so Google keeps no server-side interaction state.

## Module layout

```
stock_analysis/news/
  __init__.py        public API: BriefingConfig, AssetContext, IndexContext, NewsItem,
                     collect_news, build_daily_briefing, GeminiError, DISCLAIMER
  config.py          BriefingConfig.from_env()
  models.py          dataclasses
  sources.py         Feed registry
  feeds.py           fetch, parse, normalise, dedupe and filter by window
  matching.py        keyword matching and market-item selection
  gemini_client.py   minimal REST client (Interactions API)
  prompts.py         SYSTEM_INSTRUCTION, schemas, input renderers
  briefing.py        orchestration, validation and assembly
```

## `config.py`

```python
@dataclass(frozen=True)
class BriefingConfig:
    api_key: str = ""
    model: str = "gemini-3.8-flash"
    timeout_seconds: float = 25.0
    max_assets_per_call: int = 8
    max_parallel_calls: int = 3
    window_hours: int = 36
    max_market_items: int = 30
    max_macro_items_per_call: int = 12
    max_items_per_asset: int = 8

    @classmethod
    def from_env(cls, environ=os.environ) -> "BriefingConfig":
        # GEMINI_API_KEY, GEMINI_MODEL, GEMINI_TIMEOUT_SECONDS, BRIEFING_MAX_ASSETS_PER_CALL,
        # BRIEFING_MAX_PARALLEL_CALLS. Clamp numbers to sane ranges (timeout 5-55, assets 1-15, parallel 1-4).
        ...

    @property
    def enabled(self) -> bool:
        return bool(self.api_key.strip())
```

## `models.py`

```python
@dataclass(frozen=True)
class NewsItem:
    item_id: str          # "N1".. assigned per run, newest first
    url: str              # canonical http(s) URL from the feed
    title: str            # <= 300 chars, plain text
    summary: str          # <= 300 chars, HTML stripped and unescaped
    source_id: str        # "rbi"
    source_name: str      # "Reserve Bank of India"
    kind: str             # "official" | "publisher" | "discovery"
    published_at: str     # ISO 8601 UTC
    fingerprint: str      # sha1 of the canonical URL

@dataclass(frozen=True)
class AssetContext:
    asset_id: str
    name: str
    asset_type: str       # "equity" | "commodity"
    category: str
    keywords: tuple[str, ...]
    thesis: str           # hook, <= 60 words
    drivers: tuple[str, ...] = ()      # <= 5 short phrases
    watch: tuple[str, ...] = ()        # <= 5
    price_note: str | None = None      # "₹1,234.50 close on 9 Dec 2026 (NSE: BLSPOLY)" or a proxy label
    recent_move: str | None = None     # "+2.1% over one month"

@dataclass(frozen=True)
class IndexContext:
    index_id: str          # "idx_nifty50"
    name: str              # "Nifty 50"
    price_note: str | None
    recent_move: str | None
```

## `sources.py`

Every feed below returned HTTP 200 with dated items from this machine on 10 Dec 2026. Moneycontrol returned 403 and is excluded. GDELT returned 429 (rate limited), so treat it as optional.

```python
@dataclass(frozen=True)
class Feed:
    source_id: str
    name: str
    url: str
    kind: str                 # official | publisher
    naive_tz: str = "IST"     # zone for timestamps that carry none

FEEDS: tuple[Feed, ...] = (
    Feed("fed", "Federal Reserve", "https://www.federalreserve.gov/feeds/press_all.xml", "official"),
    Feed("rbi", "Reserve Bank of India", "https://www.rbi.org.in/pressreleases_rss.xml", "official", naive_tz="UTC"),
    Feed("sebi", "SEBI", "https://www.sebi.gov.in/sebirss.xml", "official"),
    Feed("et_markets", "The Economic Times", "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms", "publisher"),
    Feed("mint_markets", "Mint", "https://www.livemint.com/rss/markets", "publisher"),
    Feed("bs_markets", "Business Standard", "https://www.business-standard.com/rss/markets-106.rss", "publisher"),
    Feed("hbl_markets", "BusinessLine", "https://www.thehindubusinessline.com/markets/feeder/default.rss", "publisher"),
)
GDELT_DOC_API = "https://api.gdeltproject.org/api/v2/doc/doc"
```

RBI writes timestamps such as `Wed, 09 Dec 2026 18:30:00` with no zone. They look like midnight IST written in GMT, so treat them as UTC. An error of up to 5.5 hours does not matter in a 36-hour window.

## `feeds.py`

- `fetch_feed(feed, *, client, timeout) -> bytes`: `client.stream("GET", ...)` with a 2 MB cap, as in `portal/backend/prices.py::_chart_result`, plus `follow_redirects=True`, `max_redirects=3`, and HTTPS-only final URLs.
- `parse_feed(xml_bytes, feed) -> list[dict]`: parse with `defusedxml.ElementTree.fromstring`, which blocks XXE and entity expansion. Read RSS `.//item` (`title`, `link`, `description`, `pubDate`, or `{http://purl.org/dc/elements/1.1/}date`) and Atom `.//{http://www.w3.org/2005/Atom}entry` (`title`, `link[@href]`, `summary`, `updated` or `published`).
- `parse_published(value, naive_tz) -> datetime | None`. Try these formats in order:
  1. `email.utils.parsedate_to_datetime` (RFC 822)
  2. `"%d %b, %Y %z"` (SEBI: `09 Dec, 2026 +0530`)
  3. `"%d-%b-%Y %H:%M:%S"` (NSE style)
  4. `datetime.fromisoformat(v.replace("Z", "+00:00"))`

  A naive result gets `naive_tz`. Return UTC.
- `canonical_url(url)`: keep only http(s) URLs with a host. Drop the fragment and the `utm_*`, `fbclid`, `gclid` and `ocid` parameters.
- `clean_text(html_or_text, limit)`: `html.unescape`, strip tags with `re.sub(r"<[^>]+>", " ", …)`, collapse whitespace, then cut at a word boundary within the limit.
- `collect_news(feeds, *, now, since, client=None, timeout=6.0, extra=()) -> tuple[list[NewsItem], dict[str, str]]`:
  1. Fetch the feeds in parallel with `ThreadPoolExecutor(max_workers=6)`. The function is pure network code with no Flask context.
  2. Keep items with `since <= published <= now + 5 min`.
  3. Dedupe by canonical URL, then by a normalised title (case-folded alphanumerics). When duplicates remain, keep an `official` item first, otherwise the earliest.
  4. Sort newest first and assign `N1…Nn`.
  5. Return `source_status`, for example `{"rbi": "ok:10", "et_markets": "ok:50", "gdelt": "http_429"}`. Values are an `ok:<count>` or an error code. Never include exception text that might contain headers.
- `discover_gdelt(keywords, *, now, timeout=8) -> list[dict]` (optional): one combined query `("BLS Polymers" OR "Technocraft Ventures" OR "MCX silver")` with `mode=artlist`, `format=json`, `timespan=1d` and `maxrecords=75`. The adapter passes the results as `extra` with `kind="discovery"`. If it fails, record the status and continue.

## `matching.py`

```python
MARKET_TERMS = ("nifty", "sensex", "bank nifty", "nifty bank", "rbi", "repo rate", "monetary policy",
                "inflation", "cpi", "gdp", "fii", "fpi", "rupee", "bond yield", "crude", "federal reserve",
                "us fed", "fomc", "sebi", "budget", "gst")

def keyword_pattern(keywords) -> re.Pattern | None:
    parts = [re.escape(k.strip()) for k in keywords if k and k.strip()]
    return re.compile(r"(?<!\w)(?:" + "|".join(parts) + r")(?!\w)", re.IGNORECASE) if parts else None

def match_assets(items, assets, *, per_asset) -> dict[str, list[str]]:
    # title + summary search; newest first; at most `per_asset` IDs per asset

def market_items(items, *, limit) -> list[NewsItem]:
    # all official items first, then publisher/discovery items whose title matches MARKET_TERMS; newest first; cap
```

## `gemini_client.py`

Verified against the Gemini API docs on 10 Dec 2026: the Interactions API is generally available and recommended, and `generateContent` is still supported as legacy. Keep these constants together, because they are the only transport-specific details.

```python
INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
API_REVISION = "2026-05-20"

class GeminiError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(f"{code}: {message[:200]}")
        self.code = code   # not_configured | timeout | auth | rate_limited | bad_request | server | incomplete | bad_json

def generate_json(*, api_key, model, system_instruction, prompt, schema, timeout,
                  max_output_tokens=4096, thinking_level="low", client: httpx.Client | None = None) -> dict:
    if not api_key:
        raise GeminiError("not_configured")
    body = {
        "model": model,
        "store": False,
        "system_instruction": system_instruction,
        "input": prompt,
        "generation_config": {"thinking_level": thinking_level, "max_output_tokens": max_output_tokens},
        "response_format": {"type": "text", "mime_type": "application/json", "schema": schema},
    }
    headers = {"x-goog-api-key": api_key, "Content-Type": "application/json", "Api-Revision": API_REVISION}
    # POST with follow_redirects=False. Map httpx.TimeoutException -> timeout; 401/403 -> auth; 429 -> rate_limited;
    # other 4xx -> bad_request (include error.message from the JSON body, truncated); 5xx -> server.
    data = response.json()
    if data.get("status") != "completed":
        raise GeminiError("incomplete", str(data.get("status")))
    text = "".join(part.get("text", "")
                   for step in data.get("steps", []) if step.get("type") == "model_output"
                   for part in step.get("content", []) if part.get("type") == "text")
    try:
        return json.loads(text)
    except ValueError as exc:
        raise GeminiError("bad_json") from exc
```

- Do not send `temperature`. Gemini 3.6+ and 4 ignore it and return deprecation warning headers.
- Retry once after 2 s on `rate_limited` or `server`, but only if the caller's deadline allows.
- Gemini enforces `minItems` and `maxItems` but strips `minLength`, `maxLength` and `uniqueItems`, so the code must enforce lengths itself. Keep the schemas flat; very large or deeply nested schemas are rejected with 400.

## `prompts.py`

```python
SYSTEM_INSTRUCTION = """You write the daily news-impact briefing for an Indian investor-education portal.
You receive news items collected by the portal for a stated time window. Each has an ID such as N12, a source,
an IST publish time, a headline and a short summary. You also receive the covered assets: their ID, name, type,
research thesis, main drivers, what to watch and a dated price note. You may also receive the Nifty 50 and
Bank Nifty indices.

Rules
1. Use only the supplied items for facts, events, numbers and dates. Do not add facts from memory. You may use
   general economic reasoning to explain a mechanism, for example that higher US real yields often weigh on
   gold and silver, which pay no interest.
2. Cite the IDs of the items you rely on in item_ids. Never write URLs, source names you were not given, or
   item IDs that were not supplied.
3. impact describes the likely effect on the asset's story drivers, not a price call: positive, negative,
   mixed, neutral or unclear. Use none when no supplied item is relevant. Do not stretch weak links.
4. Never give buy, sell or hold advice, price targets, stop-losses, probabilities or predicted price levels.
   Do not state any number that is not in the items.
5. summary says what happened, in at most 45 words. why explains the link to this asset's drivers, in at most
   45 words. Write plain English for a non-specialist. Name the source and timing when they matter (for
   example "RBI said on 9 Dec ..."). Keep facts separate from interpretation.
6. If items conflict, or a single headline gives little detail, say so and use mixed or unclear with low
   confidence. Headlines can be wrong or incomplete.
7. watch_next names one dated event or observable threshold from the items or the asset's watch list, in at
   most 20 words, or is null.
8. Return one assessment for every ID you are given, using exactly that ID."""
```

The assessment schema is shared. Keep it flat, with no `$ref`:

```python
_ASSESSMENT = {
    "type": "object",
    "properties": {
        "id": {"type": "string", "description": "The asset or index ID exactly as given."},
        "impact": {"type": "string", "enum": ["positive", "negative", "mixed", "neutral", "unclear", "none"]},
        "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
        "horizon": {"type": "string", "enum": ["days", "weeks", "months"]},
        "summary": {"type": "string", "description": "What happened, at most 45 words."},
        "why": {"type": "string", "description": "Why it matters for this asset's drivers, at most 45 words."},
        "item_ids": {"type": "array", "items": {"type": "string"}, "description": "Supplied IDs such as N3."},
        "watch_next": {"type": ["string", "null"], "description": "One dated or observable follow-up, or null."},
    },
    "required": ["id", "impact", "confidence", "horizon", "summary", "why", "item_ids", "watch_next"],
}
MARKET_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string", "description": "Market overview for Indian investors, at most 80 words."},
        "key_items": {"type": "array", "maxItems": 5, "items": {
            "type": "object",
            "properties": {"item_id": {"type": "string"}, "why": {"type": "string", "description": "At most 25 words."}},
            "required": ["item_id", "why"]}},
        "indices": {"type": "array", "maxItems": 2, "items": _ASSESSMENT},
    },
    "required": ["summary", "key_items", "indices"],
}
ASSETS_SCHEMA = {"type": "object", "properties": {"assets": {"type": "array", "items": _ASSESSMENT}}, "required": ["assets"]}
```

The input renderers produce compact JSON inside plain text:

```python
def render_market_input(*, slot_label, now, since, items, indices) -> str:
    # "Briefing: Pre-open, 10 Dec 2026 07:30 IST. Window: 8 Dec 2026 19:30 IST to 10 Dec 2026 07:30 IST.
    #  Task: write the market overview, choose up to 5 key items, and assess each index.
    #  INDICES\n[{"id":"idx_nifty50","name":"Nifty 50","price":"…","recent_move":"…"}, …]
    #  NEWS ITEMS\n[{"id":"N1","source":"Reserve Bank of India","type":"official","published":"2026-12-09 18:30 IST",
    #               "title":"…","summary":"…"}, …]"

def render_assets_input(*, slot_label, now, since, assets, items_by_id, matches, macro_ids) -> str:
    # ASSETS: [{"id","name","type","category","thesis","drivers","watch","price","recent_move",
    #           "matched_items":[...]}], plus "MACRO ITEMS (may affect any asset)": [...] and the item
    #           details for every referenced ID only.
```

## `briefing.py`

```python
DISCLAIMER = ("Generated automatically by Google Gemini from the linked headlines. It can be wrong or incomplete "
              "and is not investment advice. Read the original sources before acting.")
IMPACT_LABELS = {"positive": "Supportive", "negative": "Headwind", "mixed": "Mixed", "neutral": "Neutral",
                 "unclear": "Unclear", "none": "No material news"}

def build_daily_briefing(*, slot: str, now: datetime, since: datetime, items: list[NewsItem],
                         source_status: dict, assets: list[AssetContext], indices: list[IndexContext],
                         config: BriefingConfig, deadline: float, existing: dict | None = None,
                         generate=generate_json) -> dict:
```

The function runs in these steps:

1. Raise `GeminiError("not_configured")` if `not config.enabled`.
2. Compute `market = market_items(items, limit=config.max_market_items)` and `matches = match_assets(...)`.
3. Run the market call unless `existing` already has a market section. Use `MARKET_SCHEMA` with `max_output_tokens=2048`.
4. Split the assets not yet present in `existing["assets"]` into chunks of `config.max_assets_per_call`. Run them through `ThreadPoolExecutor(max_workers=config.max_parallel_calls)`. Each call receives its chunk, the matched items and the first `max_macro_items_per_call` market items. Per-call timeout = `min(config.timeout_seconds, deadline - time.monotonic() - 2)`. Do not start a call when less than 6 s remain; put that chunk's assets in `remaining`.
5. Validate every assessment (next section). An asset with no valid assessment and no error gets `impact "none"` and the summary "No material news in the monitored sources."
6. Assemble the result:

```python
{
  "slot": slot, "generated_at": now.isoformat(), "window": {"from": since.isoformat(), "to": now.isoformat()},
  "model": config.model,
  "status": "complete" | "partial" | "failed",      # partial: some calls failed or remaining is not empty
  "market": {"summary": str, "key_items": [{"item_id", "why"}], "indices": {index_id: assessment}},
  "assets": {asset_id: assessment},                 # assessment adds "label": IMPACT_LABELS[impact]
  "items": {item_id: {"title", "url", "source", "kind", "published_at"}},   # only IDs cited anywhere
  "remaining": [asset_id, ...],
  "failed": [{"scope": "market" | "chunk-2", "code": "timeout"}],
  "sources_status": source_status,
  "disclaimer": DISCLAIMER,
}
```

When `existing` is passed (a resume run), merge into it. Keep its market section and its assets, add the new assets, and recompute `items`, `status` and `remaining`.

## Validation (`_clean_assessment`)

- `id` must be one of the IDs sent in that call. Drop anything else.
- `impact`, `confidence` and `horizon` must be valid enum values. If not, set `impact` to `"unclear"`, `confidence` to `"low"` and `horizon` to `"days"`.
- `item_ids` keeps only IDs that were supplied to that call, without duplicates. If `impact != "none"` and none survive, set `impact` to `"unclear"`, set `confidence` to `"low"` and add `{"code": "uncited"}` to `failed`.
- If `impact == "none"`, set `item_ids` to `[]` and use the standard summary.
- Remove URLs from text with `re.sub(r"https?://\S+|www\.\S+", "", text)`.
- Enforce lengths: at most 60 words for `summary` and `why`, 25 for `watch_next`, 100 for the market `summary` and 30 for each key item's `why`. Cut at a sentence end when possible, otherwise at a word boundary with "…".
- Advice filter (case-insensitive). Drop any sentence that matches. If nothing is left, use the summary "Automatic summary withheld; see the linked headlines." and set `impact` to `"unclear"`.

  ```python
  _ADVICE = [r"\b(?:strong\s+)?(?:buy|sell|hold|accumulate|reduce|exit)\s+(?:rating|call|signal|recommendation)\b",
             r"\b(?:we|you|investors?)\s+(?:should|must)\s+(?:buy|sell|hold|accumulate|exit|book)\b",
             r"\b(?:target|stop[- ]?loss|price objective)\b[^.]{0,24}\d",
             r"\b(?:will|could|may|likely to|set to)\s+(?:rise|fall|rally|drop|climb|slide|reach|hit|touch|test)\s+"
             r"(?:to|towards?|near|above|below)\s+[₹$]?\s?\d",
             r"\b\d{1,3}\s?%\s+(?:probability|chance|odds)\b"]
  ```

## Tests (all offline)

`stock_analysis/tests/test_news_feeds.py`

- Parse an inline RSS 2.0 sample and an inline Atom sample. Read titles, links and dates.
- Parse each date format: RFC 822 with a zone, RBI with no zone (expect `2026-12-09T18:30:00+00:00`), SEBI (`09 Dec, 2026 +0530` → `2026-12-08T18:30:00+00:00`), NSE style, and ISO with `Z`.
- Window filtering, dedupe by URL and by title (the official item wins), and N-ID order (newest is `N1`).
- An XML document with a DOCTYPE entity is rejected (defusedxml raises; the feed's status becomes `parse_error`).
- A response over the size cap is rejected. One feed timing out still returns the others. Use `httpx.MockTransport` to inject the client.

`stock_analysis/tests/test_gemini_client.py`, with `httpx.MockTransport`:

- The request goes to `INTERACTIONS_URL`. Headers include `x-goog-api-key` and `Api-Revision`. The body has `store` false, `response_format.mime_type == "application/json"`, a schema, and no `temperature`.
- The documented response shape (`status completed`, `steps` with a `model_output` step) parses to a dict.
- Error mapping: 401 → `auth`, 429 → `rate_limited`, 500 → `server`, non-JSON text → `bad_json`, `status: "incomplete"` → `incomplete`.
- The API key never appears in `str(error)`.

`stock_analysis/tests/test_news_briefing.py`, with a fake `generate` returning canned dicts:

- The happy path builds the market section, index assessments and per-asset assessments. Each label maps from `IMPACT_LABELS`.
- Unknown item IDs are dropped, and an uncited claim is downgraded to `unclear`. A URL inside `summary` is removed.
- "Investors should buy" and "could rise to ₹95,000" are removed by the advice filter.
- An asset missing from the model output gets `none`.
- One chunk raising `GeminiError("timeout")` gives `status "partial"`, with that chunk's assets in `failed` scope.
- With a deadline already close, no calls start and every asset is in `remaining`. A resume with `existing` fills them in and keeps the market section.
- `config.enabled` False raises `not_configured` before any network call.

## Acceptance

- `.venv/bin/python -m unittest discover -s stock_analysis/tests -p "test_*.py"` passes, and no test touches the network.
- The engine never imports `flask` or `portal`. Check with `grep -rn "flask\|portal" stock_analysis/news` returning nothing.
- Optional live smoke test, local only, with a key in `.env`: run `.venv/bin/python -c "from stock_analysis.news import ...; ..."` against two sample assets and read the output by hand.
- Run `graphify update stock_analysis`.
