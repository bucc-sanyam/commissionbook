# Graph Report - Commission  (2026-12-11)

## Corpus Check
- 145 files · ~411,226 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4104 nodes · 8115 edges · 197 communities (161 shown, 36 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 184 edges (avg confidence: 0.68)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9e1ae6f7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- he
- web.py
- pn
- zi
- zi
- create_app
- lightweight-charts.js
- trade_parser.py
- oi
- ps
- lightweight-charts.js
- an
- ds
- ValidationError
- se
- te
- prices.py
- database.py
- u
- ht
- yi
- app.js
- TestAnalysisPortal
- analysis_routes.py
- u
- .Ot
- ResearchStoryTests
- .l
- j
- on
- ks
- .Ab
- .qt
- c
- push.py
- yn
- et
- ki
- c
- .ko
- N
- .Jp
- Appendix B: Research stories code
- build_technical_snapshot
- SupabaseStorage
- ji
- z
- .Hs
- Dark theme rebuild, research stories and site upgrades
- vercel.json
- .od
- .i_
- AnalysisStore
- .Fc
- ct
- bn
- __init__.py
- .Ou
- Commission Book
- .ju
- lt
- .Ii
- at
- mn
- zt
- contracts.py
- f
- .l
- analysis_repository.py
- .br
- di
- .Bn
- yt
- .O_
- gt
- AdminSignalsTests
- AGENTS.md
- Alder & Vane redesign brief
- Appendix A: Dark theme code
- __init__.py
- AGENTS.md
- __init__.py
- README.md
- vn
- ft
- Appendix C: Quality assurance
- kpis
- base.py
- os
- ResearchRequest
- gn
- analysis_market.py
- format_ist
- .Fi
- ri
- theme.js
- .key
- xe
- et
- README.md
- definitions
- definitions
- nt
- upload.js
- required
- he
- kpi
- properties
- graphify.md
- graphify.md
- __init__.py
- kpi
- properties
- story_view_model.py
- properties
- items
- required
- properties
- properties
- properties
- properties
- properties
- required
- properties
- $ref
- properties
- $ref
- blocks
- required
- required
- enum
- enum
- refs
- refs
- story-v2.schema.json
- story-v2.schema.json
- dependencies
- .Hu
- .Ot
- datasets
- blocks
- TestEquityStoryNewSections
- hook
- GeminiError
- properties
- label
- properties
- label
- properties
- properties
- properties
- ht
- .Ia
- definitions
- properties
- properties
- TestIpoStory
- properties
- definitions
- save_imported_story
- daily_briefing.py
- tracking
- Phase 05 · Briefing engine (`stock_analysis/news/`)
- DailyBriefingTests
- properties
- properties
- $ref
- $ref
- Phase 01 · Schema v2.1 (validator and normaliser)
- BriefingTests
- required
- required
- Phase 02 · Daily price feed for imported stories
- Phase 06 · Briefing in the portal
- enum
- enum
- Phase 03 · Renderer parity for v2 stories
- Phase 04 · Nifty 50 and Bank Nifty cards
- Story parity and daily news briefing
- Phase 07 · QA and rollout
- story-v2.1.schema.json
- dependencies
- Research stories from Gemini
- story-v2.1.schema.json
- dependencies
- TestStoryV21
- we
- blocks
- renderChartAndTable
- ti
- .od
- kpis
- AccessTests
- format_ist
- chapters

## God Nodes (most connected - your core abstractions)
1. `get_db()` - 81 edges
2. `ki` - 81 edges
3. `create_app()` - 71 edges
4. `an()` - 68 edges
5. `sn()` - 65 edges
6. `f()` - 64 edges
7. `vn` - 57 edges
8. `ds()` - 55 edges
9. `yi()` - 49 edges
10. `ValidationError` - 44 edges

## Surprising Connections (you probably didn't know these)
- `run_admin_signals()` --indirect_call--> `GeminiError`  [INFERRED]
  portal/backend/admin_signals.py → stock_analysis/news/gemini_client.py
- `run_daily_briefing()` --indirect_call--> `GeminiError`  [INFERRED]
  portal/backend/daily_briefing.py → stock_analysis/news/gemini_client.py
- `run_admin_signals()` --references--> `BriefingConfig`  [EXTRACTED]
  portal/backend/admin_signals.py → stock_analysis/news/config.py
- `run_admin_signals()` --calls--> `generate_json()`  [EXTRACTED]
  portal/backend/admin_signals.py → stock_analysis/news/gemini_client.py
- `build_feed_snapshot()` --calls--> `build_technical_snapshot()`  [EXTRACTED]
  portal/backend/analysis_market.py → stock_analysis/calculations/technicals.py

## Import Cycles
- None detected.

## Communities (197 total, 36 thin omitted)

### Community 0 - "he"
Cohesion: 0.05
Nodes (46): minLength, type, properties, minLength, type, anyOf, enum, type (+38 more)

### Community 1 - "web.py"
Cohesion: 0.20
Nodes (11): flask, hashlib, hmac, csrf_token(), has_cron_credential(), local_setup_allowed(), _request_is_loopback(), require_csrf() (+3 more)

### Community 3 - "zi"
Cohesion: 0.07
Nodes (32): minLength, type, properties, minLength, type, anyOf, pattern, type (+24 more)

### Community 4 - "zi"
Cohesion: 0.15
Nodes (10): bs(), gs(), hs(), ms(), ps, qs(), rs(), ws() (+2 more)

### Community 5 - "create_app"
Cohesion: 0.05
Nodes (37): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+29 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.09
Nodes (4): cs(), ds(), fs(), Ts()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (45): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+37 more)

