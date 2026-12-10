# Phase 01 · Schema v2.1 (validator and normaliser)

## Goal

Accept three additive, optional features while keeping `schema_version` at 2. Every v2 document that validates today must still validate.

1. Root `tracking` = `{price_feed, news_keywords}`.
2. Timeline event `label` and `affects`.
3. Verdict scenario `name`.

## Files

- `portal/backend/story_v2.py`: validator and normaliser
- `portal/backend/story-v2.1.schema.json`: new. Copy `portal/plans/stock-story-import/story-v2.1.schema.json` byte for byte. Keep `story-v2.schema.json` for history.
- `portal/tests/test_story_v21.py`: new

## Contract

```json
"tracking": {
  "price_feed": {
    "symbol": "SILVERBEES.NS",
    "label": "NSE: SILVERBEES (proxy)",
    "unit": "₹ / ETF unit",
    "is_proxy": true,
    "proxy_note": "Nippon India Silver ETF (SILVERBEES) stands in for the Indian silver price. Its units, costs and trading hours differ from MCX SILVER futures, which are quoted per kg."
  },
  "news_keywords": ["silver price", "MCX silver", "COMEX silver"]
}
```

| Field | Rule |
| --- | --- |
| `tracking` | Optional. If present, the object has exactly the keys `price_feed` and `news_keywords`. |
| `price_feed` | `null` (no daily chart) or an object with exactly the keys `symbol`, `label`, `unit`, `is_proxy`, `proxy_note` |
| `symbol` | Matches `^[A-Z0-9][A-Z0-9&-]{0,31}\.(NS|BO)$`, the same character set as `prices.TICKER` but with a required suffix |
| `label` | Non-empty, up to 60 characters |
| `unit` | Non-empty, up to 40 characters |
| `is_proxy` / `proxy_note` | `proxy_note` must be a non-empty string of up to 400 characters when `is_proxy` is true, and `null` otherwise |
| Equity feed | `is_proxy` is false. `asset.currency` is `INR`. `asset.symbol` is required, and the symbol before the suffix equals `asset.symbol` (upper-cased and stripped). The suffix matches the venue: NSE → `.NS`, BSE → `.BO`. If the venue is something else, either suffix is accepted. |
| Commodity feed | `is_proxy` must be true unless `asset.instrument == "etf"` and the symbol before the suffix equals `asset.symbol`, in which case it must be false |
| `news_keywords` | 1–6 strings, each 2–60 characters after stripping, unique without regard to case |
| Event `label` | Optional, non-empty, up to 12 characters |
| Event `affects` | Optional array of unique chapter IDs that are valid for the asset type |
| Scenario `name` | Optional, non-empty, up to 40 characters. The keys are `case`, `text` and optionally `name`. |

Keep the current lenient behaviour for any other event keys: they are accepted and ignored. Some existing published JSON may contain extra keys, and **Edit story** must not start rejecting those documents.

## Steps

### 1. Constants and root keys (`story_v2.py`)

```python
_ROOT_OPTIONAL = {"tracking"}
FEED_SYMBOL_RE = re.compile(r"^[A-Z0-9][A-Z0-9&-]{0,31}\.(NS|BO)$")
_VENUE_SUFFIX = {"NSE": "NS", "BSE": "BO"}
_EVENT_LABEL_MAX = 12
_SCENARIO_NAME_MAX = 40
_KEYWORD_MAX = 60
_FEED_LABEL_MAX, _FEED_UNIT_MAX, _PROXY_NOTE_MAX = 60, 40, 400
```

In `parse_and_validate_v2`:

```python
extra_root = set(doc.keys()) - (_ROOT_REQUIRED | _ROOT_OPTIONAL)
...
chapter_ids = frozenset(expected_ids)
for b_idx, blk in enumerate(blocks):
    _validate_block(blk, valid_source_ids, f"{p}.blocks[{b_idx}]", chapter_ids=chapter_ids)
...
if "tracking" in doc:
    _validate_tracking(doc["tracking"], asset)
```

Call `_validate_tracking` after the asset checks, because it reads `asset["type"]`, `instrument`, `venue`, `symbol` and `currency`.

### 2. `_validate_block` gains a keyword-only `chapter_ids`

Change the signature to `def _validate_block(blk, valid_source_ids, path, *, chapter_ids=frozenset())`, which keeps existing callers working.

Timeline events, inside the existing loop after the current checks:

```python
if ev.get("label") is not None:
    label = _require_nonempty_str(ev["label"], f"{ep}.label")
    if len(label) > _EVENT_LABEL_MAX:
        raise StoryImportError(f"{ep}.label: use at most {_EVENT_LABEL_MAX} characters (got {len(label)}).")
if ev.get("affects") is not None:
    aff = ev["affects"]
    if not isinstance(aff, list) or not all(isinstance(a, str) for a in aff) or len(set(aff)) != len(aff):
        raise StoryImportError(f"{ep}.affects: must be an array of unique chapter IDs.")
    unknown = [a for a in aff if chapter_ids and a not in chapter_ids]
    if unknown:
        raise StoryImportError(f"{ep}.affects: unknown chapter ID(s) {unknown}. Use IDs from {sorted(chapter_ids)}.")
```

Scenarios: replace the exact-key check.

