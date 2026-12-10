# Phase 06 · Briefing in the portal

## Goal

Store each briefing and expose it through routes. Show it on the library page (index impacts, a "Today's market news" card and the admin **Refresh market & news** button), on every story page ("Today's news impact" in the news chapter) and on a new `/analysis/briefing` page. GitHub Actions runs it on a schedule.

## Files

- `portal/backend/database.py`: `SQLITE_SCHEMA`
- `portal/supabase/migrations/020_analysis_daily_briefings.sql`: new
- `portal/backend/analysis_repository.py`
- `portal/backend/daily_briefing.py`: new adapter
- `portal/backend/research_stories.py`: curated `news_keywords`
- `portal/backend/analysis_routes.py`
- `portal/backend/security.py`: CSRF exemption
- `portal/templates/analysis/index.html`, `story.html`, `_news_impact.html` (new), `briefing.html` (new)
- `portal/static/analysis-story.css`
- `.github/workflows/analysis-news.yml`, `.github/workflows/market-hours-sync.yml`
- `.env.example`
- `portal/tests/test_daily_briefing.py`: new

## Storage

Add to `SQLITE_SCHEMA` in `database.py`:

```sql
CREATE TABLE IF NOT EXISTS analysis_daily_briefings (
    briefing_id TEXT PRIMARY KEY, slot TEXT NOT NULL, status TEXT NOT NULL,
    payload TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
```

New `020_analysis_daily_briefings.sql`, following the pattern of 017:

```sql
BEGIN;

CREATE TABLE IF NOT EXISTS public.analysis_daily_briefings (
    briefing_id text PRIMARY KEY,
    slot text NOT NULL,
    status text NOT NULL,
    payload text NOT NULL,
    created_at text NOT NULL,
    updated_at text NOT NULL
);
CREATE INDEX IF NOT EXISTS analysis_daily_briefings_created_idx ON public.analysis_daily_briefings (created_at DESC);
ALTER TABLE public.analysis_daily_briefings ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.analysis_daily_briefings FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.analysis_daily_briefings TO service_role;

COMMIT;
```

Repository functions, modelled on `save_market_snapshot` and `get_market_snapshot`:

```python
def save_daily_briefing(briefing_id: str, slot: str, status: str, payload: dict) -> None  # upsert, created_at kept on update
def get_daily_briefing(briefing_id: str) -> dict | None       # {"briefing_id", "slot", "status", "created_at", "updated_at", **payload}
def get_latest_daily_briefing() -> dict | None                 # newest with status complete or partial
def list_daily_briefings(limit: int = 14) -> list[dict]        # metadata only: id, slot, status, created_at
def prune_daily_briefings(keep_days: int = 30) -> None          # call after each save
```

As in `get_market_snapshot`, wrap reads in `try/except Exception: return None`, so a database without migration 020 shows no briefing instead of a server error.

## Adapter (`portal/backend/daily_briefing.py`)

```python
SLOTS = {"pre_open": "Pre-open briefing", "post_close": "Post-close briefing", "manual": "Manual update"}
COOLDOWN_SECONDS = 600
BUDGET_SECONDS = 50

def briefing_config() -> BriefingConfig: return BriefingConfig.from_env()

def asset_contexts() -> list[AssetContext]:
    """Published stories only. Curated stories read STORIES; imported stories read the normalised payload."""

def index_contexts() -> list[IndexContext]: ...   # from load_index_pulse()/snapshots (phase 04)

def run_daily_briefing(slot: str, *, resume: bool = False, now: datetime | None = None) -> tuple[dict, int]:
    """Return (response_json, http_status)."""

def latest_briefing() -> dict | None
def asset_news(asset_id: str, briefing: dict | None = None) -> dict | None      # assessment + resolved items
def index_impacts(briefing: dict | None = None) -> dict[str, dict]
def top_market_items(briefing: dict | None, limit: int = 3) -> list[dict]
```

`asset_contexts()` maps each source of story data to the engine fields:

| Field | Curated (`STORIES` and `RESEARCH_PROFILES`) | Imported v2 |
| --- | --- | --- |
| keywords | New `STORIES[id]["news_keywords"]`: BLS `["BLS Polymers", "BLSPOLY"]`, Technocraft `["Technocraft Ventures", "TECHNOCRAF"]`, Gold `["gold price", "MCX gold", "bullion", "gold ETF"]` | `tracking.news_keywords`, or else `[stock_name, symbol from listing]` |
| thesis | `hook` | `hook` (first 60 words) |
| drivers | Gold: the first item of each drivers row. Equities: the first 2 optimism plus the first 2 caution lines. | Commodity: `"{driver}: {reading}"` from the drivers block. Equity: the first 2 optimism plus the first 2 caution lines from the verdict block. |
| watch | The `RESEARCH_PROFILES[id]["watch"]` text as one item | Verdict `watch` (at most 5) |
| price_note and recent_move | From `repo.get_market_snapshot(id)`: the last close, date and label, flagged "(proxy)" when it is a proxy, and the one-month return | Same, only when a feed snapshot exists |