### Community 8 - "oi"
Cohesion: 0.20
Nodes (9): 1. High-Level Architecture, 2. Core Modules & Every Function, A. `stock_analysis/contracts.py`, B. `stock_analysis/persistence.py` — `AnalysisStore`, C. `stock_analysis/graph.py` — `run_initial_research`, D. `stock_analysis/observability.py` — `record_stage_trace`, E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`, F. `stock_analysis/cli.py` (+1 more)

### Community 10 - "lightweight-charts.js"
Cohesion: 0.03
Nodes (28): ae(), as(), bi(), bt(), d(), di(), dt, E (+20 more)

### Community 13 - "ValidationError"
Cohesion: 0.13
Nodes (30): _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), inspect_local(), migrate_local() (+22 more)

### Community 14 - "se"
Cohesion: 0.13
Nodes (19): api_calculate_term(), edit_imported_story(), import_stock_analysis(), _refresh_feed_quietly(), _render_v2_preview(), build_summary_payload(), Build library index summary payload stored alongside imported stories., GlossaryEntry (+11 more)

### Community 15 - "te"
Cohesion: 0.16
Nodes (6): _full_equity_v21(), _full_silver_v21(), _hero_data(), Complete equity v2.1: 5 annual rows, 3 peers, 4 ownership quarters, a full     b, Silver v2.1 extended with a chartable 4-row balances group (same period, group a, StoryParityRenderTests

### Community 16 - "prices.py"
Cohesion: 0.08
Nodes (33): _candles_from_result(), _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_index_chart(), fetch_stock_candles(), fetch_stock_quote(), format_ist_timestamp() (+25 more)

### Community 17 - "database.py"
Cohesion: 0.04
Nodes (88): click, defusedxml_common, itsdangerous, math, openpyxl, openpyxl_cell_cell, openpyxl_styles, openpyxl_utils_exceptions (+80 more)

### Community 19 - "ht"
Cohesion: 0.06
Nodes (28): ge(), O(), se(), xe, addRow(), authorization(), checkRow(), commitSubmission() (+20 more)

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 22 - "TestAnalysisPortal"
Cohesion: 0.14
Nodes (25): _best_snapshot(), build_signal_contexts(), build_signals_dashboard(), _clean_text(), evaluate_signal_row(), evaluate_single_admin_signal(), _finite_pos(), _normalize_signal() (+17 more)

### Community 23 - "analysis_routes.py"
Cohesion: 0.09
Nodes (26): functools, load_index_pulse(), _previous_weekday(), The most recent weekday strictly before `d`, as an ISO date., One card per index, in INDEX_FEEDS order. No network calls: reads stored snapsho, admin_signals_view(), analysis_briefing(), analysis_glossary() (+18 more)

### Community 24 - "u"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 25 - ".Ot"
Cohesion: 0.07
Nodes (5): ai(), ct, li(), oi, ri

### Community 26 - "ResearchStoryTests"
Cohesion: 0.09
Nodes (13): _intraday_quote(), Return a same-day intraday level (measured against the last complete close), or, BuildIndexSnapshotTests, FetchIndexChartTests, index_candles(), index_chart_data(), IndexPulseRouteTests, IntradayQuoteTests (+5 more)

### Community 27 - ".l"
Cohesion: 0.22
Nodes (7): get_storage(), LocalStorage, safe_path(), StorageUnavailable, SupabaseStorage, validate_image(), _store_portal_proof_image()

### Community 28 - "j"
Cohesion: 0.09
Nodes (15): Asset, Evidence, Forecast, Any, Quote, Typed data contracts and validation shared at the stock_analysis boundary., Report, ResearchRequest (+7 more)

### Community 29 - "on"
Cohesion: 0.20
Nodes (23): build_imported_story_view_model(), build_ipo_summary(), _complete_annual_rows(), _demand_from_balances(), _events_from_timeline(), _fmt_comma(), _fmt_iso_short(), _fmt_iso_window() (+15 more)

### Community 30 - "ks"
Cohesion: 0.06
Nodes (36): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+28 more)

### Community 31 - ".Ab"
Cohesion: 0.08
Nodes (6): H, j, L, qt, xi, yn

### Community 33 - "c"
Cohesion: 0.07
Nodes (34): minLength, type, properties, minLength, type, anyOf, pattern, type (+26 more)

### Community 34 - "push.py"
Cohesion: 0.23
Nodes (27): _parse_import_submission(), Decode optional .json upload or textarea and dispatch to v2 JSON or v1/legacy Ma, ValueError, Raised when pasted Markdown fails validation, with line/chapter context., StoryImportError, _is_finite_number(), _is_safe_http_url(), looks_like_json_candidate() (+19 more)

### Community 35 - "yn"
Cohesion: 0.08
Nodes (15): alpha(), barChart(), baseOptions(), colors(), cssVar(), drawAll(), drawFundamentals(), drawOutlook() (+7 more)

### Community 36 - "et"
Cohesion: 0.20
Nodes (3): synthetic_candles(), Publish the Silver v2.1 fixture through /analysis/import with patched candles., StoryParityFeedTests

### Community 37 - "ki"
Cohesion: 0.13
Nodes (12): decimal, close_db(), complete_request(), Database, init_local(), install_database(), _params(), Result (+4 more)

### Community 39 - ".ko"
Cohesion: 0.20
Nodes (5): Path, AnalysisStore, Any, File-backed transactional store for runs, checkpoints, and published pointers., TestWorkflowAndUpdates

### Community 41 - ".Jp"
Cohesion: 0.14
Nodes (13): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+5 more)

### Community 42 - "Appendix B: Research stories code"
Cohesion: 0.08
Nodes (24): Appendix B: Research stories code, B1. Technical indicators and readings, B2. Fundamentals story, B3. Glossary additions, B4a. Tests: calculations, B4b. Tests: glossary, B5. Story content, B6a. Local schema (+16 more)

### Community 43 - "build_technical_snapshot"
Cohesion: 0.09
Nodes (30): statistics, adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX (+22 more)

### Community 44 - "SupabaseStorage"
Cohesion: 0.06
Nodes (7): Cn, I, ii, kn, ks, ls(), xs()

### Community 45 - "ji"
Cohesion: 0.08
Nodes (9): drawDonut(), drawEarnings(), monthLabel(), svgElement(), at, In, qn(), xn() (+1 more)

### Community 46 - "z"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 47 - ".Hs"
Cohesion: 0.05
Nodes (37): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+29 more)

### Community 48 - "Dark theme rebuild, research stories and site upgrades"
Cohesion: 0.05
Nodes (43): 0.1 What you are building, 0.2 Golden rules, 0.3 Environment and commands (run from the repository root), 0.4 Definition of done, 0. Read this first, 1. Owner decisions (defaults already applied in this plan), 2.1 Dark theme: why it looks broken, 2.2 Light theme (kept as is) (+35 more)

### Community 49 - "vercel.json"
Cohesion: 0.29
Nodes (6): bom1, builds, crons, regions, routes, version

### Community 50 - ".od"
Cohesion: 0.08
Nodes (38): additionalProperties, properties, required, type, additionalProperties, properties, required, type (+30 more)

### Community 51 - ".i_"
Cohesion: 0.09
Nodes (7): en(), f(), hn(), ln(), rn(), tn(), vn

### Community 52 - "AnalysisStore"
Cohesion: 0.07
Nodes (45): additionalProperties, properties, required, type, additionalProperties, properties, required, type (+37 more)

### Community 53 - ".Fc"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

### Community 55 - "bn"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 57 - ".Ou"
Cohesion: 0.05
Nodes (4): mn, nn(), sn(), wn()

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 60 - "lt"
Cohesion: 0.14
Nodes (14): price_feed, type, additionalProperties, allOf, description, properties, type, is_proxy (+6 more)

### Community 61 - ".Ii"
Cohesion: 0.16
Nodes (15): concurrent_futures, canonical_url(), clean_text(), collect_news(), discover_gdelt(), fetch_feed(), _fetch_google_news_phrase(), parse_feed() (+7 more)

### Community 62 - "at"
Cohesion: 0.05
Nodes (37): properties, close, dii_pct, fii_pct, financial_from, financial_to, geography, group (+29 more)

### Community 63 - "mn"
Cohesion: 0.09
Nodes (8): G(), ki, ni, u(), vs(), X(), z(), _()

### Community 65 - "contracts.py"
Cohesion: 0.10
Nodes (25): logging, main(), Admin-operated CLI for initial research, resume, and publication., AnalysisConfig, Configuration for stock_analysis workflows, budgets, and publication defaults., ResearchRun, Any, Time-bounded incremental update entry point for Vercel. (+17 more)

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "analysis_repository.py"
Cohesion: 0.11
Nodes (45): approve_all_pending_updates(), approve_pending_update(), count_pending_updates(), create_research_request(), decide_research_request(), delete_market_snapshot(), discard_all_pending_updates(), discard_pending_update() (+37 more)

### Community 69 - ".br"
Cohesion: 0.13
Nodes (3): be(), Ce(), It

### Community 72 - "yt"
Cohesion: 0.10
Nodes (19): ACT I — THE BUSINESS, ACT II — THE NUMBERS, ACT III — THE MARKET, ACT IV — THE VERDICT, Bharat Rasayan Limited, Chapter 10: Both Sides, Scenarios & Watchlist, Chapter 11: Key Takeaways & Concept to Master, Chapter 12: Illustrative 1-Month Volatility Outlook (+11 more)

### Community 73 - ".O_"
Cohesion: 0.07
Nodes (34): minLength, type, properties, minLength, type, anyOf, pattern, type (+26 more)

### Community 74 - "gt"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Commission Book — Project Summary, Commission Rules (+3 more)

### Community 78 - "Appendix A: Dark theme code"
Cohesion: 0.17
Nodes (11): A1. Colour bridge codemod (`/tmp/dark_bridge_codemod.py`), A2. Dark stylesheet, A3. Finalise `style.css` (`/tmp/style_finalize.py`), A4. Theme controller, A5. Chart patch (`/tmp/chart_patch.py`), A6. `base.html`, A7. `settings.html`, A8. `web.py` (+3 more)

### Community 84 - "vn"
Cohesion: 0.06
Nodes (34): additionalProperties, required, dii_pct, fii_pct, financial_from, financial_to, geography, group (+26 more)

### Community 85 - "ft"
Cohesion: 0.06
Nodes (34): required, close, dii_pct, fii_pct, financial_from, financial_to, fixing, geography (+26 more)

### Community 86 - "Appendix C: Quality assurance"
Cohesion: 0.25
Nodes (7): Appendix C: Quality assurance, C1. Sample data, C1a. `qa_seed.py` (save as `/tmp/qa_seed.py`), C2. Two servers for comparison, C3. Dark audit (`/tmp/qa_dark_audit.py`), C4. Light-mode equivalence (`/tmp/qa_light_equivalence.py`), C5. Manual checklist (390 px phone and 1440 px desktop)

### Community 87 - "kpis"
Cohesion: 0.22
Nodes (4): normalize_v2_story(), Normalize a validated v2 JSON document into the portal's internal story payload., _make_commodity_v2(), TestStoryV2Import

### Community 88 - "base.py"
Cohesion: 0.25
Nodes (5): Protocol, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback., Provider adapters for stock_analysis.

### Community 89 - "os"
Cohesion: 0.14
Nodes (23): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., datetime, io, json, os, pathlib, Tests for the admin-only Gemini buy/sell Call Tracker and accuracy audit., Tests for Phase 2 & 3: Analysis routes, permissions, isolation, and learning. (+15 more)

### Community 90 - "ResearchRequest"
Cohesion: 0.17
Nodes (3): st, tt, y()

### Community 91 - "gn"
Cohesion: 0.13
Nodes (15): tracking, news_keywords, price_feed, maxItems, minItems, type, uniqueItems, anyOf (+7 more)

### Community 92 - "analysis_market.py"
Cohesion: 0.10
Nodes (35): build_feed_snapshot(), build_illustrative_outlook(), build_index_snapshot(), build_market_diff(), _build_monthly_hero_series(), _complete_sessions(), derive_feed_symbol(), _fmt_snap_close() (+27 more)

### Community 94 - ".Fi"
Cohesion: 0.05
Nodes (39): additionalProperties, required, close, dii_pct, fii_pct, financial_from, financial_to, fixing (+31 more)

### Community 96 - "theme.js"
Cohesion: 0.50
Nodes (7): apply(), preference(), resolved(), setPreference(), syncControls(), theme(), writeCookie()

### Community 97 - ".key"
Cohesion: 0.12
Nodes (17): build_imported_story_charts_and_forecasts(), _is_safe_url(), make_asset_id(), make_identity_key(), normalize_stock_name(), _parse_pipe_table(), parse_stock_story_markdown(), Any (+9 more)

### Community 98 - "xe"
Cohesion: 0.06
Nodes (34): required, close, dii_pct, fii_pct, financial_from, financial_to, fixing, geography (+26 more)

### Community 99 - "et"
Cohesion: 0.50
Nodes (4): research_as_of, format, pattern, type

### Community 101 - "definitions"
Cohesion: 0.08
Nodes (33): additionalProperties, properties, type, additionalProperties, properties, type, minLength, type (+25 more)

### Community 102 - "definitions"
Cohesion: 0.08
Nodes (33): additionalProperties, properties, type, additionalProperties, properties, type, minLength, type (+25 more)

### Community 103 - "nt"
Cohesion: 0.10
Nodes (24): additionalProperties, required, type, asset, market, adjustment, category, contract (+16 more)

### Community 105 - "required"
Cohesion: 0.10
Nodes (24): additionalProperties, required, type, asset, market, adjustment, category, contract (+16 more)

### Community 106 - "he"
Cohesion: 0.25
Nodes (9): Horizon, evaluate_forecast_outcome(), historical_return_baseline(), Any, Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome., resolve_target_date() (+1 more)

### Community 107 - "kpi"
Cohesion: 0.10
Nodes (22): minLength, type, kpi, context, label, value, additionalProperties, properties (+14 more)

### Community 108 - "properties"
Cohesion: 0.09
Nodes (22): additionalProperties, properties, required, type, contract_spec, format, pattern, type (+14 more)

### Community 112 - "kpi"
Cohesion: 0.10
Nodes (22): minLength, type, kpi, context, label, value, additionalProperties, properties (+14 more)

### Community 113 - "properties"
Cohesion: 0.09
Nodes (22): minLength, type, properties, minLength, pattern, type, minLength, minLength (+14 more)

### Community 114 - "story_view_model.py"
Cohesion: 0.12
Nodes (20): analysis_detail(), build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words() (+12 more)

### Community 115 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 116 - "items"
Cohesion: 0.14
Nodes (18): high, low, open, additionalProperties, dependencies, minLength, pattern, type (+10 more)

### Community 117 - "required"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 118 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 119 - "properties"
Cohesion: 0.09
Nodes (22): additionalProperties, properties, required, type, contract_spec, format, pattern, type (+14 more)

### Community 120 - "properties"
Cohesion: 0.12
Nodes (16): anyOf, source, date, publisher, title, url, minLength, type (+8 more)

### Community 121 - "properties"
Cohesion: 0.12
Nodes (16): minLength, type, properties, minLength, type, answer, lesson, question (+8 more)

### Community 122 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 123 - "required"
Cohesion: 0.14
Nodes (14): additionalProperties, required, type, chapter, answer, blocks, date, id (+6 more)

### Community 124 - "properties"
Cohesion: 0.15
Nodes (13): $ref, anyOf, properties, asset, financials_through, reporting_basis, research_as_of, schema_version (+5 more)

### Community 125 - "$ref"
Cohesion: 0.15
Nodes (13): items, minItems, type, $ref, items, minItems, type, chapters (+5 more)

### Community 126 - "properties"
Cohesion: 0.15
Nodes (13): $ref, anyOf, properties, asset, financials_through, reporting_basis, research_as_of, schema_version (+5 more)

### Community 127 - "$ref"
Cohesion: 0.15
Nodes (13): items, minItems, type, $ref, items, minItems, type, chapters (+5 more)

### Community 128 - "blocks"
Cohesion: 0.50
Nodes (4): items, minItems, type, blocks

### Community 129 - "required"
Cohesion: 0.18
Nodes (11): asset, chapters, datasets, financials_through, hook, kpis, reporting_basis, research_as_of (+3 more)

### Community 130 - "required"
Cohesion: 0.18
Nodes (11): asset, chapters, datasets, financials_through, hook, kpis, reporting_basis, research_as_of (+3 more)

### Community 131 - "enum"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 132 - "enum"
Cohesion: 0.16
Nodes (19): build_daily_briefing(), _clean_assessment(), _clean_text(), _none(), Assemble, validate and resume a news-impact briefing., keyword_pattern(), market_items(), match_assets() (+11 more)

### Community 133 - "refs"
Cohesion: 0.54
Nodes (8): required, required, required, basis, refs, rows, required, required

### Community 134 - "refs"
Cohesion: 0.54
Nodes (8): required, required, required, basis, refs, rows, required, required

### Community 135 - "story-v2.schema.json"
Cohesion: 0.29
Nodes (6): additionalProperties, allOf, description, $schema, title, type

### Community 136 - "story-v2.schema.json"
Cohesion: 0.29
Nodes (6): additionalProperties, allOf, description, $schema, title, type

### Community 137 - "dependencies"
Cohesion: 0.16
Nodes (16): high, low, open, additionalProperties, dependencies, pattern, type, high (+8 more)

### Community 138 - ".Hu"
Cohesion: 0.08
Nodes (32): required, additionalProperties, required, type, contract_spec, adjustment, category, context (+24 more)

### Community 139 - ".Ot"
Cohesion: 0.07
Nodes (8): bn, c(), gn, ji, Pe(), qi(), R(), T()

### Community 140 - "datasets"
Cohesion: 0.09
Nodes (27): additionalProperties, required, type, required, asset, adjustment, category, contract (+19 more)

### Community 141 - "blocks"
Cohesion: 0.67
Nodes (3): minLength, type, hook

### Community 143 - "hook"
Cohesion: 0.67
Nodes (3): minLength, type, hook

### Community 144 - "GeminiError"
Cohesion: 0.16
Nodes (11): Exception, httpx, BriefingConfig, _number(), Configuration for the independently run news engine., A key is usable only as printable ASCII; anything else cannot go in an HTTP head, usable_key(), GeminiError (+3 more)

### Community 145 - "properties"
Cohesion: 0.09
Nodes (23): minLength, type, properties, maxLength, minLength, pattern, type, minLength (+15 more)

### Community 146 - "label"
Cohesion: 0.14
Nodes (14): minLength, type, kpi, additionalProperties, properties, type, additionalProperties, properties (+6 more)

### Community 147 - "properties"
Cohesion: 0.09
Nodes (23): minLength, type, properties, maxLength, minLength, pattern, type, minLength (+15 more)

### Community 148 - "label"
Cohesion: 0.10
Nodes (23): minLength, type, kpi, context, label, value, additionalProperties, properties (+15 more)

### Community 149 - "properties"
Cohesion: 0.12
Nodes (17): additionalProperties, properties, type, contract_spec, format, pattern, type, exclusiveMinimum (+9 more)

### Community 150 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 151 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 153 - ".Ia"
Cohesion: 0.08
Nodes (7): ci(), ei, gi(), he(), mi, Vt(), yt

### Community 154 - "definitions"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 155 - "properties"
Cohesion: 0.12
Nodes (17): properties, pattern, type, format, pattern, type, exclusiveMinimum, type (+9 more)

### Community 156 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 157 - "TestIpoStory"
Cohesion: 0.42
Nodes (3): _make_ipo_v1(), TestIpoStory, _validate()

### Community 158 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 159 - "definitions"
Cohesion: 0.13
Nodes (15): additionalProperties, type, oneOf, definitions, asset, block, market, price_feed (+7 more)

### Community 160 - "save_imported_story"
Cohesion: 0.33
Nodes (6): delete_imported_story(), ensure_imported_stories_schema(), Upgrade existing SQLite imported_stock_stories tables with typed columns., Persist or update an imported stock/commodity story atomically., Delete an imported story by asset_id., save_imported_story()

### Community 161 - "daily_briefing.py"
Cohesion: 0.50
Nodes (4): research_as_of, format, pattern, type

### Community 162 - "tracking"
Cohesion: 0.13
Nodes (15): tracking, news_keywords, price_feed, maxItems, minItems, type, uniqueItems, anyOf (+7 more)

### Community 163 - "Phase 05 · Briefing engine (`stock_analysis/news/`)"
Cohesion: 0.13
Nodes (15): Acceptance, `briefing.py`, Compliance and safety, `config.py`, `feeds.py`, `gemini_client.py`, Goal, `matching.py` (+7 more)

### Community 165 - "properties"
Cohesion: 0.14
Nodes (14): $ref, anyOf, minLength, type, properties, asset, financials_through, hook (+6 more)

### Community 166 - "properties"
Cohesion: 0.14
Nodes (14): $ref, anyOf, minLength, type, properties, asset, financials_through, hook (+6 more)

### Community 167 - "$ref"
Cohesion: 0.15
Nodes (13): items, minItems, type, items, minItems, type, $ref, blocks (+5 more)

### Community 168 - "$ref"
Cohesion: 0.15
Nodes (13): items, minItems, type, items, minItems, type, $ref, blocks (+5 more)

### Community 169 - "Phase 01 · Schema v2.1 (validator and normaliser)"
Cohesion: 0.15
Nodes (12): 1. Constants and root keys (`story_v2.py`), 2. `_validate_block` gains a keyword-only `chapter_ids`, 3. `_validate_tracking(tracking, asset)`, 4. Normaliser, 5. Reference schema copy, Acceptance, Contract, Files (+4 more)

### Community 170 - "BriefingTests"
Cohesion: 0.35
Nodes (3): assessment(), generate(), BriefingTests

### Community 171 - "required"
Cohesion: 0.18
Nodes (11): asset, chapters, datasets, financials_through, hook, kpis, reporting_basis, research_as_of (+3 more)

### Community 172 - "required"
Cohesion: 0.18
Nodes (11): asset, chapters, datasets, financials_through, hook, kpis, reporting_basis, research_as_of (+3 more)

### Community 173 - "Phase 02 · Daily price feed for imported stories"
Cohesion: 0.18
Nodes (11): Acceptance, Feed resolution (`analysis_market.py`), Files, Goal, Phase 02 · Daily price feed for imported stories, Repository, Routes (`analysis_routes.py`), Snapshot building (+3 more)

### Community 174 - "Phase 06 · Briefing in the portal"
Cohesion: 0.18
Nodes (11): Acceptance, Adapter (`portal/backend/daily_briefing.py`), `.env.example`, Files, Goal, Phase 06 · Briefing in the portal, Routes (`analysis_routes.py`), Schedules (GitHub Actions) (+3 more)

### Community 175 - "enum"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 176 - "enum"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 177 - "Phase 03 · Renderer parity for v2 stories"
Cohesion: 0.20
Nodes (10): Acceptance, Adapter outline (`story_view_model.py`), Chapter to component map, Files, Goal, Phase 03 · Renderer parity for v2 stories, Preview shows the real page, Template changes (`story.html`) (+2 more)

### Community 178 - "Phase 04 · Nifty 50 and Bank Nifty cards"
Cohesion: 0.20
Nodes (10): Acceptance, `analysis_market.py`, Files, Goal, Phase 04 · Nifty 50 and Bank Nifty cards, `prices.py`, Route changes, Template (`index.html`) (+2 more)

### Community 179 - "Story parity and daily news briefing"
Cohesion: 0.20
Nodes (10): Commands, Definition of done, Environment variables (phases 05–06), Files touched, Findings, Key decisions, Rules that apply to every phase, Schema v2 (+2 more)

### Community 180 - "Phase 07 · QA and rollout"
Cohesion: 0.22
Nodes (8): Automated checks (each phase, then all together), Documentation updates, Phase 07 · QA and rollout, Regression: curated stories must not change, Report back (for each phase), Rollback, Rollout order (after a separate request to deploy), Visual check

### Community 181 - "story-v2.1.schema.json"
Cohesion: 0.29
Nodes (6): additionalProperties, allOf, description, $schema, title, type

### Community 182 - "dependencies"
Cohesion: 0.43
Nodes (7): high, low, open, dependencies, high, low, open

### Community 183 - "Research stories from Gemini"
Cohesion: 0.29
Nodes (6): Code and data map, Intended workflow, Issues and decisions, Prompt inventory, Research stories from Gemini, Verification

### Community 184 - "story-v2.1.schema.json"
Cohesion: 0.29
Nodes (6): additionalProperties, allOf, description, $schema, title, type

### Community 185 - "dependencies"
Cohesion: 0.43
Nodes (7): high, low, open, dependencies, high, low, open

### Community 186 - "TestStoryV21"
Cohesion: 0.24
Nodes (5): equity_v21(), silver_v21(), TestStoryV21, _validate(), _make_equity_v2()

### Community 189 - "blocks"
Cohesion: 0.50
Nodes (4): items, minItems, type, blocks

### Community 192 - "ti"
Cohesion: 0.10
Nodes (4): b(), S(), si, ti

### Community 193 - ".od"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 195 - "kpis"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 201 - "format_ist"
Cohesion: 0.12
Nodes (4): openTerm(), post(), k, us()

### Community 202 - "chapters"
Cohesion: 0.23
Nodes (13): api_daily_briefing(), asset_contexts(), briefing_config(), _briefing_diff_and_sources(), index_contexts(), _price(), Portal persistence and explicit input adapter for the independent news engine., run_daily_briefing() (+5 more)

## Knowledge Gaps
- **1198 isolated node(s):** `$schema`, `title`, `description`, `type`, `additionalProperties` (+1193 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `sn()` connect `.Ou` to `c`, `lightweight-charts.js`, `.i_`, `yi`, `__init__.py`, `ResearchRequest`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Why does `ie` connect `f` to `.Ia`, `lightweight-charts.js`, `ht`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Why does `se()` connect `ht` to `.Ia`, `lightweight-charts.js`, `yn`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Path` and `secure_response()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `$schema`, `title`, `description` to the rest of the system?**
  _1198 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `he` be split into smaller, more focused modules?**
  _Cohesion score 0.050241545893719805 - nodes in this community are weakly interconnected._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.10609756097560975 - nodes in this community are weakly interconnected._