# Phase 04 · Nifty 50 and Bank Nifty cards

## Goal

The two cards on the library page show the last complete daily close, the day's change, a sparkline and the close date. During market hours they can also show an intraday level labelled "may be delayed". The cards never mix the intraday quote with the close. Phase 06 adds the news impact line to each card.

## Why the cards are empty today

- `index.html` looks up `snapshots['^NSEI']` and `snapshots['^NSEBANK']`. The route keys snapshots by story asset ID, so the lookup always falls back to "Awaiting update".
- `fetch_stock_candles('^NSEI')` returns "unavailable" because `prices.TICKER` does not allow `^`. Yahoo itself works: `_chart_result('^NSEI', '1y', '1d')` returned 245 daily candles on 10 Dec 2026, and `^NSEBANK` did too.

## Files

- `portal/backend/prices.py`
- `portal/backend/analysis_market.py`
- `portal/backend/analysis_routes.py`: `analysis_index`, `api_daily_update` (`part=indices`)
- `portal/templates/analysis/index.html`: the market pulse strip (lines 24–39)
- `portal/static/analysis-story.css`: small additions to `.pulse-card`
- `portal/tests/test_index_pulse.py`: new

## `prices.py`

1. Move the body of `_provider_candles` into `_candles_from_result(result) -> list[dict]`. `_provider_candles` keeps its `lru_cache` and becomes:

   ```python
   @lru_cache(maxsize=64)
   def _provider_candles(ticker, range_str, interval, minute):
       result = _chart_result(ticker, range_str, interval)
       return _candles_from_result(result) if result else []
   ```

2. Add an index fetcher restricted to a fixed allow-list. It must never accept a user-supplied symbol.

   ```python
   INDEX_SYMBOLS = {"^NSEI": "Nifty 50", "^NSEBANK": "Bank Nifty"}

   def fetch_index_chart(symbol: str, range_str: str = "1y", interval: str = "1d") -> dict:
       if symbol not in INDEX_SYMBOLS or range_str not in RANGES or interval not in INTERVALS:
           return {"status": "unavailable", "symbol": symbol, "candles": [], "quote": None}
       result = _chart_result(symbol, range_str, interval)
       candles = _candles_from_result(result) if result else []
       meta = (result or {}).get("meta") or {}
       price, ts = meta.get("regularMarketPrice"), meta.get("regularMarketTime")
       quote = ({"price": float(price), "time": int(ts)}
                if type(price) in (int, float) and 0 < price < 1e7 and type(ts) is int and ts > 0 else None)
       return {"status": "ok" if candles else "unavailable", "symbol": symbol, "candles": candles,
               "quote": quote, "source": "Yahoo Finance chart data"}
   ```

   `_chart_result` already checks that `meta.symbol` equals the requested ticker, and `^NSEI` passes that check.

## `analysis_market.py`

```python
INDEX_FEEDS = {
    "idx_nifty50":   {"symbol": "^NSEI",    "label": "Nifty 50",   "subject": "Nifty 50 index",   "unit": "index points"},
    "idx_banknifty": {"symbol": "^NSEBANK", "label": "Bank Nifty", "subject": "Nifty Bank index", "unit": "index points"},
}
MARKET_OPEN, MARKET_CLOSE = time(9, 15), time(15, 30)
```

`build_index_snapshot(index_id, data, *, now=None) -> dict` builds a compact payload, which keeps the library page light:

```python
candles = _complete_sessions(data["candles"], now)          # today's bar is dropped until 15:45 IST
if len(candles) < 2: raise ValueError(...)
closes = [c["close"] for c in candles]
last, prev = candles[-1], candles[-2]
snapshot = {
    "kind": "index", "index_id": index_id, **INDEX_FEEDS[index_id],
    "last": {"date": _ist_date(last["time"]), "close": last["close"]},
    "previous": {"date": _ist_date(prev["time"]), "close": prev["close"]},
    "change": round(last["close"] - prev["close"], 2),
    "change_pct": round((last["close"] / prev["close"] - 1) * 100, 2),
    "returns": {"1m": _pct(closes, 21), "1y": _pct(closes, 240), "since_start": round((closes[-1] / closes[0] - 1) * 100, 2)},
    "high_52w": max(closes), "low_52w": min(closes), "sessions": len(candles),
    "series": {"close": closes[-60:]},        # existing sparkline_points() reads series.close
    "quote": _intraday_quote(data.get("quote"), last, now),
    "source": data.get("source", "Yahoo Finance chart data"),
    "retrieved_at": datetime.now(timezone.utc).isoformat(),
}
```

`_intraday_quote(quote, last_complete, now)` returns `{"price", "time_ist": "HH:MM", "date", "change_pct_vs_close"}` only if all of these hold:

- the quote time in IST is today (IST)
- the quote time falls between 09:15 and 15:30 IST
- the quote is not in the future
- today is later than the last complete candle's date

Otherwise it returns `None`. Measure `change_pct_vs_close` against the last complete close.

`refresh_index_snapshots(*, now=None) -> {"refreshed": [...], "failed": [...]}` calls `fetch_index_chart` for each entry in `INDEX_FEEDS` and saves through `repo.save_market_snapshot(index_id, snapshot)`. This reuses table 017, so no migration is needed. The `idx_` IDs cannot collide with story asset IDs.

`load_index_pulse(*, now=None) -> list[dict]`. Build one card per index, in `INDEX_FEEDS` order:

| Key | Value |
| --- | --- |
| `status` | `"missing"` (no snapshot), `"stale"` (last close older than the previous weekday), or `"ok"` |
| `close`, `close_date`, `change`, `change_pct` | From the snapshot |
| `quote` | Only when the snapshot `retrieved_at` is under 30 minutes old and `quote` is set |
| `spark` | Points string from `sparkline_points` (the route passes it in, or move the helper into `analysis_market` and import it in the routes) |
| `updated_at` | From the snapshot |

## Route changes

- `analysis_index`: add `index_pulse=load_index_pulse()` to the template context. Keep the existing `snapshots` dictionary as it is.
- `api_daily_update`: phase 06 formalises `part`. In this phase, add `part=indices`, which runs only `refresh_index_snapshots()` and returns:

  ```json
  {"part": "indices", "indices_refreshed": [...], "indices_failed": [...], "failed": [...]}
  ```

  `failed` lists the failed indices, so the workflow's `jq -e '.failed | length == 0'` check works. A request without `part` keeps today's response, which has no index keys and makes no index network calls.

## Template (`index.html`)

Replace the two static cards and leave the news card for phase 06:

```jinja
{% for card in index_pulse %}
<div class="pulse-card" data-index="{{ card.index_id }}">
  <span class="pulse-label">{{ card.label }}</span>
  {% if card.status == 'missing' %}
    <strong class="pulse-val">Awaiting update</strong>
    <span class="muted">Index levels appear after the next market refresh.</span>
  {% else %}
    <strong class="pulse-val tabular">{{ '{:,.2f}'.format(card.close) }}</strong>
    <span class="tabular {{ 'pos' if card.change_pct > 0 else 'neg' if card.change_pct < 0 }}">{{ '%+.2f'|format(card.change_pct) }}% on the day</span>
    <span class="muted">Close · {{ card.close_date_human }}{% if card.status == 'stale' %} · not updated recently{% endif %}</span>
    {% if card.quote %}<span class="muted">Intraday {{ '{:,.2f}'.format(card.quote.price) }} at {{ card.quote.time_ist }} IST · may be delayed</span>{% endif %}
    {% if card.spark %}<svg class="story-spark" viewBox="0 0 120 36" preserveAspectRatio="none" aria-hidden="true"><polyline points="{{ card.spark }}"/></svg>{% endif %}
  {% endif %}
</div>
{% endfor %}
```

`load_index_pulse` also sets `close_date_human` (for example `9 Dec 2026`), using the same day-month-year style as the `human()` macro in `story.html`. Format it in Python rather than adding a new Jinja filter.

## Tests (`portal/tests/test_index_pulse.py`)

Patch `portal.backend.analysis_market.fetch_index_chart` with synthetic data: 30 daily candles ending yesterday (IST), plus a quote. Inject `now` through the functions' `now` parameter. Do not patch `datetime`.

| Test | Expectation |
| --- | --- |
| `fetch_index_chart("RELIANCE.NS")` and `fetch_index_chart("^GSPC")` | `"unavailable"` with no network call (patch `_chart_result` and assert it was not called) |
| `fetch_index_chart("^NSEI")` with `_chart_result` patched to a Yahoo-shaped dict | Returns candles plus a quote |
| Before 15:45 IST on a session day | Today's partial bar is not used as the close |
| `_intraday_quote` | `None` before 09:15, after 15:30, on a quote from yesterday, or with a future timestamp. Set at 11:42 IST. |
| POST `daily-update?part=indices` with bearer | 200 with both IDs in `indices_refreshed`. 401 without credentials. A request without `part` returns no index keys. |
| Library page as admin after a refresh | Shows `Nifty 50` and `Bank Nifty` with formatted values, has no `Awaiting update`, and shows `may be delayed` only when the quote is fresh |
| Library page with no snapshots | Shows `Awaiting update` for both cards |

## Acceptance

- Portal tests pass. A local run that POSTs `part=indices` with the cron bearer fills both cards from live data.
- No index network calls occur on page views or in the existing tests.
- Run `graphify update .`.
