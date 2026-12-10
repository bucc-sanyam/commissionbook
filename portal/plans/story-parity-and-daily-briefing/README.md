# Story parity and daily news briefing

Status: phases 01–06 are implemented locally; phase 07 checks are partly complete. A live briefing smoke test and the original before/after curated HTML comparison remain outstanding. Nothing has been deployed. Deployment and pushing need a separate request.

This plan covers two tasks:

1. **Story parity.** Every imported Gemini story (for example Silver) should read like the curated BLS Polymers, Technocraft Ventures and MCX Gold pages, with no per-asset code. Each story tells the reader what the asset has done, where it is now and what could happen next.
2. **Daily briefing.** Each day, the portal collects market news, asks the Gemini API what it may mean for Nifty 50, Bank Nifty and every covered asset, and shows the result on the library page, the story pages and a briefing page. An admin button refreshes index levels, story prices and the briefing on demand.

Work through the phases in order. Each phase file lists the files to change, code outlines, tests and acceptance checks. Phases 01–03 can ship without the other phases. Phase 04 has no dependencies. Phases 05 and 06 need a Gemini API key.

| Phase | File | Outcome | Depends on |
| --- | --- | --- | --- |
| 01 | [01-schema-v2.1.md](01-schema-v2.1.md) | The validator accepts the additive v2.1 fields `tracking`, event `label`/`affects` and scenario `name` | none |
| 02 | [02-market-feed.md](02-market-feed.md) | Imported stories get a daily Yahoo price feed through the same code path as curated stories | 01 |
| 03 | [03-renderer-parity.md](03-renderer-parity.md) | v2 chapters render the curated components, gold-specific wording is generalised, and preview shows the real page with diagnostics | 01, 02 |
| 04 | [04-index-pulse.md](04-index-pulse.md) | The Nifty 50 and Bank Nifty cards show the last close, the change and an intraday quote labelled "may be delayed" | none |
| 05 | [05-briefing-engine.md](05-briefing-engine.md) | `stock_analysis/news/` collects news and asks Gemini for a structured impact briefing | none |
| 06 | [06-briefing-portal.md](06-briefing-portal.md) | Storage, API routes, schedules, the library news card, the story impact panel, the briefing page and the admin button | 04, 05 |
| 07 | [07-qa-and-rollout.md](07-qa-and-rollout.md) | Regression and visual checks, and the rollout order | all |

The final Gemini Chat prompt is [../stock-story-import/10-gemini-research-system-prompt-v2.1.txt](../stock-story-import/10-gemini-research-system-prompt-v2.1.txt). Use it only after phase 01 is deployed. Until then the live validator rejects `tracking` and scenario `name`, so keep using prompt 08. The reference schema is [../stock-story-import/story-v2.1.schema.json](../stock-story-import/story-v2.1.schema.json). The local-model kickoff is [../stock-story-import/11-local-model-handoff-v2.txt](../stock-story-import/11-local-model-handoff-v2.txt).

## Findings

### Schema v2

Keep schema v2. It is strict and typed: it has exact keys, source IDs on every claim, instrument and unit identity, ordered chapters and dated observations. It is not the main reason Silver looks weaker than BLS Polymers. Four gaps are worth fixing additively as v2.1, with `schema_version` still 2:

| Gap | Effect | v2.1 change |
| --- | --- | --- |
| The JSON cannot name a listed price to chart daily | Imported charts depend on the few prices Gemini typed. These are sparse, stale and hard to verify. | Optional root `tracking.price_feed` (an NSE/BSE Yahoo symbol, label, unit and proxy flag) |
| There are no news phrases for an asset | The daily briefing cannot match headlines to imported stories | `tracking.news_keywords` (1–6 phrases) |
| Scenario `name` is rejected | Scenario cards and outlook bands lose the short names that curated stories show ("Steady", "Squeeze") | Optional scenario `name` (up to 40 characters) |
| The renderer reads event `label`/`affects`, but the contract does not define them | Chart markers have no text, and events do not link to chapters | Optional `label` (up to 12 characters) and `affects` (valid chapter IDs) |

The v2 reference schema also had `business_vs_price.financial_from/to` as ISO dates. The runtime and fixtures use labels such as `FY2025`, so the equity fixture fails the old reference schema with two errors. The v2.1 reference schema accepts any non-empty label.

### Why imported stories look weaker

