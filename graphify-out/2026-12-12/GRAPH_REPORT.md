# Graph Report - Commission  (2026-12-12)

## Corpus Check
- 145 files · ~411,812 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4109 nodes · 8135 edges · 201 communities (169 shown, 32 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 187 edges (avg confidence: 0.68)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d0381854`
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
- base.py
- os
- .Ot
- gn
- analysis_market.py
- format_ist
- .Fi
- datetime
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
- refs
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
- parseSource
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
- we
- blocks
- dashboard.js
- definitions
- ti
- kpis
- datasets
- kpis
- kpis
- AccessTests
- renderChartAndTable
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

## Communities (201 total, 32 thin omitted)

### Community 0 - "he"
Cohesion: 0.06
Nodes (37): minLength, type, properties, minLength, type, anyOf, enum, close (+29 more)

### Community 1 - "web.py"
Cohesion: 0.13
Nodes (3): Path, ThemeTests, top_level_parts()

### Community 3 - "zi"
Cohesion: 0.06
Nodes (37): minLength, type, properties, minLength, type, anyOf, enum, close (+29 more)

### Community 4 - "zi"
Cohesion: 0.21
Nodes (7): bs(), hs(), ms(), ps, rs(), vs(), ws()

### Community 5 - "create_app"
Cohesion: 0.05
Nodes (37): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+29 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.09
Nodes (3): cs(), ds(), Ts()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (45): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+37 more)

### Community 8 - "oi"
Cohesion: 0.20
Nodes (9): 1. High-Level Architecture, 2. Core Modules & Every Function, A. `stock_analysis/contracts.py`, B. `stock_analysis/persistence.py` — `AnalysisStore`, C. `stock_analysis/graph.py` — `run_initial_research`, D. `stock_analysis/observability.py` — `record_stage_trace`, E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`, F. `stock_analysis/cli.py` (+1 more)

### Community 10 - "lightweight-charts.js"
Cohesion: 0.04
Nodes (25): ae(), bi(), bt(), di(), dt, E, ee(), fi() (+17 more)

### Community 12 - "ds"
Cohesion: 0.07
Nodes (5): openTerm(), post(), jn(), k, Ns

### Community 13 - "ValidationError"
Cohesion: 0.11
Nodes (29): hashlib, init_local(), get_storage(), LocalStorage, safe_path(), StorageUnavailable, SupabaseStorage, validate_image() (+21 more)

### Community 14 - "se"
Cohesion: 0.15
Nodes (17): analysis_detail(), api_calculate_term(), api_check_concept(), GlossaryEntry, LearningProgress, evaluate_calculator(), evaluate_concept_check(), get_glossary_entry() (+9 more)

### Community 15 - "te"
Cohesion: 0.16
Nodes (4): synthetic_candles(), _hero_data(), Publish the Silver v2.1 fixture through /analysis/import with patched candles., StoryParityFeedTests

### Community 16 - "prices.py"
Cohesion: 0.08
Nodes (32): _candles_from_result(), _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_index_chart(), fetch_stock_candles(), fetch_stock_quote(), format_ist_timestamp() (+24 more)

### Community 17 - "database.py"
Cohesion: 0.04
Nodes (85): click, defusedxml_common, itsdangerous, openpyxl, openpyxl_cell_cell, openpyxl_styles, openpyxl_utils_exceptions, client_access_enabled() (+77 more)

### Community 18 - "u"
Cohesion: 0.07
Nodes (5): Ce(), d(), ke(), te(), v()

### Community 19 - "ht"
Cohesion: 0.11
Nodes (3): ge(), O(), se()

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 22 - "TestAnalysisPortal"
Cohesion: 0.16
Nodes (23): _best_snapshot(), build_signal_contexts(), build_signals_dashboard(), _clean_text(), evaluate_signal_row(), evaluate_single_admin_signal(), _finite_pos(), _normalize_signal() (+15 more)

### Community 23 - "analysis_routes.py"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 24 - "u"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 25 - ".Ot"
Cohesion: 0.10
Nodes (5): ai(), ct, Hi(), li(), oi

### Community 26 - "ResearchStoryTests"
Cohesion: 0.09
Nodes (17): build_index_snapshot(), _intraday_quote(), _pct(), Return a same-day intraday level (measured against the last complete close), or, Build the compact index card payload from one fetch_index_chart result., BuildIndexSnapshotTests, FetchIndexChartTests, index_candles() (+9 more)

### Community 27 - ".l"
Cohesion: 0.18
Nodes (9): logging, _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), MarketTests (+1 more)

