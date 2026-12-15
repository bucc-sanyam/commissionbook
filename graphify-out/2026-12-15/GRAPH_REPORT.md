# Graph Report - Commission  (2026-12-15)

## Corpus Check
- 160 files · ~434,099 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4327 nodes · 8922 edges · 204 communities (169 shown, 35 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 199 edges (avg confidence: 0.69)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `399c5a96`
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
- StoryParityRenderTests
- .Ii
- at
- mn
- fundamentals.py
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
- database.py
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
- upload.js
- os
- .Ot
- gn
- analysis_market.py
- format_ist
- .Fi
- .Su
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
- price_feed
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
- gn
- story-v2.schema.json
- story-v2.schema.json
- dependencies
- .Hu
- .Ot
- datasets
- blocks
- ResearchStoryTests
- hook
- gs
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
- _make_commodity_v2
- properties
- definitions
- on
- daily_briefing.py
- tracking
- Phase 05 · Briefing engine (`stock_analysis/news/`)
- DailyBriefingTests
- properties
- properties
- $ref
- $ref
- Phase 01 · Schema v2.1 (validator and normaliser)
- AdminSignalsTests
- required
- required
- Phase 02 · Daily price feed for imported stories
- Phase 06 · Briefing in the portal
- enum
- ResearchRequest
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
- lt
- analysis-story.js
- datasets
- required
- ti
- kpis
- main
- refs
- ResearchRequest
- AccessTests
- story-v2.schema.json
- kt
- ti
- research_as_of
- blocks
- _make_commodity_v2

## God Nodes (most connected - your core abstractions)
1. `get_db()` - 108 edges
2. `ki` - 81 edges
3. `create_app()` - 73 edges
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
- `collect_briefing_inputs()` --indirect_call--> `discover_gdelt()`  [INFERRED]
  portal/backend/daily_briefing.py → stock_analysis/news/feeds.py
- `_build_news()` --indirect_call--> `GeminiError`  [INFERRED]
  portal/backend/research_refresh.py → stock_analysis/news/gemini_client.py
- `run_admin_signals()` --references--> `BriefingConfig`  [EXTRACTED]
  portal/backend/admin_signals.py → stock_analysis/news/config.py

## Import Cycles
- None detected.

## Communities (204 total, 35 thin omitted)

### Community 0 - "he"
Cohesion: 0.06
Nodes (37): minLength, type, properties, minLength, type, anyOf, pattern, type (+29 more)

### Community 2 - "pn"
Cohesion: 0.08
Nodes (4): d(), on, pn, ys()

### Community 3 - "zi"
Cohesion: 0.06
Nodes (41): minLength, type, properties, minLength, type, anyOf, enum, type (+33 more)

### Community 4 - "zi"
Cohesion: 0.22
Nodes (7): bs(), gs(), hs(), ms(), ps, rs(), ws()

### Community 5 - "create_app"
Cohesion: 0.05
Nodes (37): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+29 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.06
Nodes (8): renderChartAndTable(), themeColors(), Cn, cs(), ds(), ii, Ts(), xs()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (45): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+37 more)

