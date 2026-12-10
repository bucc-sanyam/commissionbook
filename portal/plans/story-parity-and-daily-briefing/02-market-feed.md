# Phase 02 · Daily price feed for imported stories

## Goal

Imported stories use the curated price pipeline: `fetch_stock_candles` → `_complete_sessions` → `build_technical_snapshot` → `analysis_market_snapshots`. The feed refreshes when a story is published or edited, when an admin clicks **Refresh market data**, and in the daily update. Feed prices and report-supplied `datasets.market` points are never plotted together.

## Files

- `portal/backend/analysis_market.py`
- `portal/backend/analysis_routes.py`: `analysis_detail`, `refresh_market`, `import_stock_analysis`, `edit_imported_story`, `delete_imported_story`, `api_daily_update`
- `portal/backend/analysis_repository.py`: add `delete_market_snapshot`
- `portal/backend/story_view_model.py`: accept a feed snapshot (phase 03 completes the rendering)
- `portal/templates/analysis/story.html`: admin refresh form and market captions
- `portal/tests/test_story_parity.py`: new; phase 03 adds more tests to it

## Feed resolution (`analysis_market.py`)

```python
FEED_SYMBOL_RE = re.compile(r"^[A-Z0-9][A-Z0-9&-]{0,31}\.(NS|BO)$")
_VENUE_SUFFIX = {"NSE": "NS", "BSE": "BO"}
YAHOO_EOD_SOURCE = "Yahoo Finance chart data (end of day)"


def derive_feed_symbol(listing: str | None) -> str | None:
    """'NSE: BLSPOLY' -> 'BLSPOLY.NS'; 'BSE: 543210' -> '543210.BO'; anything else -> None."""
    venue, sep, symbol = (listing or "").partition(":")
    suffix = _VENUE_SUFFIX.get(venue.strip().upper()) if sep else None
    candidate = f"{symbol.strip().upper()}.{suffix}" if suffix else ""
    return candidate if FEED_SYMBOL_RE.match(candidate) else None


def market_config_for(asset_id: str, story: dict | None = None) -> dict | None:
    """Return {symbol, label, unit, subject, is_proxy, proxy_note, origin} or None. `story` is a normalised payload."""
    curated = STORIES.get(asset_id)
    if curated and curated.get("market"):
        return {**curated["market"], "origin": "curated"}
    if story is None:
        imported = repo.get_imported_story(asset_id, include_drafts=True)
        story = (imported or {}).get("story")
    if not story or story.get("format") != "v2":
        return None
    tracking = story.get("tracking")
    if tracking is not None:                       # explicit choice, including price_feed: null
        feed = tracking.get("price_feed")
        if not feed:
            return None
        return {"symbol": feed["symbol"], "label": feed["label"], "unit": feed["unit"],
                "is_proxy": bool(feed["is_proxy"]), "proxy_note": feed.get("proxy_note"),
                "subject": feed["label"] if feed["is_proxy"] else story["stock_name"], "origin": "tracking"}
    if story.get("asset_type") == "equity" and story.get("currency") == "INR":
        symbol = derive_feed_symbol(story.get("listing"))
        if symbol:
            return {"symbol": symbol, "label": story["listing"], "unit": "₹ / share", "is_proxy": False,
                    "proxy_note": None, "subject": story["stock_name"], "origin": "derived"}
    return None                                    # commodities are never guessed
```

## Snapshot building

Extract `build_feed_snapshot` from the existing `refresh_market_snapshot` and generalise the refresh:

```python
def build_feed_snapshot(config: dict, *, now: datetime | None = None) -> dict:
    data = fetch_stock_candles(config["symbol"], range_str="1y", interval="1d")
    candles = _complete_sessions(data.get("candles") or [], now)
    if data.get("status") != "ok" or len(candles) < 2:
        raise ValueError(f"No usable price history for {config['symbol']}.")
    snapshot = build_technical_snapshot(candles, subject=config["subject"], unit=config["unit"])
    snapshot.update({
        "symbol": config["symbol"], "label": config["label"], "is_proxy": bool(config.get("is_proxy")),
        "proxy_note": config.get("proxy_note"), "origin": config["origin"],
        "source_kind": "feed", "frequency": "daily",
        "source": YAHOO_EOD_SOURCE, "retrieved_at": datetime.now(timezone.utc).isoformat(),
    })
    return snapshot


def refresh_market_snapshot(asset_id: str, *, now: datetime | None = None, story: dict | None = None) -> dict:
    config = market_config_for(asset_id, story)
    if not config:
        raise ValueError(f"No market symbol is configured for {asset_id}.")
    snapshot = build_feed_snapshot(config, now=now)
    repo.save_market_snapshot(asset_id, snapshot)
    return snapshot


def refresh_all_market_snapshots(asset_ids, *, deadline: float, now=None) -> dict:
    """Refresh one asset at a time and stop starting new work after `deadline` (a time.monotonic() value)."""
    out = {"refreshed": [], "failed": [], "skipped": [], "remaining": []}
    for asset_id in asset_ids:
        if time.monotonic() >= deadline:
            out["remaining"].append(asset_id)
            continue
        if not market_config_for(asset_id):
            out["skipped"].append(asset_id)
            continue
        try:
            refresh_market_snapshot(asset_id, now=now)
            out["refreshed"].append(asset_id)
        except (httpx.HTTPError, ValueError):
            out["failed"].append(asset_id)
    return out
```

- Keep the module-level name `fetch_stock_candles`, because the tests patch `portal.backend.analysis_market.fetch_stock_candles`.
- Do not add `observation` to feed snapshots. Templates use `source_kind` to tell a feed from a report (phase 03).
- `fetch_stock_candles("SILVERBEES.NS")` already resolves: `TICKER` allows the suffix and `_exchange_symbols` returns it unchanged. Live check on 10 Dec 2026: 246 daily candles. `BLSPOLY.NS` has only 24 because it listed recently, so phase 03 must handle a short history.
- Calls run one after another. Each provider call times out after 2.5 s, so 50 s covers about 20 slow assets. Use a small thread pool only if the asset count grows past about 30, and keep database writes on the request thread.

## Repository

```python
def delete_market_snapshot(asset_id: str) -> None:
    get_db().execute("DELETE FROM analysis_market_snapshots WHERE asset_id = ?", (asset_id,))
```

## Routes (`analysis_routes.py`)

1. **`analysis_detail` (imported branch)**

   ```python
   config = market_config_for(asset_id, imported["story"])
   feed = repo.get_market_snapshot(asset_id) if config else None
   if feed and feed.get("symbol") != config["symbol"]:
       feed = None                      # stale snapshot from an earlier tracking symbol
   vm = build_imported_story_view_model(imported["story"], imported["asset_id"],
                                        feed_snapshot=feed, market_config=config)
   ```

   Pass `can_refresh_market=bool(config)` and `market_updated_at=(feed or {}).get("updated_at")` to the template.

2. **`refresh_market`**

   ```python
   story = (imported or {}).get("story")
   if not market_config_for(asset_id, story):
       flash("This story has no price feed. Edit it and add tracking.price_feed to show daily charts.", "info")
   else:
       refresh_market_snapshot(asset_id, story=story)
       flash("Market data refreshed.", "success")
   ```

   Keep the existing `except (httpx.HTTPError, ValueError)` handling.

3. **Publish (import) and publish (edit).** After `repo.save_imported_story(...)` succeeds, call a helper. A failed refresh must never block publishing.

   ```python
   def _refresh_feed_quietly(asset_id: str, story: dict) -> None:
       if not market_config_for(asset_id, story):
           return
       try:
           refresh_market_snapshot(asset_id, story=story)
       except (httpx.HTTPError, ValueError):
           flash("Story saved. Its price chart will appear after the next market refresh.", "info")
   ```