### Community 28 - "j"
Cohesion: 0.12
Nodes (12): Asset, Evidence, Forecast, Any, Quote, Typed data contracts and validation shared at the stock_analysis boundary., Report, Series (+4 more)

### Community 29 - "on"
Cohesion: 0.14
Nodes (32): edit_imported_story(), import_stock_analysis(), _render_v2_preview(), build_imported_story_view_model(), build_ipo_summary(), _build_market_from_v2(), build_summary_payload(), _complete_annual_rows() (+24 more)

### Community 30 - "ks"
Cohesion: 0.06
Nodes (33): properties, close, dii_pct, fii_pct, financial_from, financial_to, geography, group (+25 more)

### Community 31 - ".Ab"
Cohesion: 0.10
Nodes (22): functools, load_index_pulse(), _previous_weekday(), The most recent weekday strictly before `d`, as an ISO date., One card per index, in INDEX_FEEDS order. No network calls: reads stored snapsho, admin_signals_view(), analysis_briefing(), analysis_glossary() (+14 more)

### Community 33 - "c"
Cohesion: 0.07
Nodes (34): minLength, type, properties, minLength, type, anyOf, pattern, type (+26 more)

### Community 34 - "push.py"
Cohesion: 0.21
Nodes (29): _parse_import_submission(), Decode optional .json upload or textarea and dispatch to v2 JSON or v1/legacy Ma, ValueError, Raised when pasted Markdown fails validation, with line/chapter context., StoryImportError, _is_finite_number(), _is_safe_http_url(), looks_like_json_candidate() (+21 more)

### Community 35 - "yn"
Cohesion: 0.06
Nodes (17): alpha(), barChart(), baseOptions(), colors(), cssVar(), drawAll(), drawFundamentals(), drawOutlook() (+9 more)

### Community 38 - "c"
Cohesion: 0.08
Nodes (3): et, nt, yt

### Community 39 - ".ko"
Cohesion: 0.26
Nodes (8): ResearchRun, Any, Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), AnalysisStore, Any, File-backed transactional store for runs, checkpoints, and published pointers., TestWorkflowAndUpdates

### Community 41 - ".Jp"
Cohesion: 0.14
Nodes (13): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+5 more)

### Community 42 - "Appendix B: Research stories code"
Cohesion: 0.08
Nodes (24): Appendix B: Research stories code, B1. Technical indicators and readings, B2. Fundamentals story, B3. Glossary additions, B4a. Tests: calculations, B4b. Tests: glossary, B5. Story content, B6a. Local schema (+16 more)

### Community 43 - "build_technical_snapshot"
Cohesion: 0.14
Nodes (20): math, statistics, compute_rsi(), Reproducible financial ratios, technical indicators, corporate actions, and MCX, atr_series(), build_technical_snapshot(), _date(), _human() (+12 more)

### Community 44 - "SupabaseStorage"
Cohesion: 0.08
Nodes (4): Cn, I, ii, ks

### Community 45 - "ji"
Cohesion: 0.11
Nodes (4): at, In, xn(), Zn

### Community 46 - "z"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 47 - ".Hs"
Cohesion: 0.06
Nodes (34): properties, close, dii_pct, fii_pct, financial_from, financial_to, geography, group (+26 more)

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
Cohesion: 0.10
Nodes (6): en(), hn(), ln(), rn(), tn(), vn

### Community 52 - "AnalysisStore"
Cohesion: 0.08
Nodes (38): additionalProperties, properties, required, type, additionalProperties, properties, required, type (+30 more)

### Community 53 - ".Fc"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

### Community 55 - "bn"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 56 - "__init__.py"
Cohesion: 0.15
Nodes (12): Exception, httpx, BriefingConfig, _number(), Configuration for the independently run news engine., A key is usable only as printable ASCII; anything else cannot go in an HTTP head, usable_key(), GeminiError (+4 more)

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 60 - "StoryParityRenderTests"
Cohesion: 0.18
Nodes (5): _full_equity_v21(), _full_silver_v21(), Complete equity v2.1: 5 annual rows, 3 peers, 4 ownership quarters, a full     b, Silver v2.1 extended with a chartable 4-row balances group (same period, group a, StoryParityRenderTests

### Community 61 - ".Ii"
Cohesion: 0.15
Nodes (16): concurrent_futures, canonical_url(), clean_text(), collect_news(), discover_gdelt(), fetch_feed(), _fetch_google_news_phrase(), parse_feed() (+8 more)

### Community 62 - "at"
Cohesion: 0.06
Nodes (33): properties, close, dii_pct, fii_pct, financial_from, financial_to, geography, group (+25 more)

### Community 63 - "mn"
Cohesion: 0.04
Nodes (15): G(), j, ki, L, ni, qt, tt, u() (+7 more)

### Community 64 - "fundamentals.py"
Cohesion: 0.12
Nodes (17): build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), cagr(), _classify_position(), join_words(), _median_positive(), _pct_vs_median() (+9 more)