`run_daily_briefing` steps:

1. If `briefing_config().enabled` is false, return `({"status": "failed", "error": "gemini_not_configured", "failed": ["gemini_not_configured"], "remaining": []}, 503)`.
2. Work out the IST date and the briefing ID: `{YYYY-MM-DD}-{slot}`. For manual runs use `{YYYY-MM-DD}-manual-{HHMM}`.
3. Cooldown: if the latest briefing's `created_at` is less than `COOLDOWN_SECONDS` old and this is not a resume, return 429 with `retry_after_seconds`.
4. `since` is the previous briefing's `window.to` when that was within the last 72 hours. Otherwise use `now - 36h`. Keep the window at 72 hours or less.
5. `collect_news(FEEDS, now=now, since=since, extra=discover_gdelt(...))`, guarded so that a GDELT failure is ignored.
6. `build_daily_briefing(..., deadline=time.monotonic() + BUDGET_SECONDS - elapsed, existing=<stored payload if resume>)`.
7. Save with `save_daily_briefing`, call `prune_daily_briefings()`, and return 200 with `{"status", "briefing_id", "assets": n, "remaining": [...], "failed": [...]}`.

Return 503 only when everything failed. Catch `GeminiError` and `httpx.HTTPError` and turn them into `failed` codes. Never return exception text that might contain request details.

## Routes (`analysis_routes.py`)

1. **`/analysis/api/daily-update`**: formalise `part`.

   | `part` | Runs | `failed` holds |
   | --- | --- | --- |
   | absent (legacy) | links + market | link failures, as today |
   | `links` | GDELT links only | link failures |
   | `market` | `refresh_all_market_snapshots` | market failures |
   | `indices` | `refresh_index_snapshots` | index failures |
   | `all` | links + market + indices | all failures |

   Any other value returns 400. Every response includes `part`, `failed`, and the keys of each part it ran: `completed`, `market_refreshed`, `market_failed`, `market_skipped`, `market_remaining`, `indices_refreshed`, `indices_failed`. Use one deadline of `time.monotonic() + 50` across all parts. Return 503 only if nothing succeeded and something failed, as today.
2. **`POST /analysis/api/daily-briefing?slot=pre_open|post_close|manual&resume=0|1`**. Auth is `session.get("admin") or has_cron_credential()`, otherwise 401. The default slot is `manual`. An unknown slot returns 400. Response: `jsonify(body), status`.
3. **`GET /analysis/briefing`** (`@admin_or_client_required`) renders `analysis/briefing.html` with `briefing=latest_briefing()`, `history=list_daily_briefings(14)`, `slots=SLOTS` and `is_admin`. A `?id=` parameter selects one of the listed IDs. Validate it against `history` and never pass arbitrary input to the database. Flask matches the static `/briefing` rule ahead of `/<asset_id>`; verify that with a test.
4. **`analysis_index`**: add `briefing=latest_briefing()`, `index_news=index_impacts(briefing)` and `market_news=top_market_items(briefing, 3)`.
5. **`analysis_detail`** (curated and imported branches): add `todays_news=asset_news(asset_id)`.

In `security.py`, add `"analysis.api_daily_briefing"` to the endpoint set in `require_csrf` that the cron bearer bypasses. Admin browser calls still need `X-CSRF-Token`.

## Templates

**`analysis/_news_impact.html`** (new partial, used by story pages):

```jinja
{% if todays_news %}
<aside class="story-news-impact impact-{{ todays_news.impact }}" aria-labelledby="news-impact-title">
  <p class="story-chapter-kicker">{{ todays_news.slot_label }} · {{ todays_news.generated_human }} IST</p>
  <h4 id="news-impact-title">Today's news impact: {{ todays_news.label }}{% if todays_news.impact != 'none' %} · {{ todays_news.confidence }} confidence{% endif %}</h4>
  <p>{{ todays_news.summary }}</p>
  {% if todays_news.why %}<p class="story-text">{{ todays_news.why }}</p>{% endif %}
  {% if todays_news.items %}<ul class="story-news-items">{% for it in todays_news.items %}
    <li><a href="{{ it.url }}" target="_blank" rel="noopener noreferrer">{{ it.title }}</a> <span class="muted">· {{ it.source }} · {{ it.published_human }}</span></li>
  {% endfor %}</ul>{% endif %}
  {% if todays_news.watch_next %}<p class="story-source">Next to watch: {{ todays_news.watch_next }}</p>{% endif %}
  <p class="story-source">{{ todays_news.disclaimer }} <a href="{{ url_for('analysis.analysis_briefing') }}">Full briefing</a></p>
</aside>
{% endif %}
```