4. **Preview.** Build the snapshot in memory and do not save it.

   ```python
   config = market_config_for(asset_id, parsed)
   try:
       feed = build_feed_snapshot(config) if config else None
   except (httpx.HTTPError, ValueError):
       feed = None   # phase 03 diagnostics report "price feed unavailable right now"
   ```

5. **Delete.** `delete_imported_story` also calls `repo.delete_market_snapshot(asset_id)`.

6. **`api_daily_update`.** Phase 06 adds the `part` parameter. In this phase, replace the curated-only market loop with:

   ```python
   ids = [item["asset"]["asset_id"] for item in repo.list_assets()]
   market = refresh_all_market_snapshots(ids, deadline=time.monotonic() + 45)
   ```

   Return `market_refreshed=market["refreshed"]`, `market_failed=market["failed"]`, `market_skipped=market["skipped"]` and `market_remaining=market["remaining"]`. `market_skipped` holds pilot assets and imported stories with no feed. Keep `completed` and `failed` (news) exactly as they are. `test_daily_update_refreshes_market_snapshots` expects `market_refreshed` to equal the three curated IDs when there are no imported stories.

## Template (`story.html`, minimal changes in this phase)

- Show the admin refresh form when `can_refresh_market or not asset.is_imported`. It is currently `not asset.is_imported`.
- Market captions should depend on where the data came from, not on `is_imported`. Replace the three `asset.is_imported` tests at lines 66, 67 and 93 with `market.source_kind == 'report'`. Curated snapshots have no `source_kind`, so they keep today's text.

## View model (bridge for phase 03)

```python
def build_imported_story_view_model(imp_story, asset_id, *, feed_snapshot=None, market_config=None):
    report_market = _build_market_from_v2(datasets.get("market")) if is_v2 else None
    if report_market:
        report_market["source_kind"] = "report"
    market = feed_snapshot or report_market            # never both
    if feed_snapshot:
        outlook = build_illustrative_outlook(feed_snapshot)
    else:
        ...existing report-based outlook logic unchanged...
```

When `market_config` is present, fill `story_ctx["market"]` from it: `symbol`, `label`, `unit`, `subject`, `is_proxy` and `proxy_note`. Otherwise keep today's fallbacks. The existing VM tests call the function positionally without a feed and must keep passing unchanged.

## Tests (`portal/tests/test_story_parity.py`, part 1)

Copy `synthetic_candles(count)` from `test_research_stories.py`, or import it as phase 01 imports the v2 fixtures. Patch `portal.backend.analysis_market.fetch_stock_candles`.

| Test | Expectation |
| --- | --- |
| `derive_feed_symbol` | `NSE: BLSPOLY` → `BLSPOLY.NS`; `BSE: 543210` → `543210.BO`; `MCX: SILVER`, `""` and `None` → `None` |
| `market_config_for` | A curated ID returns the curated config. An imported equity without tracking returns `origin == "derived"`. Silver v2.1 returns the SILVERBEES proxy config. A commodity without tracking, and `price_feed: null`, return `None`. |
| Publish Silver v2.1 through `/analysis/import` with patched candles | A snapshot is saved with symbol `SILVERBEES.NS` and `source_kind == "feed"` |
| Publish while the feed raises `ValueError` | The story is still saved and the flash says the chart will appear later |
| Admin `refresh-market` on the imported Silver | 302, and the snapshot is updated. A client receives 403, as today. |
| Daily update with one imported Silver and patched candles | `market_refreshed` contains the Silver asset ID. A commodity without tracking appears in `market_skipped`. |
| Edit Silver so `tracking.price_feed` changes to another symbol | The old snapshot is ignored by `analysis_detail` until it is refreshed |
| Delete the story | Its snapshot row is gone |

## Acceptance

- The existing 60 portal tests pass.
- A local run with a real network serves `/analysis/<silver_id>` with a hero chart from SILVERBEES daily closes. The source line reads "Yahoo Finance chart data (end of day)". Full component parity is phase 03.
- No change to curated pages except the admin form condition, which renders the same for curated stories.