### Community 65 - "contracts.py"
Cohesion: 0.16
Nodes (12): AnalysisConfig, Configuration for stock_analysis workflows, budgets, and publication defaults., Time-bounded incremental update entry point for Vercel., Staged research workflow with durable checkpoints., Any, Langfuse observability wrapper with allowlisted metadata and graceful fallback., Record allowlisted stage metadata without ever failing the research run., record_stage_trace() (+4 more)

### Community 66 - "f"
Cohesion: 0.09
Nodes (4): ie, mn, N, ne()

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "analysis_repository.py"
Cohesion: 0.10
Nodes (52): approve_all_pending_updates(), approve_pending_update(), count_pending_updates(), create_research_request(), decide_research_request(), delete_imported_story(), delete_market_snapshot(), discard_all_pending_updates() (+44 more)

### Community 69 - ".br"
Cohesion: 0.09
Nodes (22): minLength, type, market, enum, type, close, daily, fixing (+14 more)

### Community 72 - "yt"
Cohesion: 0.10
Nodes (19): ACT I — THE BUSINESS, ACT II — THE NUMBERS, ACT III — THE MARKET, ACT IV — THE VERDICT, Bharat Rasayan Limited, Chapter 10: Both Sides, Scenarios & Watchlist, Chapter 11: Key Takeaways & Concept to Master, Chapter 12: Illustrative 1-Month Volatility Outlook (+11 more)

### Community 73 - ".O_"
Cohesion: 0.06
Nodes (34): additionalProperties, properties, type, minLength, type, anyOf, asset, enum (+26 more)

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
Cohesion: 0.06
Nodes (34): additionalProperties, required, dii_pct, fii_pct, financial_from, financial_to, geography, group (+26 more)

### Community 85 - "ft"
Cohesion: 0.06
Nodes (38): additionalProperties, pattern, required, type, dii_pct, fii_pct, financial_from, financial_to (+30 more)

### Community 86 - "Appendix C: Quality assurance"
Cohesion: 0.25
Nodes (7): Appendix C: Quality assurance, C1. Sample data, C1a. `qa_seed.py` (save as `/tmp/qa_seed.py`), C2. Two servers for comparison, C3. Dark audit (`/tmp/qa_dark_audit.py`), C4. Light-mode equivalence (`/tmp/qa_light_equivalence.py`), C5. Manual checklist (390 px phone and 1440 px desktop)

### Community 87 - "upload.js"
Cohesion: 0.20
Nodes (16): authorization(), commitSubmission(), csrfToken(), extractTrades(), goToStep(), handleFiles(), loadImage(), makeThumbnail() (+8 more)

### Community 88 - "base.py"
Cohesion: 0.27
Nodes (6): Protocol, FixtureProvider, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback., Provider adapters for stock_analysis.

### Community 89 - "os"
Cohesion: 0.10
Nodes (33): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., flask, hmac, io, json, os, pathlib, api_daily_briefing() (+25 more)

### Community 91 - "gn"
Cohesion: 0.12
Nodes (18): maxLength, minLength, pattern, type, items, maxItems, minItems, type (+10 more)

### Community 92 - "analysis_market.py"
Cohesion: 0.10
Nodes (33): build_feed_snapshot(), build_illustrative_outlook(), build_market_diff(), _build_monthly_hero_series(), _complete_sessions(), derive_feed_symbol(), _fmt_snap_close(), _ist_date() (+25 more)

### Community 93 - "format_ist"
Cohesion: 0.21
Nodes (11): adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), Any, Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split)., Select nearest eligible unexpired MCX contract using documented liquidity rule., Identify active contract and roll date for MCX GOLD rolling reference. (+3 more)