In `story.html`, inside the chapter loop right after the answer, add `{% if ch.id == 'news' %}{% include "analysis/_news_impact.html" %}{% endif %}`. This works for curated and imported stories regardless of `kind`. Optionally add a hero chip next to the meta line: `News today: {{ todays_news.label }}` linking to `#news`.

**`index.html`**:

- Each index card (phase 04) gets `{% set imp = index_news.get(card.index_id) %}{% if imp %}<span class="impact-chip impact-{{ imp.impact }}">{{ imp.label }}</span><p class="pulse-note">{{ imp.summary }}</p>{% endif %}`.
- Replace the static news card with: the briefing title and time, the market `summary` (the first 2 sentences), up to 3 key items as links (`{{ it.title }} · {{ it.source }}`) and "Read today's briefing →". Fall back to "The first briefing appears after the next scheduled update." when there is no briefing.
- Add the admin button, next to **Add analysis**:

  ```html
  <button type="button" class="btn" id="refresh-market-news">Refresh market &amp; news</button>
  <p class="muted" id="refresh-market-news-status" role="status" aria-live="polite"></p>
  ```

  Inside the existing nonce'd `<script>`, admin only:

  ```js
  const btn = document.getElementById("refresh-market-news");
  if (btn) btn.addEventListener("click", async () => {
    const token = document.querySelector('meta[name="csrf-token"]')?.content || "";
    const status = document.getElementById("refresh-market-news-status");
    const steps = [["Index levels", "/analysis/api/daily-update?part=indices"],
                   ["Story prices", "/analysis/api/daily-update?part=market"],
                   ["News briefing", "/analysis/api/daily-briefing?slot=manual"]];
    btn.disabled = true; let ok = 0; const notes = [];
    for (const [label, url] of steps) {
      status.textContent = `${label}…`;
      try {
        const r = await fetch(url, {method: "POST", credentials: "same-origin",
                                    headers: {"X-CSRF-Token": token, "Accept": "application/json"}});
        const body = await r.json().catch(() => ({}));
        if (r.ok) ok += 1;
        else notes.push(`${label}: ${body.error || (r.status === 429 ? "refreshed recently, try again later" : "failed")}`);
      } catch (_) { notes.push(`${label}: network error`); }
    }
    status.textContent = notes.length ? notes.join(" · ") : "Updated. Reloading…";
    if (ok) setTimeout(() => location.reload(), notes.length ? 2500 : 400);
    btn.disabled = false;
  });
  ```

  The CSP already allows `connect-src 'self'` and nonce'd inline scripts. Clients never see the button.

**`analysis/briefing.html`** (new; extends `base.html` for admins and `analysis/_reader.html` for clients, like `index.html`). It contains:

- a header with the slot label, IST date and time, and the window
- the market summary
- two index cards with their impact
- the key items
- the assets grouped by impact (Headwind, Supportive, Mixed, Unclear, Neutral, then a collapsed "No material news" list), each linking to its story `#news`
- the disclaimer
- a history list of the last 14 briefings
- admin only: a `sources_status` table and the `failed` and `remaining` lists

**CSS**: `.story-news-impact` (bordered card), `.impact-chip` plus `.impact-positive|negative|mixed|neutral|unclear|none`, `.pulse-note` and `.story-news-items`. Use the existing CSS variables (`--positive`, `--negative`, `--border`) so the dark theme keeps working. Bump the stylesheet version.

## Schedules (GitHub Actions)

Replace the triggers and the single step in `analysis-news.yml`:

```yaml
on:
  schedule:
    - cron: '0 2 * * *'      # 07:30 IST every day: pre-open briefing
    - cron: '0 11 * * 1-5'   # 16:30 IST weekdays: prices, links, post-close briefing
  workflow_dispatch:
    inputs:
      slot:
        type: choice
        options: [manual, pre_open, post_close]
        default: manual

permissions: {}
concurrency: analysis-news-refresh

jobs:
  refresh:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    env:
      UPDATER_ORIGIN: ${{ vars.PUBLIC_BASE_URL || 'https://alder-vane.vercel.app' }}
      CRON_SECRET: ${{ secrets.CRON_SECRET }}
      SLOT: ${{ github.event_name == 'workflow_dispatch' && inputs.slot || (github.event.schedule == '0 2 * * *' && 'pre_open' || 'post_close') }}
    steps:
      - name: Check secret
        run: test -n "$CRON_SECRET"
      - name: Refresh index levels
        run: |
          curl --proto "=https" --max-time 60 --fail-with-body --silent --show-error --request POST \
            --header "Authorization: Bearer ${CRON_SECRET}" \
            "${UPDATER_ORIGIN%/}/analysis/api/daily-update?part=indices" | jq -e '.failed | length == 0'
      - name: Refresh story prices
        if: env.SLOT != 'pre_open'
        run: |
          curl --proto "=https" --max-time 60 --fail-with-body --silent --show-error --request POST \
            --header "Authorization: Bearer ${CRON_SECRET}" \
            "${UPDATER_ORIGIN%/}/analysis/api/daily-update?part=market" | jq -e '.failed | length == 0'
      - name: Refresh discovery links
        if: env.SLOT != 'pre_open'
        continue-on-error: true            # GDELT rate-limits
        run: |
          curl --proto "=https" --max-time 60 --fail-with-body --silent --show-error --request POST \
            --header "Authorization: Bearer ${CRON_SECRET}" \
            "${UPDATER_ORIGIN%/}/analysis/api/daily-update?part=links" | jq '{completed, failed}'
      - name: Build news briefing
        run: |
          resume=0
          for attempt in 1 2 3; do
            body=$(curl --proto "=https" --max-time 60 --silent --show-error --request POST \
              --header "Authorization: Bearer ${CRON_SECRET}" \
              "${UPDATER_ORIGIN%/}/analysis/api/daily-briefing?slot=${SLOT}&resume=${resume}")
            echo "$body" | jq '{status, briefing_id, remaining: (.remaining | length), failed}'
            [ "$(echo "$body" | jq '.remaining | length')" = "0" ] && break
            resume=1
          done
          echo "$body" | jq -e '.status == "complete" or .status == "partial"'
```

This removes the old 13:37 UTC trigger, because its work now runs at 11:00 UTC. Scheduled GitHub runs can start late. A run cut short by the cooldown should not happen, because the schedules are hours apart and resumes bypass the cooldown.

Add this step to `market-hours-sync.yml` after the price ping, so the index cards refresh every 15 minutes while the market is open:

```yaml
      - name: Refresh index levels
        continue-on-error: true
        env:
          UPDATER_ORIGIN: ${{ vars.PUBLIC_BASE_URL || 'https://alder-vane.vercel.app' }}
          CRON_SECRET: ${{ secrets.CRON_SECRET }}
        run: |
          curl --proto "=https" --max-time 30 --fail --silent --show-error --output /dev/null --request POST \
            --header "Authorization: Bearer ${CRON_SECRET}" "${UPDATER_ORIGIN%/}/analysis/api/daily-update?part=indices"
```

## `.env.example`

```sh
# Daily news briefing (Google AI Studio key). Leave empty to disable. Server-side only; never commit a real key.
GEMINI_API_KEY=
# GEMINI_MODEL=gemini-3.8-flash
# GEMINI_TIMEOUT_SECONDS=25
# BRIEFING_MAX_ASSETS_PER_CALL=8
# BRIEFING_MAX_PARALLEL_CALLS=3
```

## Tests (`portal/tests/test_daily_briefing.py`)

Patch `portal.backend.daily_briefing.collect_news` to return fixed `NewsItem`s, and patch `discover_gdelt` to return `[]`. Inject a fake `generate` by patching `stock_analysis.news.briefing.generate_json`. Use `patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"})`.

| Test | Expectation |
| --- | --- |
| No credentials | 401. A cron bearer gets 200. An admin without `X-CSRF-Token` gets 400; with the token, 200. A client gets 403 or 401. |
| No key | 503 with `gemini_not_configured`. Pages still render with no panel. |
| Run then page views | `/analysis` shows the market summary, Nifty and Bank Nifty impact chips and 3 key item links (their URLs come from the stored items). The BLS story shows "Today's news impact". `/analysis/briefing` returns 200 for admin and client. |
| Cooldown | A second manual run within 10 minutes returns 429 with `retry_after_seconds`. `resume=1` is allowed. |
| Resume | With a deadline forced low, the first call returns `remaining`. A `resume=1` call completes the same `briefing_id`. |
| Safety | A model `summary` containing `https://evil.example` renders without that URL, and an unsupplied item ID is not rendered as a link |
| Migration missing | Drop the table in the test database. Pages still return 200. |
| `daily-update` parts | Legacy (no `part`) keeps today's keys and values. `part=bogus` returns 400. `part=all` includes the index keys (patch `fetch_index_chart`). |
| Route order | `/analysis/briefing` reaches the briefing view, not `analysis_detail` |

## Acceptance

- Portal and `stock_analysis` tests pass. Run `graphify update .`.
- A local run with a real key: clicking **Refresh market & news** fills both index cards, the news card and the story panels within about a minute. A second click within 10 minutes reports the cooldown.