```python
if not isinstance(sc, dict) or not {"case", "text"} <= sc.keys() or set(sc) - {"case", "text", "name"}:
    raise StoryImportError(f"{sp}: must have keys case and text, and may have name.")
...
if "name" in sc:
    name = _require_nonempty_str(sc["name"], f"{sp}.name")
    if len(name) > _SCENARIO_NAME_MAX:
        raise StoryImportError(f"{sp}.name: use at most {_SCENARIO_NAME_MAX} characters.")
```

### 3. `_validate_tracking(tracking, asset)`

Write it so that each error names the JSON path and says how to fix it. Outline:

```python
def _validate_tracking(tracking: Any, asset: dict[str, Any]) -> None:
    if not isinstance(tracking, dict) or set(tracking) != {"price_feed", "news_keywords"}:
        raise StoryImportError("tracking: must have exact keys price_feed, news_keywords.")
    _validate_news_keywords(tracking["news_keywords"])
    feed = tracking["price_feed"]
    if feed is None:
        return
    keys = {"symbol", "label", "unit", "is_proxy", "proxy_note"}
    if not isinstance(feed, dict) or set(feed) != keys:
        raise StoryImportError("tracking.price_feed: must be null or have exact keys " + ", ".join(sorted(keys)) + ".")
    symbol = _require_nonempty_str(feed["symbol"], "tracking.price_feed.symbol")
    if not FEED_SYMBOL_RE.match(symbol):
        raise StoryImportError("tracking.price_feed.symbol: use an upper-case NSE (.NS) or BSE (.BO) Yahoo symbol, e.g. BLSPOLY.NS or SILVERBEES.NS.")
    # label <= 60, unit <= 40 (non-empty), is_proxy bool, proxy_note rule
    base, suffix = symbol.rsplit(".", 1)
    own = (asset.get("symbol") or "").strip().upper()
    if asset["type"] == "equity":
        # is_proxy must be False; currency INR; own symbol required and equal to base; venue suffix check
        ...
    else:
        is_self_etf = asset["instrument"] == "etf" and base == own
        if feed["is_proxy"] == is_self_etf:
            raise StoryImportError(
                "tracking.price_feed.is_proxy: must be false only when the feed is the ETF itself; "
                "set true with a proxy_note for any other listed stand-in.")
```

### 4. Normaliser

In `normalize_v2_story`, add `"tracking": copy.deepcopy(doc.get("tracking"))` to the returned dict. Import `copy`. Blocks are already copied as-is, so event `label`/`affects` and scenario `name` survive normalisation.

### 5. Reference schema copy

```sh
cp portal/plans/stock-story-import/story-v2.1.schema.json portal/backend/story-v2.1.schema.json
```

Nothing loads the schema files at runtime. The test only checks that the two copies match.

## Tests (`portal/tests/test_story_v21.py`)

Import `_make_commodity_v2` and `_make_equity_v2` from `test_story_v2_import`. The tests directory has no `__init__.py`, and `discover -s portal/tests` puts that directory on `sys.path`, so a plain `from test_story_v2_import import ...` works.

Helper `silver_v21()`: the commodity fixture plus the `tracking` block above. Give event 0 `label="Solar"` and `affects=["demand","drivers"]`, and give each of the three scenarios a name (`Solar boom`, `Range`, `Strong dollar`). For the equity, give `_make_equity_v2()` a `tracking` whose feed is `asset.symbol + ".NS"`, with `is_proxy` false and `proxy_note` null. Read the fixture's venue and symbol first.

| Test | Expectation |
| --- | --- |
| v2 fixtures without tracking | Still validate. The normalised `tracking` is `None`. |
| `silver_v21()` | Validates. The normalised payload keeps tracking, event label/affects and scenario names. |
| Equity with a matching feed | Validates |
| Symbol `SILVER` (no suffix), lower-case `silverbees.ns`, or `^NSEI` | Rejected with a message containing `tracking.price_feed.symbol` |
| Proxy with `proxy_note: null`; non-proxy with a note | Rejected |
| Equity with `is_proxy: true`; equity feed `OTHER.NS`; NSE venue with a `.BO` feed | Rejected |
| Futures commodity with `is_proxy: false` | Rejected |
| Unknown tracking key, 0 keywords, 7 keywords, duplicate keywords (`"Silver"`, `"silver"`), a 61-character keyword | Rejected |
| `affects: ["nope"]`, a 13-character label, an empty scenario name, scenario key `odds` | Rejected |
| A timeline event with an unrelated extra key (`"impact": "x"`) | Still accepted (backward compatibility) |
| Schema copies | `portal/backend/story-v2.1.schema.json` equals the plans copy |
| Optional | If `jsonschema` is installed, Draft 7 validates `silver_v21()` against the v2.1 schema. Skip with `unittest.skipUnless(importlib.util.find_spec("jsonschema"), ...)` and do not add a dependency. |

## Acceptance

- All existing portal tests still pass, including `test_story_v2_import.py` and `test_story_import.py`.
- A pasted Silver v2.1 JSON can be previewed and published. Bad `tracking` values give one clear, path-specific error.
- No rendering changes yet.
- Run `.venv/bin/python -m unittest discover -s portal/tests`, then `graphify update .`.