### Community 94 - ".Fi"
Cohesion: 0.06
Nodes (34): additionalProperties, required, dii_pct, fii_pct, financial_from, financial_to, geography, group (+26 more)

### Community 95 - "datetime"
Cohesion: 0.20
Nodes (10): datetime, main(), Admin-operated CLI for initial research, resume, and publication., Run or resume staged initial research in the admin environment., run_initial_research(), discover_news(), Keyless research inputs. News results are discovery links, not forecasts., Extract dated standard GOLD futures closes from an official UDiFF CSV. (+2 more)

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

### Community 104 - "upload.js"
Cohesion: 0.15
Nodes (3): be(), gt, It

### Community 105 - "required"
Cohesion: 0.11
Nodes (22): required, required, adjustment, category, contract, currency, effective_date, frequency (+14 more)

### Community 106 - "he"
Cohesion: 0.24
Nodes (10): Horizon, evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome. (+2 more)

### Community 107 - "kpi"
Cohesion: 0.10
Nodes (22): minLength, type, kpi, context, label, value, additionalProperties, properties (+14 more)

### Community 108 - "properties"
Cohesion: 0.10
Nodes (20): additionalProperties, properties, type, pattern, type, contract_spec, format, pattern (+12 more)

### Community 112 - "kpi"
Cohesion: 0.10
Nodes (22): minLength, type, kpi, context, label, value, additionalProperties, properties (+14 more)

### Community 113 - "properties"
Cohesion: 0.12
Nodes (16): minLength, type, properties, minLength, type, answer, lesson, question (+8 more)

### Community 114 - "price_feed"
Cohesion: 0.14
Nodes (14): price_feed, type, additionalProperties, allOf, description, properties, type, is_proxy (+6 more)

### Community 115 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 116 - "items"
Cohesion: 0.43
Nodes (7): high, low, open, dependencies, high, low, open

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
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 121 - "properties"
Cohesion: 0.10
Nodes (21): minLength, type, minItems, type, properties, minLength, minLength, type (+13 more)

### Community 122 - "properties"
Cohesion: 0.13
Nodes (15): $ref, $ref, $ref, $ref, properties, $ref, $ref, $ref (+7 more)

### Community 123 - "required"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 124 - "properties"
Cohesion: 0.12
Nodes (16): $ref, anyOf, minLength, type, properties, asset, financials_through, hook (+8 more)

### Community 125 - "$ref"
Cohesion: 0.20
Nodes (10): items, items, minItems, type, $ref, chapters, sources, items (+2 more)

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
Cohesion: 0.14
Nodes (14): price_feed, type, additionalProperties, allOf, description, properties, type, is_proxy (+6 more)

### Community 132 - "enum"
Cohesion: 0.16
Nodes (18): build_daily_briefing(), _clean_assessment(), _clean_text(), _none(), Assemble, validate and resume a news-impact briefing., keyword_pattern(), market_items(), match_assets() (+10 more)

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
Cohesion: 0.14
Nodes (18): high, low, open, additionalProperties, dependencies, minLength, pattern, type (+10 more)

### Community 138 - ".Hu"
Cohesion: 0.08
Nodes (32): required, additionalProperties, required, type, contract_spec, adjustment, category, context (+24 more)

### Community 139 - ".Ot"
Cohesion: 0.07
Nodes (8): bn, c(), ji, kn, Pe(), qi(), R(), T()

### Community 140 - "datasets"
Cohesion: 0.08
Nodes (32): required, additionalProperties, required, type, contract_spec, adjustment, category, context (+24 more)

### Community 141 - "blocks"
Cohesion: 0.33
Nodes (5): normalize_v2_story(), Normalize a validated v2 JSON document into the portal's internal story payload., _make_ipo_v1(), TestIpoStory, _validate()

### Community 143 - "hook"
Cohesion: 0.67
Nodes (3): minLength, type, hook

### Community 144 - "gs"
Cohesion: 0.29
Nodes (4): gs(), qs(), Zs(), zt

### Community 145 - "properties"
Cohesion: 0.09
Nodes (22): minLength, type, additionalProperties, properties, required, type, chapter, answer (+14 more)

### Community 146 - "label"
Cohesion: 0.14
Nodes (15): minLength, type, additionalProperties, properties, type, properties, maxLength, minLength (+7 more)

### Community 147 - "properties"
Cohesion: 0.15
Nodes (13): minLength, type, properties, minLength, type, answer, lesson, question (+5 more)