The schema is not the main cause. The problems are in rendering. The behaviour was reproduced with the `TEST SILVER FUTURES` fixture (`_make_commodity_v2()` in `portal/tests/test_story_v2_import.py`). The production Silver JSON is not available locally, so the fixture is the only Silver data inspected.

| Cause | Evidence | Fixed in |
| --- | --- | --- |
| `normalize_v2_story` sets `kind: None` on every chapter except outlook, so none of the curated components render. All content ends up in "Evidence and details". | `story_v2.py` line 647 | 03 |
| Imported stories have no price feed, so there are no candles, RSI, moving averages or outlook leaning. With 3 report points the chart chapter is text only. With 15 points the outlook appears but shows "No current leaning yet". | reproduced | 02 |
| `_safe_divergence` sends `sales_change_pct`/`profit_change_pct`, but the calculator reads `sales_growth_pct`/`profit_growth_pct`, so every imported row is "unavailable" | reproduced: `('1Y', 'unavailable', None, None, 12.0)` | 03 |
| A single `null` in `datasets.annuals` makes `build_fundamental_story` raise. `_safe_fundamentals` swallows the error, and all three equity charts disappear without a message. | reproduced | 03 |
| Gold wording is hard-coded: the lot formula "per 10 g × 100", "Gold proxy only", "tonnes" and "Quarterly demand estimates" | `story.html` lines 170–194 and 365–367 | 03 |
| Admin preview shows a plain list, not the reader page | `import.html` ignores `preview_vm` | 03 |
| The library index cards look up `snapshots['^NSEI']`, but snapshots are keyed by story asset ID. `fetch_stock_candles('^NSEI')` rejects `^`, so the cards always say "Awaiting update". | `index.html` lines 24–39, `prices.py` line 107 | 04 |
| The daily update refreshes curated stories only. The news card is static text. | `analysis_routes.py` lines 293–325 | 02, 06 |

## Key decisions

- **Render-time adapter, not a new schema.** `story_view_model.py` maps chapter ID to component `kind`, but only when that component's data exists. Blocks used by a component are removed from the evidence list so nothing appears twice. Published v2 stories improve automatically without being imported again.
- **One price pipeline.** Imported stories use the curated pipeline: `fetch_stock_candles` → `_complete_sessions` → `build_technical_snapshot` → `analysis_market_snapshots`. Report-supplied `datasets.market` points are only a fallback. They are never plotted together with feed data.
- **Feed rules.** Feeds are INR NSE/BSE listings only. An equity feed must be the share itself. A commodity feed is a labelled proxy unless it is the ETF itself. Silver uses `SILVERBEES.NS` as a proxy. An equity without `tracking` derives its feed from its listing (`NSE: SYM` → `SYM.NS`). Commodities are never guessed.
- **No Search grounding for stored briefings.** Gemini API terms let grounded results be shown only to the user who sent the prompt. They must be shown with Google Search Suggestions, and they may not be cached, stored or modified. The briefing is stored and shared with clients, so the portal collects the news itself from official and publisher RSS feeds plus the existing GDELT discovery links. Gemini runs with no tools and must return structured JSON that cites portal-assigned item IDs. Every URL shown comes from a fetched item, never from model text.
- **Gemini Interactions API.** Use `POST https://generativelanguage.googleapis.com/v1beta/interactions` with headers `x-goog-api-key` and `Api-Revision: 2026-05-20`. Send `system_instruction`, `input`, `response_format` (`{"type": "text", "mime_type": "application/json", "schema": …}`), `generation_config.thinking_level` and `store: false`. Read text from `steps[].content[]` where the step type is `model_output`. Do not send `temperature`, because Gemini 3.6+ and 4 ignore it. The Gemini docs verified on 10 Dec 2026 still support `generateContent` as legacy, so keep transport details inside `gemini_client.py`.
- **No advice.** The briefing does not give buy, sell or hold calls, price targets, stop-losses, odds or predicted levels. It shows impact on the story drivers as Supportive, Headwind, Mixed, Neutral, Unclear or No material news. Each impact shows a confidence level, the cited headlines and a disclaimer.
- **Schedules use GitHub Actions** with the existing `CRON_SECRET` bearer. Vercel Hobby crons run at most once a day with ±59-minute precision. The pre-open briefing runs at 02:00 UTC (07:30 IST) every day. Prices and the post-close briefing run at 11:00 UTC (16:30 IST) on weekdays. The existing 15-minute market-hours workflow also refreshes index levels.
- **Time limits.** Vercel `maxDuration` is 60 s, so each request stops starting new work after 50 s. It returns partial results plus `remaining`, and the workflow resumes up to three times.