### Community 8 - "oi"
Cohesion: 0.20
Nodes (9): 1. High-Level Architecture, 2. Core Modules & Every Function, A. `stock_analysis/contracts.py`, B. `stock_analysis/persistence.py` — `AnalysisStore`, C. `stock_analysis/graph.py` — `run_initial_research`, D. `stock_analysis/observability.py` — `record_stage_trace`, E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`, F. `stock_analysis/cli.py` (+1 more)

### Community 10 - "lightweight-charts.js"
Cohesion: 0.04
Nodes (22): ae(), bi(), bt(), di(), E, ee(), ei, fi() (+14 more)

### Community 12 - "ds"
Cohesion: 0.07
Nodes (5): openTerm(), post(), jn(), k, Ns

### Community 13 - "ValidationError"
Cohesion: 0.10
Nodes (35): hashlib, init_local(), _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info() (+27 more)

### Community 14 - "se"
Cohesion: 0.06
Nodes (55): HTMLParser, itsdangerous, api_research_chat(), _add_block_evidence(), _add_chapter_evidence(), _add_curated_evidence(), _add_metric_evidence(), _add_v2_supplemental_evidence() (+47 more)

### Community 15 - "te"
Cohesion: 0.19
Nodes (4): synthetic_candles(), _hero_data(), Publish the Silver v2.1 fixture through /analysis/import with patched candles., StoryParityFeedTests

### Community 16 - "prices.py"
Cohesion: 0.08
Nodes (35): functools, _candles_from_result(), _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_index_chart(), fetch_stock_candles(), fetch_stock_quote() (+27 more)

### Community 17 - "database.py"
Cohesion: 0.05
Nodes (81): click, defusedxml_common, openpyxl, openpyxl_cell_cell, openpyxl_styles, openpyxl_utils_exceptions, get_db(), invalidate_prices_cache() (+73 more)

### Community 18 - "u"
Cohesion: 0.08
Nodes (3): Ce(), ke(), te()

### Community 19 - "ht"
Cohesion: 0.12
Nodes (4): Asset, Any, ResearchRequest, TestContractsAndFixtures

### Community 20 - "yi"
Cohesion: 0.05
Nodes (4): ct, si, y(), yi()

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 22 - "TestAnalysisPortal"
Cohesion: 0.15
Nodes (28): _attach_run_timeline(), _best_snapshot(), build_signal_contexts(), build_signals_dashboard(), _clean_text(), _coerce_ipo_binary_action(), evaluate_signal_row(), evaluate_single_admin_signal() (+20 more)

### Community 23 - "analysis_routes.py"
Cohesion: 0.06
Nodes (5): fs(), ks, ls(), q(), ri

### Community 24 - "u"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 25 - ".Ot"
Cohesion: 0.20
Nodes (13): adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX, Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split). (+5 more)

### Community 26 - "ResearchStoryTests"
Cohesion: 0.09
Nodes (16): build_index_snapshot(), _intraday_quote(), _pct(), Return a same-day intraday level (measured against the last complete close), or, Build the compact index card payload from one fetch_index_chart result., BuildIndexSnapshotTests, FetchIndexChartTests, index_candles() (+8 more)

### Community 27 - ".l"
Cohesion: 0.07
Nodes (35): admin_signals_view(), analysis_glossary(), api_calculate_term(), api_check_concept(), api_get_glossary(), api_refresh_health(), api_refresh_run(), api_save_learning_progress() (+27 more)

### Community 28 - "j"
Cohesion: 0.08
Nodes (30): logging, Protocol, Admin-operated CLI for initial research, resume, and publication., AnalysisConfig, Configuration for stock_analysis workflows, budgets, and publication defaults., Evidence, Quote, Typed data contracts and validation shared at the stock_analysis boundary. (+22 more)

### Community 29 - "on"
Cohesion: 0.17
Nodes (27): build_imported_story_view_model(), build_ipo_summary(), _build_market_from_v2(), build_summary_payload(), _complete_annual_rows(), _demand_from_balances(), _events_from_timeline(), _fmt_comma() (+19 more)

### Community 30 - "ks"
Cohesion: 0.05
Nodes (39): additionalProperties, properties, items, minItems, type, close, dii_pct, fii_pct (+31 more)

### Community 31 - ".Ab"
Cohesion: 0.18
Nodes (12): Horizon, Forecast, _make_forecasts(), evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse (+4 more)

### Community 33 - "c"
Cohesion: 0.07
Nodes (34): minLength, type, properties, minLength, type, anyOf, pattern, type (+26 more)

### Community 34 - "push.py"
Cohesion: 0.23
Nodes (27): ValueError, Raised when pasted Markdown fails validation, with line/chapter context., StoryImportError, _is_finite_number(), _is_safe_http_url(), looks_like_json_candidate(), _normalize_source_url(), _normalize_verdict_items() (+19 more)

### Community 35 - "yn"
Cohesion: 0.12
Nodes (7): gi(), he(), mi, nn(), Vt(), wn(), Zs()

### Community 36 - "et"
Cohesion: 0.06
Nodes (28): ge(), O(), se(), xe, addRow(), authorization(), checkRow(), commitSubmission() (+20 more)

### Community 37 - "ki"
Cohesion: 0.30
Nodes (3): safe_path(), StorageUnavailable, SupabaseStorage

### Community 39 - ".ko"
Cohesion: 0.08
Nodes (16): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., flask, hmac, Path, configure_app(), csrf_token(), has_cron_credential(), local_setup_allowed() (+8 more)

### Community 41 - ".Jp"
Cohesion: 0.14
Nodes (13): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+5 more)

### Community 42 - "Appendix B: Research stories code"
Cohesion: 0.08
Nodes (24): Appendix B: Research stories code, B1. Technical indicators and readings, B2. Fundamentals story, B3. Glossary additions, B4a. Tests: calculations, B4b. Tests: glossary, B5. Story content, B6a. Local schema (+16 more)

### Community 43 - "build_technical_snapshot"
Cohesion: 0.16
Nodes (17): math, statistics, atr_series(), build_technical_snapshot(), _human(), max_drawdown(), _money(), _pct() (+9 more)

### Community 45 - "ji"
Cohesion: 0.10
Nodes (5): at, In, Pe(), xn(), Zn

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
Cohesion: 0.08
Nodes (6): be(), ft(), gt, It, tt, zt

### Community 52 - "AnalysisStore"
Cohesion: 0.08
Nodes (38): additionalProperties, properties, required, type, additionalProperties, properties, required, type (+30 more)

### Community 53 - ".Fc"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

### Community 55 - "bn"
Cohesion: 0.08
Nodes (5): et, ie, ne(), nt, yt

### Community 56 - "__init__.py"
Cohesion: 0.14
Nodes (13): Exception, httpx, Refresh admin-only Gemini buy/sell calls when market refresh runs without blocki, _refresh_admin_signals_quietly(), BriefingConfig, _number(), Configuration for the independently run news engine., A key is usable only as printable ASCII; anything else cannot go in an HTTP head (+5 more)

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 60 - "StoryParityRenderTests"
Cohesion: 0.17
Nodes (5): _full_equity_v21(), _full_silver_v21(), Complete equity v2.1: 5 annual rows, 3 peers, 4 ownership quarters, a full     b, Silver v2.1 extended with a chartable 4-row balances group (same period, group a, StoryParityRenderTests

### Community 61 - ".Ii"
Cohesion: 0.14
Nodes (17): concurrent_futures, clean_text(), collect_news(), discover_gdelt(), fetch_feed(), _fetch_google_news_phrase(), google_topic_title(), parse_feed() (+9 more)

### Community 62 - "at"
Cohesion: 0.05
Nodes (40): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+32 more)

### Community 63 - "mn"
Cohesion: 0.40
Nodes (5): format_ist(), get_trade_edit_history(), parse_utc_datetime(), Parse any datetime, string, or timestamp into a timezone-aware UTC datetime., Format UTC timestamp to IST in various formats:     - chip: '09:20 AM' if today,

### Community 64 - "fundamentals.py"
Cohesion: 0.12
Nodes (20): analysis_detail(), build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words() (+12 more)

### Community 65 - "contracts.py"
Cohesion: 0.13
Nodes (15): additionalProperties, type, oneOf, definitions, asset, block, market, price_feed (+7 more)

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "analysis_repository.py"
Cohesion: 0.10
Nodes (46): approve_all_pending_updates(), approve_pending_update(), count_pending_updates(), create_research_request(), decide_research_request(), discard_all_pending_updates(), discard_pending_update(), get_admin_signals() (+38 more)

### Community 71 - ".Bn"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 72 - "yt"
Cohesion: 0.10
Nodes (19): ACT I — THE BUSINESS, ACT II — THE NUMBERS, ACT III — THE MARKET, ACT IV — THE VERDICT, Bharat Rasayan Limited, Chapter 10: Both Sides, Scenarios & Watchlist, Chapter 11: Key Takeaways & Concept to Master, Chapter 12: Illustrative 1-Month Volatility Outlook (+11 more)

### Community 73 - ".O_"
Cohesion: 0.07
Nodes (34): minLength, type, properties, minLength, type, anyOf, pattern, type (+26 more)

### Community 74 - "gt"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Commission Book — Project Summary, Commission Rules (+3 more)

### Community 75 - "database.py"
Cohesion: 0.14
Nodes (11): decimal, close_db(), complete_request(), Database, install_database(), _params(), Result, _row() (+3 more)

### Community 78 - "Appendix A: Dark theme code"
Cohesion: 0.17
Nodes (11): A1. Colour bridge codemod (`/tmp/dark_bridge_codemod.py`), A2. Dark stylesheet, A3. Finalise `style.css` (`/tmp/style_finalize.py`), A4. Theme controller, A5. Chart patch (`/tmp/chart_patch.py`), A6. `base.html`, A7. `settings.html`, A8. `web.py` (+3 more)

### Community 84 - "vn"
Cohesion: 0.05
Nodes (39): additionalProperties, required, close, dii_pct, fii_pct, financial_from, financial_to, fixing (+31 more)

### Community 85 - "ft"
Cohesion: 0.06
Nodes (34): required, close, dii_pct, fii_pct, financial_from, financial_to, fixing, geography (+26 more)

### Community 86 - "Appendix C: Quality assurance"
Cohesion: 0.25
Nodes (7): Appendix C: Quality assurance, C1. Sample data, C1a. `qa_seed.py` (save as `/tmp/qa_seed.py`), C2. Two servers for comparison, C3. Dark audit (`/tmp/qa_dark_audit.py`), C4. Light-mode equivalence (`/tmp/qa_light_equivalence.py`), C5. Manual checklist (390 px phone and 1440 px desktop)

### Community 87 - "upload.js"
Cohesion: 0.08
Nodes (6): H, j, L, qt, xi, yn

### Community 89 - "os"
Cohesion: 0.17
Nodes (21): datetime, io, json, os, pathlib, Tests for the admin-only Gemini buy/sell Call Tracker and accuracy audit., Tests for Phase 2 & 3: Analysis routes, permissions, isolation, and learning., Daily briefing integration and access checks, without network access. (+13 more)

### Community 90 - ".Ot"
Cohesion: 0.05
Nodes (24): alpha(), barChart(), baseOptions(), colors(), cssVar(), drawAll(), drawFundamentals(), drawOutlook() (+16 more)

### Community 91 - "gn"
Cohesion: 0.13
Nodes (15): tracking, news_keywords, price_feed, maxItems, minItems, type, uniqueItems, anyOf (+7 more)

### Community 92 - "analysis_market.py"
Cohesion: 0.11
Nodes (38): build_feed_snapshot(), build_market_diff(), _build_monthly_hero_series(), _complete_sessions(), derive_feed_symbol(), equity_session(), expected_completed_session(), _fmt_snap_close() (+30 more)

### Community 93 - "format_ist"
Cohesion: 0.18
Nodes (3): bn, T(), ut

### Community 94 - ".Fi"
Cohesion: 0.06
Nodes (33): required, close, dii_pct, fii_pct, financial_from, financial_to, fixing, geography (+25 more)

### Community 96 - "theme.js"
Cohesion: 0.50
Nodes (7): apply(), preference(), resolved(), setPreference(), syncControls(), theme(), writeCookie()

### Community 97 - ".key"
Cohesion: 0.15
Nodes (16): build_imported_story_charts_and_forecasts(), _is_safe_url(), make_asset_id(), make_identity_key(), normalize_stock_name(), _parse_pipe_table(), parse_stock_story_markdown(), Any (+8 more)

### Community 98 - "xe"
Cohesion: 0.06
Nodes (34): required, close, dii_pct, fii_pct, financial_from, financial_to, fixing, geography (+26 more)

### Community 101 - "definitions"
Cohesion: 0.08
Nodes (33): additionalProperties, properties, type, additionalProperties, properties, type, minLength, type (+25 more)

### Community 102 - "definitions"
Cohesion: 0.08
Nodes (33): additionalProperties, properties, type, additionalProperties, properties, type, minLength, type (+25 more)

### Community 103 - "nt"
Cohesion: 0.10
Nodes (24): additionalProperties, required, type, asset, market, adjustment, category, contract (+16 more)

### Community 104 - "upload.js"
Cohesion: 0.44
Nodes (7): _header(), _ist(), _item(), Inline prompts and response schemas are included in serverless bundles., Render a UTC timestamp in IST so the model states Indian dates correctly., render_assets_input(), render_market_input()

### Community 105 - "required"
Cohesion: 0.10
Nodes (24): additionalProperties, required, type, asset, market, adjustment, category, contract (+16 more)

### Community 106 - "he"
Cohesion: 0.43
Nodes (5): drawDonut(), drawEarnings(), monthLabel(), svgElement(), qs()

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

### Community 114 - "price_feed"
Cohesion: 0.13
Nodes (15): additionalProperties, type, oneOf, definitions, asset, block, market, price_feed (+7 more)

### Community 115 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 116 - "items"
Cohesion: 0.16
Nodes (16): high, low, open, additionalProperties, dependencies, pattern, type, high (+8 more)

### Community 117 - "required"
Cohesion: 0.14
Nodes (14): additionalProperties, required, type, chapter, answer, blocks, date, id (+6 more)

### Community 118 - "properties"
Cohesion: 0.12
Nodes (16): anyOf, source, date, publisher, title, url, minLength, type (+8 more)

### Community 119 - "properties"
Cohesion: 0.09
Nodes (22): additionalProperties, properties, required, type, contract_spec, format, pattern, type (+14 more)

### Community 120 - "properties"
Cohesion: 0.12
Nodes (16): anyOf, source, date, publisher, title, url, minLength, type (+8 more)

### Community 121 - "properties"
Cohesion: 0.09
Nodes (22): minLength, type, properties, minLength, pattern, type, minLength, minLength (+14 more)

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
Nodes (13): items, minItems, type, $ref, items, minItems, type, blocks (+5 more)

### Community 128 - "blocks"
Cohesion: 0.21
Nodes (17): _build_news(), _now(), _price_candidate(), _publish(), Durable, private candidates for a combined market and news refresh., Report expected slots from the clock even if no worker started., _refresh_part(), resume() (+9 more)

### Community 129 - "required"
Cohesion: 0.18
Nodes (11): asset, chapters, datasets, financials_through, hook, kpis, reporting_basis, research_as_of (+3 more)

### Community 130 - "required"
Cohesion: 0.18
Nodes (11): asset, chapters, datasets, financials_through, hook, kpis, reporting_basis, research_as_of (+3 more)

### Community 132 - "enum"
Cohesion: 0.09
Nodes (37): build_daily_briefing(), _clean_assessment(), _clean_text(), _distinct_ids(), _none(), Assemble, validate and resume a news-impact briefing., _unique_rows(), _adds_context() (+29 more)

### Community 133 - "refs"
Cohesion: 0.54
Nodes (8): required, required, required, basis, refs, rows, required, required

### Community 135 - "story-v2.schema.json"
Cohesion: 0.29
Nodes (6): additionalProperties, allOf, description, $schema, title, type

### Community 136 - "story-v2.schema.json"
Cohesion: 0.22
Nodes (10): delete_imported_story(), delete_market_snapshot(), ensure_imported_stories_schema(), lock_research_publication(), Serialize publication changes without holding a lock during fetches., Upgrade existing SQLite imported_stock_stories tables with typed columns., Persist or update an imported stock/commodity story atomically., Delete an imported story by asset_id. (+2 more)

### Community 137 - "dependencies"
Cohesion: 0.16
Nodes (16): high, low, open, additionalProperties, dependencies, pattern, type, high (+8 more)

### Community 138 - ".Hu"
Cohesion: 0.11
Nodes (24): required, required, adjustment, category, contract, currency, effective_date, frequency (+16 more)

### Community 139 - ".Ot"
Cohesion: 0.40
Nodes (4): main(), Extract dated standard GOLD futures closes from an official UDiFF CSV., read_mcx_gold_bhavcopy(), TestCliTools

### Community 140 - "datasets"
Cohesion: 0.11
Nodes (24): required, required, adjustment, category, contract, currency, effective_date, frequency (+16 more)

### Community 141 - "blocks"
Cohesion: 0.29
Nodes (5): normalize_v2_story(), Normalize a validated v2 JSON document into the portal's internal story payload., _make_ipo_v1(), TestIpoStory, _validate()

### Community 143 - "hook"
Cohesion: 0.67
Nodes (3): minLength, type, hook

### Community 144 - "gs"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 145 - "properties"
Cohesion: 0.09
Nodes (23): minLength, type, properties, maxLength, minLength, pattern, type, minLength (+15 more)

### Community 146 - "label"
Cohesion: 0.10
Nodes (23): minLength, type, kpi, context, label, value, additionalProperties, properties (+15 more)

### Community 147 - "properties"
Cohesion: 0.09
Nodes (23): minLength, type, properties, maxLength, minLength, pattern, type, minLength (+15 more)

### Community 148 - "label"
Cohesion: 0.10
Nodes (23): minLength, type, kpi, context, label, value, additionalProperties, properties (+15 more)

### Community 149 - "properties"
Cohesion: 0.10
Nodes (20): additionalProperties, properties, type, pattern, type, contract_spec, format, pattern (+12 more)

### Community 150 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 151 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 152 - "ht"
Cohesion: 0.09
Nodes (5): A(), ht, kn, qn(), R()

### Community 155 - "properties"
Cohesion: 0.12
Nodes (17): additionalProperties, properties, type, contract_spec, format, pattern, type, exclusiveMinimum (+9 more)

### Community 156 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 157 - "_make_commodity_v2"
Cohesion: 0.26
Nodes (8): utc_now_iso(), Any, Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), AnalysisStore, Any, File-backed transactional store for runs, checkpoints, and published pointers., TestWorkflowAndUpdates

### Community 158 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 159 - "definitions"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 160 - "on"
Cohesion: 0.08
Nodes (9): G(), ki, ni, u(), un(), vs(), X(), z() (+1 more)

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
Nodes (13): items, minItems, type, items, minItems, type, $ref, items (+5 more)

### Community 168 - "$ref"
Cohesion: 0.15
Nodes (13): items, minItems, type, items, minItems, type, $ref, blocks (+5 more)

### Community 169 - "Phase 01 · Schema v2.1 (validator and normaliser)"
Cohesion: 0.15
Nodes (12): 1. Constants and root keys (`story_v2.py`), 2. `_validate_block` gains a keyword-only `chapter_ids`, 3. `_validate_tracking(tracking, asset)`, 4. Normaliser, 5. Reference schema copy, Acceptance, Contract, Files (+4 more)

### Community 170 - "AdminSignalsTests"
Cohesion: 0.08
Nodes (6): as(), b(), f(), os(), S(), us()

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

### Community 176 - "ResearchRequest"
Cohesion: 0.67
Nodes (3): minLength, type, hook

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
Nodes (6): equity_v21(), Tests for the additive v2.1 fields: tracking, event label/affects, scenario name, silver_v21(), TestStoryV21, _validate(), _make_equity_v2()

### Community 189 - "analysis-story.js"
Cohesion: 0.50
Nodes (4): sources, items, minItems, type

### Community 190 - "datasets"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 191 - "required"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 192 - "ti"
Cohesion: 0.17
Nodes (4): ai(), Hi(), li(), oi

### Community 193 - "kpis"
Cohesion: 0.11
Nodes (40): analysis_briefing(), analysis_index(), api_daily_briefing(), _add_run(), archive_page(), _boundary(), briefing_events(), briefing_view() (+32 more)

### Community 194 - "main"
Cohesion: 0.50
Nodes (4): items, minItems, type, chapters

### Community 195 - "refs"
Cohesion: 0.54
Nodes (8): required, required, required, basis, refs, rows, required, required

### Community 196 - "ResearchRequest"
Cohesion: 0.29
Nodes (4): assessment(), generate(), assessment(), BriefingTests

### Community 197 - "AccessTests"
Cohesion: 0.54
Nodes (7): appendTurn(), ask(), renderTable(), setBusy(), showAnswer(), stopRequest(), textElement()

### Community 198 - "story-v2.schema.json"
Cohesion: 0.29
Nodes (6): additionalProperties, allOf, description, $schema, title, type

### Community 203 - "research_as_of"
Cohesion: 0.50
Nodes (4): research_as_of, format, pattern, type

### Community 204 - "blocks"
Cohesion: 0.50
Nodes (4): items, minItems, type, blocks

## Knowledge Gaps
- **1198 isolated node(s):** `$schema`, `title`, `description`, `type`, `additionalProperties` (+1193 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **35 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_db()` connect `database.py` to `blocks`, `trade_parser.py`, `story-v2.schema.json`, `ValidationError`, `se`, `ResearchStoryTests`, `prices.py`, `te`, `TestAnalysisPortal`, `.Ia`, `.l`, `DailyBriefingTests`, `.ko`, `N`, `.ju`, `StoryParityRenderTests`, `kpis`, `analysis_repository.py`, `.br`, `database.py`, `os`, `et`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Why does `ki` connect `on` to `pn`, `zi`, `lightweight-charts.js`, `ps`, `lightweight-charts.js`, `an`, `ds`, `u`, `yi`, `analysis_routes.py`, `ht`, `et`, `c`, `AdminSignalsTests`, `ji`, `bn`, `ti`, `kt`, `upload.js`, `.Ot`, `format_ist`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Why does `ye` connect `.qt` to `et`, `c`, `lightweight-charts.js`, `ds`, `.Fi`, `.Ou`, `.Ot`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Path` and `secure_response()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `$schema`, `title`, `description` to the rest of the system?**
  _1198 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `he` be split into smaller, more focused modules?**
  _Cohesion score 0.06456456456456457 - nodes in this community are weakly interconnected._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.07764876632801161 - nodes in this community are weakly interconnected._