### Community 148 - "label"
Cohesion: 0.14
Nodes (15): minLength, type, additionalProperties, properties, type, properties, maxLength, minLength (+7 more)

### Community 149 - "properties"
Cohesion: 0.12
Nodes (17): properties, pattern, type, format, pattern, type, exclusiveMinimum, type (+9 more)

### Community 150 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 151 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 152 - "ht"
Cohesion: 0.08
Nodes (4): A(), ht, qn(), st

### Community 153 - ".Ia"
Cohesion: 0.11
Nodes (5): ci(), gi(), he(), mi, Vt()

### Community 154 - "definitions"
Cohesion: 0.35
Nodes (3): assessment(), generate(), BriefingTests

### Community 155 - "properties"
Cohesion: 0.12
Nodes (17): properties, pattern, type, format, pattern, type, exclusiveMinimum, type (+9 more)

### Community 156 - "properties"
Cohesion: 0.08
Nodes (25): anyOf, source, minLength, pattern, type, date, publisher, title (+17 more)

### Community 158 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 159 - "definitions"
Cohesion: 0.10
Nodes (20): additionalProperties, type, oneOf, definitions, asset, block, kpi, market (+12 more)

### Community 160 - "parseSource"
Cohesion: 0.44
Nodes (8): addRow(), checkRow(), markEdited(), parseSource(), populated(), rowData(), updateRows(), validateRows()

### Community 161 - "daily_briefing.py"
Cohesion: 0.50
Nodes (4): research_as_of, format, pattern, type

### Community 162 - "tracking"
Cohesion: 0.12
Nodes (18): maxLength, minLength, pattern, type, items, maxItems, minItems, type (+10 more)

### Community 163 - "Phase 05 · Briefing engine (`stock_analysis/news/`)"
Cohesion: 0.13
Nodes (15): Acceptance, `briefing.py`, Compliance and safety, `config.py`, `feeds.py`, `gemini_client.py`, Goal, `matching.py` (+7 more)

### Community 164 - "DailyBriefingTests"
Cohesion: 0.22
Nodes (3): summary_lead(), DailyBriefingTests, NewsItem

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

### Community 190 - "dashboard.js"
Cohesion: 0.70
Nodes (4): drawDonut(), drawEarnings(), monthLabel(), svgElement()

### Community 191 - "definitions"
Cohesion: 0.10
Nodes (20): additionalProperties, type, oneOf, definitions, asset, block, kpi, market (+12 more)

### Community 192 - "ti"
Cohesion: 0.08
Nodes (6): as(), b(), f(), os(), S(), us()

### Community 193 - "kpis"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 194 - "datasets"
Cohesion: 0.50
Nodes (4): additionalProperties, required, type, datasets

### Community 195 - "kpis"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 196 - "kpis"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 201 - "format_ist"
Cohesion: 0.14
Nodes (4): on, ut, wt(), ys()

### Community 202 - "chapters"
Cohesion: 0.30
Nodes (10): asset_contexts(), briefing_config(), _briefing_diff_and_sources(), index_contexts(), _price(), Portal persistence and explicit input adapter for the independent news engine., run_daily_briefing(), AssetContext (+2 more)

## Knowledge Gaps
- **1198 isolated node(s):** `$schema`, `title`, `description`, `type`, `additionalProperties` (+1193 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_db()` connect `analysis_repository.py` to `DailyBriefingTests`, `AccessTests`, `trade_parser.py`, `N`, `chapters`, `database.py`, `AdminSignalsTests`, `ValidationError`, `ResearchStoryTests`, `te`, `prices.py`, `database.py`, `TestAnalysisPortal`, `os`, `.ju`, `StoryParityRenderTests`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Why does `Zn` connect `ji` to `ps`, `lightweight-charts.js`, `an`, `.Ot`, `upload.js`, `ht`?**
  _High betweenness centrality (0.006) - this node is a cross-community bridge._
- **Why does `an()` connect `an` to `ti`, `pn`, `lightweight-charts.js`, `ps`, `lightweight-charts.js`, `.Ot`, `ds`, `SupabaseStorage`, `ji`, `.i_`, `yi`, `.Ot`, `we`?**
  _High betweenness centrality (0.006) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Path` and `secure_response()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `$schema`, `title`, `description` to the rest of the system?**
  _1198 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `he` be split into smaller, more focused modules?**
  _Cohesion score 0.06006006006006006 - nodes in this community are weakly interconnected._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._