## Rules that apply to every phase

- Keep source URLs bare. The display name must match the admin field and `asset.name`.
- Use observed prices only. An intraday quote is not a daily close or a settlement. Never fabricate, interpolate or mix price histories (futures expiries, spot and ETF).
- Qualitative scenarios and watchlists must stay readable when no chart is available. Show volatility ranges only when there is enough data, and label them clearly.
- Preserve existing Markdown reports, published URLs, admin controls, client access gates and curated stories. A curated page should differ only through new additive panels.
- Write no per-asset code. Asset differences belong in data (`tracking`, curated `STORIES` entries).
- Website code goes in `portal/`. The news engine goes in `stock_analysis/news/` with a small public entry point, and the Flask adapter goes in `portal/backend/daily_briefing.py`. `stock_analysis` must not import Flask or `portal`.
- Network calls in tests are always mocked. Use disposable SQLite state as the existing tests do.
- Keep secrets in the server environment only. Never put a key in templates, JavaScript, logs, exception text or committed files.

## Files touched

New:

- `portal/backend/story-v2.1.schema.json` (copy of the plan's reference schema)
- `portal/backend/daily_briefing.py`
- `portal/templates/analysis/briefing.html`, `portal/templates/analysis/_news_impact.html`
- `portal/supabase/migrations/020_analysis_daily_briefings.sql`
- `stock_analysis/news/__init__.py`, `config.py`, `models.py`, `sources.py`, `feeds.py`, `matching.py`, `gemini_client.py`, `prompts.py`, `briefing.py`
- `portal/tests/test_story_v21.py`, `test_story_parity.py`, `test_index_pulse.py`, `test_daily_briefing.py`
- `stock_analysis/tests/test_news_feeds.py`, `test_news_briefing.py`, `test_gemini_client.py`

Changed:

- `portal/backend/story_v2.py`, `story_view_model.py`, `analysis_market.py`, `analysis_routes.py`, `analysis_repository.py`, `prices.py`, `research_stories.py`, `database.py`, `security.py`
- `portal/templates/analysis/story.html`, `index.html`, `import.html`
- `portal/static/analysis-story.css` (bump its `v=` query in the templates)
- `.github/workflows/analysis-news.yml`, `.github/workflows/market-hours-sync.yml`
- `.env.example`, `REPO_STRUCTURE.txt`, `portal/plans/stock-story-import/README.md`

## Environment variables (phases 05–06)

| Name | Default | Purpose |
| --- | --- | --- |
| `GEMINI_API_KEY` | empty, which disables the briefing | Google AI Studio key. Set it in Vercel (Production) and in the local `.env`. Never commit it. |
| `GEMINI_MODEL` | `gemini-3.8-flash` | Any current Gemini model that supports structured output |
| `GEMINI_TIMEOUT_SECONDS` | `25` | Timeout for each call |
| `BRIEFING_MAX_ASSETS_PER_CALL` | `8` | Assets in each Gemini call |
| `BRIEFING_MAX_PARALLEL_CALLS` | `3` | Number of concurrent Gemini calls |

On the free tier, Google may use prompts to improve its products. The prompts contain only public headlines and public research text, with no client data. Enable billing if that matters or if the free-tier rate limits get in the way.

## Commands

Run from the repository root. Create `.venv` first if it does not exist (`python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt`, using Target Artifactory as configured).

```sh
.venv/bin/python -m unittest discover -s portal/tests
.venv/bin/python -m unittest discover -s stock_analysis/tests -p "test_*.py"
graphify update .                # after portal or integration changes
graphify update stock_analysis   # after stock_analysis-only changes
```

Baseline on 10 Dec 2026: 60 portal tests and 26 stock_analysis tests pass.

## Definition of done

- An imported equity with complete datasets, and an imported commodity with `tracking`, render every component that the matching curated story shows, using the same DOM hooks. Phase 03 lists them.
- The already-published Silver story improves without re-import. After `tracking` is added through **Edit story**, it shows the SILVERBEES proxy chart, RSI, the outlook leaning and a per-kg lot calculator.
- **Refresh market & news** updates both index cards, the story prices and the briefing. Pages show the stored result with dates and sources.
- The curated BLS, Technocraft and Gold pages are unchanged apart from the new news panel.
- All tests pass, the graph is updated and nothing is deployed without a separate request.
