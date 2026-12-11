# Graph Report - Commission  (2026-12-11)

## Corpus Check
- 144 files · ~406,579 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4083 nodes · 8029 edges · 194 communities (167 shown, 27 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 181 edges (avg confidence: 0.68)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `feaa073c`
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
- properties
- definitions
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
- gn
- ti
- .od
- kpis
- AccessTests
- prompts.py
- format_ist
- chapters

## God Nodes (most connected - your core abstractions)
1. `get_db()` - 81 edges
2. `ki` - 81 edges
3. `create_app()` - 69 edges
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

## Communities (194 total, 27 thin omitted)

### Community 0 - "he"
Cohesion: 0.07
Nodes (32): minLength, type, properties, minLength, type, anyOf, pattern, type (+24 more)

### Community 1 - "web.py"
Cohesion: 0.13
Nodes (14): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., hmac, os, Path, configure_app(), csrf_token(), has_cron_credential(), local_setup_allowed() (+6 more)

### Community 2 - "pn"
Cohesion: 0.06
Nodes (6): Cn, lt(), pn, un(), we, xs()

### Community 3 - "zi"
Cohesion: 0.06
Nodes (37): minLength, type, properties, minLength, type, anyOf, pattern, type (+29 more)

### Community 4 - "zi"
Cohesion: 0.12
Nodes (13): drawDonut(), drawEarnings(), monthLabel(), svgElement(), bs(), gs(), hs(), ms() (+5 more)

### Community 5 - "create_app"
Cohesion: 0.05
Nodes (37): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+29 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.07
Nodes (6): cs(), ds(), f(), fs(), Ts(), us()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (45): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+37 more)

### Community 8 - "oi"
Cohesion: 0.20
Nodes (9): 1. High-Level Architecture, 2. Core Modules & Every Function, A. `stock_analysis/contracts.py`, B. `stock_analysis/persistence.py` — `AnalysisStore`, C. `stock_analysis/graph.py` — `run_initial_research`, D. `stock_analysis/observability.py` — `record_stage_trace`, E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`, F. `stock_analysis/cli.py` (+1 more)

### Community 9 - "ps"
Cohesion: 0.06
Nodes (3): Es, ii, ks

### Community 10 - "lightweight-charts.js"
Cohesion: 0.05
Nodes (16): ae(), bt(), di(), E, ee(), ei, Fn, jt (+8 more)

### Community 11 - "an"
Cohesion: 0.06
Nodes (4): renderChartAndTable(), themeColors(), an(), ss()

### Community 12 - "ds"
Cohesion: 0.06
Nodes (5): d(), jn(), Ns, v(), ys()

### Community 13 - "ValidationError"
Cohesion: 0.17
Nodes (25): hashlib, get_storage(), LocalStorage, validate_image(), inspect_local(), migrate_local(), Explicit, preflighted migration from a read-only SQLite source to an empty cloud, client_name() (+17 more)

### Community 14 - "se"
Cohesion: 0.14
Nodes (19): api_calculate_term(), api_check_concept(), edit_imported_story(), import_stock_analysis(), _refresh_feed_quietly(), _render_v2_preview(), GlossaryEntry, evaluate_calculator() (+11 more)

### Community 15 - "te"
Cohesion: 0.10
Nodes (10): synthetic_candles(), _full_equity_v21(), _full_silver_v21(), _hero_data(), Complete equity v2.1: 5 annual rows, 3 peers, 4 ownership quarters, a full     b, Silver v2.1 extended with a chartable 4-row balances group (same period, group a, Publish the Silver v2.1 fixture through /analysis/import with patched candles., StoryParityFeedTests (+2 more)

### Community 16 - "prices.py"
Cohesion: 0.08
Nodes (33): functools, _candles_from_result(), _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_index_chart(), fetch_stock_candles(), fetch_stock_quote() (+25 more)

### Community 17 - "database.py"
Cohesion: 0.05
Nodes (74): click, defusedxml_common, itsdangerous, openpyxl_cell_cell, openpyxl_styles, openpyxl_utils_exceptions, credential_version(), admin_credentials() (+66 more)

### Community 18 - "u"
Cohesion: 0.08
Nodes (3): Ce(), ke(), te()

### Community 19 - "ht"
Cohesion: 0.08
Nodes (4): ge(), O(), se(), xe

### Community 20 - "yi"
Cohesion: 0.05
Nodes (6): b(), ci(), gi(), S(), si, yi()

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 22 - "TestAnalysisPortal"
Cohesion: 0.16
Nodes (22): _best_snapshot(), build_signal_contexts(), build_signals_dashboard(), _clean_text(), evaluate_signal_row(), evaluate_single_admin_signal(), _finite_pos(), _normalize_signal() (+14 more)

### Community 23 - "analysis_routes.py"
Cohesion: 0.09
Nodes (25): load_index_pulse(), One card per index, in INDEX_FEEDS order. No network calls: reads stored snapsho, admin_signals_view(), analysis_briefing(), analysis_glossary(), analysis_index(), api_daily_update(), api_get_glossary() (+17 more)

### Community 24 - "u"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 25 - ".Ot"
Cohesion: 0.09
Nodes (4): ai(), ct, li(), oi

### Community 26 - "ResearchStoryTests"
Cohesion: 0.09
Nodes (17): build_index_snapshot(), _intraday_quote(), _pct(), Return a same-day intraday level (measured against the last complete close), or, Build the compact index card payload from one fetch_index_chart result., BuildIndexSnapshotTests, FetchIndexChartTests, index_candles() (+9 more)

### Community 27 - ".l"
Cohesion: 0.30
Nodes (3): safe_path(), StorageUnavailable, SupabaseStorage

### Community 28 - "j"
Cohesion: 0.12
Nodes (10): Asset, Evidence, Forecast, Any, Quote, Report, Series, _build_observed_quotes() (+2 more)

### Community 29 - "on"
Cohesion: 0.25
Nodes (18): build_imported_story_view_model(), _build_market_from_v2(), _complete_annual_rows(), _demand_from_balances(), _events_from_timeline(), _iso_to_utc_seconds(), _lot_from_spec(), _num() (+10 more)

### Community 30 - "ks"
Cohesion: 0.05
Nodes (40): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+32 more)

### Community 31 - ".Ab"
Cohesion: 0.14
Nodes (3): j, qt, xi

### Community 33 - "c"
Cohesion: 0.07
Nodes (34): minLength, type, properties, minLength, type, anyOf, pattern, type (+26 more)

### Community 34 - "push.py"
Cohesion: 0.15
Nodes (27): _parse_import_submission(), Decode optional .json upload or textarea and dispatch to v2 JSON or v1/legacy Ma, ValueError, Raised when pasted Markdown fails validation, with line/chapter context., StoryImportError, _is_finite_number(), _is_safe_http_url(), looks_like_json_candidate() (+19 more)

### Community 35 - "yn"
Cohesion: 0.08
Nodes (4): q(), ri, zi, Zs()

### Community 36 - "et"
Cohesion: 0.17
Nodes (24): addRow(), authorization(), checkRow(), commitSubmission(), csrfToken(), extractTrades(), goToStep(), handleFiles() (+16 more)

### Community 37 - "ki"
Cohesion: 0.10
Nodes (17): datetime, decimal, flask, close_db(), complete_request(), Database, init_local(), install_database() (+9 more)

### Community 38 - "c"
Cohesion: 0.09
Nodes (4): et, ie, ne(), nt

### Community 39 - ".ko"
Cohesion: 0.18
Nodes (9): logging, _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), MarketTests (+1 more)

### Community 41 - ".Jp"
Cohesion: 0.14
Nodes (13): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+5 more)

### Community 42 - "Appendix B: Research stories code"
Cohesion: 0.08
Nodes (24): Appendix B: Research stories code, B1. Technical indicators and readings, B2. Fundamentals story, B3. Glossary additions, B4a. Tests: calculations, B4b. Tests: glossary, B5. Story content, B6a. Local schema (+16 more)

### Community 43 - "build_technical_snapshot"
Cohesion: 0.15
Nodes (19): statistics, compute_rsi(), Reproducible financial ratios, technical indicators, corporate actions, and MCX, atr_series(), build_technical_snapshot(), _date(), _human(), max_drawdown() (+11 more)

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
Nodes (41): additionalProperties, properties, required, type, additionalProperties, properties, required, type (+33 more)

### Community 51 - ".i_"
Cohesion: 0.07
Nodes (8): c(), en(), hn(), ln(), nn(), rn(), tn(), vn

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
Cohesion: 0.08
Nodes (6): as(), ls(), on, os(), ut, wt()

### Community 57 - ".Ou"
Cohesion: 0.06
Nodes (5): he(), mn, sn(), Vt(), wn()

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 60 - "lt"
Cohesion: 0.13
Nodes (15): additionalProperties, type, oneOf, definitions, asset, block, market, price_feed (+7 more)

### Community 61 - ".Ii"
Cohesion: 0.16
Nodes (15): concurrent_futures, canonical_url(), clean_text(), collect_news(), discover_gdelt(), fetch_feed(), _fetch_google_news_phrase(), parse_feed() (+7 more)

### Community 62 - "at"
Cohesion: 0.06
Nodes (36): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+28 more)

### Community 63 - "mn"
Cohesion: 0.06
Nodes (13): dt, G(), H, Hi(), ki, L, ni, u() (+5 more)

### Community 65 - "contracts.py"
Cohesion: 0.11
Nodes (24): Admin-operated CLI for initial research, resume, and publication., AnalysisConfig, Configuration for stock_analysis workflows, budgets, and publication defaults., Typed data contracts and validation shared at the stock_analysis boundary., ResearchRun, Any, Time-bounded incremental update entry point for Vercel., Claim due work for enabled assets within wall-clock budget and return counts. (+16 more)

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "analysis_repository.py"
Cohesion: 0.09
Nodes (55): approve_all_pending_updates(), approve_pending_update(), count_pending_updates(), create_research_request(), decide_research_request(), delete_imported_story(), delete_market_snapshot(), discard_all_pending_updates() (+47 more)

### Community 69 - ".br"
Cohesion: 0.10
Nodes (5): be(), ft(), gt, It, yt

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
Cohesion: 0.05
Nodes (39): additionalProperties, required, close, dii_pct, fii_pct, financial_from, financial_to, fixing (+31 more)

### Community 85 - "ft"
Cohesion: 0.06
Nodes (34): required, close, dii_pct, fii_pct, financial_from, financial_to, fixing, geography (+26 more)

### Community 86 - "Appendix C: Quality assurance"
Cohesion: 0.25
Nodes (7): Appendix C: Quality assurance, C1. Sample data, C1a. `qa_seed.py` (save as `/tmp/qa_seed.py`), C2. Two servers for comparison, C3. Dark audit (`/tmp/qa_dark_audit.py`), C4. Light-mode equivalence (`/tmp/qa_light_equivalence.py`), C5. Manual checklist (390 px phone and 1440 px desktop)

### Community 87 - "kpis"
Cohesion: 0.21
Nodes (11): adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), Any, Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split)., Select nearest eligible unexpired MCX contract using documented liquidity rule., Identify active contract and roll date for MCX GOLD rolling reference. (+3 more)

### Community 88 - "base.py"
Cohesion: 0.25
Nodes (5): Protocol, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback., Provider adapters for stock_analysis.

### Community 89 - "os"
Cohesion: 0.17
Nodes (19): io, json, math, openpyxl, pathlib, Tests for the admin-only Gemini buy/sell Call Tracker and accuracy audit., Tests for Phase 2 & 3: Analysis routes, permissions, isolation, and learning., Daily briefing integration and access checks, without network access. (+11 more)

### Community 90 - "ResearchRequest"
Cohesion: 0.32
Nodes (3): ResearchRequest, Phase 1 unit tests for contracts and pilot fixtures., TestContractsAndFixtures

### Community 91 - "gn"
Cohesion: 0.08
Nodes (25): tracking, maxLength, minLength, pattern, type, news_keywords, price_feed, items (+17 more)

### Community 92 - "analysis_market.py"
Cohesion: 0.11
Nodes (32): build_feed_snapshot(), build_illustrative_outlook(), build_market_diff(), _build_monthly_hero_series(), _complete_sessions(), derive_feed_symbol(), _fmt_snap_close(), _ist_date() (+24 more)

### Community 93 - "format_ist"
Cohesion: 0.40
Nodes (5): format_ist(), get_trade_edit_history(), parse_utc_datetime(), Parse any datetime, string, or timestamp into a timezone-aware UTC datetime., Format UTC timestamp to IST in various formats:     - chip: '09:20 AM' if today,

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

### Community 104 - "upload.js"
Cohesion: 0.50
Nodes (4): items, minItems, type, chapters

### Community 105 - "required"
Cohesion: 0.10
Nodes (24): additionalProperties, required, type, asset, market, adjustment, category, contract (+16 more)

### Community 106 - "he"
Cohesion: 0.24
Nodes (10): Horizon, evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome. (+2 more)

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
Cohesion: 0.12
Nodes (16): minLength, type, properties, minLength, type, answer, lesson, question (+8 more)

### Community 114 - "story_view_model.py"
Cohesion: 0.12
Nodes (20): analysis_detail(), build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words() (+12 more)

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
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 121 - "properties"
Cohesion: 0.09
Nodes (22): minLength, type, properties, minLength, pattern, type, minLength, minLength (+14 more)

### Community 122 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 123 - "required"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 124 - "properties"
Cohesion: 0.15
Nodes (13): $ref, anyOf, properties, asset, financials_through, reporting_basis, research_as_of, schema_version (+5 more)

### Community 125 - "$ref"
Cohesion: 0.15
Nodes (13): items, minItems, type, $ref, items, minItems, type, blocks (+5 more)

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
Cohesion: 0.14
Nodes (18): high, low, open, additionalProperties, dependencies, minLength, pattern, type (+10 more)

### Community 138 - ".Hu"
Cohesion: 0.08
Nodes (31): additionalProperties, required, type, required, asset, market, adjustment, category (+23 more)

### Community 139 - ".Ot"
Cohesion: 0.10
Nodes (4): bn, ji, qi(), T()

### Community 140 - "datasets"
Cohesion: 0.11
Nodes (24): required, required, adjustment, category, contract, currency, effective_date, frequency (+16 more)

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
Cohesion: 0.12
Nodes (17): minLength, type, properties, minLength, pattern, type, minLength, type (+9 more)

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
Cohesion: 0.12
Nodes (17): additionalProperties, properties, type, contract_spec, format, pattern, type, exclusiveMinimum (+9 more)

### Community 150 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 151 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 152 - "ht"
Cohesion: 0.08
Nodes (6): A(), ht, kn, Pe(), qn(), R()

### Community 153 - ".Ia"
Cohesion: 0.12
Nodes (7): bi(), fi(), mi, pi(), ui(), vi(), wi()

### Community 154 - "definitions"
Cohesion: 0.14
Nodes (14): additionalProperties, required, type, chapter, answer, blocks, date, id (+6 more)

### Community 155 - "properties"
Cohesion: 0.12
Nodes (17): additionalProperties, properties, type, contract_spec, format, pattern, type, exclusiveMinimum (+9 more)

### Community 156 - "properties"
Cohesion: 0.12
Nodes (16): anyOf, source, date, publisher, title, url, minLength, type (+8 more)

### Community 158 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 159 - "definitions"
Cohesion: 0.14
Nodes (14): price_feed, type, additionalProperties, allOf, description, properties, type, is_proxy (+6 more)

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
Cohesion: 0.20
Nodes (8): normalize_v2_story(), Normalize a validated v2 JSON document into the portal's internal story payload., equity_v21(), Tests for the additive v2.1 fields: tracking, event label/affects, scenario name, silver_v21(), TestStoryV21, _validate(), _make_equity_v2()

### Community 193 - ".od"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 195 - "kpis"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 198 - "prompts.py"
Cohesion: 0.40
Nodes (4): main(), Extract dated standard GOLD futures closes from an official UDiFF CSV., read_mcx_gold_bhavcopy(), TestCliTools

### Community 201 - "format_ist"
Cohesion: 0.17
Nodes (16): openTerm(), post(), alpha(), barChart(), baseOptions(), colors(), cssVar(), drawAll() (+8 more)

### Community 202 - "chapters"
Cohesion: 0.23
Nodes (13): api_daily_briefing(), asset_contexts(), briefing_config(), _briefing_diff_and_sources(), index_contexts(), _price(), Portal persistence and explicit input adapter for the independent news engine., run_daily_briefing() (+5 more)

## Knowledge Gaps
- **1198 isolated node(s):** `$schema`, `title`, `description`, `type`, `additionalProperties` (+1193 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_db()` connect `analysis_repository.py` to `zt`, `web.py`, `DailyBriefingTests`, `ki`, `AccessTests`, `trade_parser.py`, `N`, `chapters`, `AdminSignalsTests`, `ValidationError`, `te`, `prices.py`, `database.py`, `TestAnalysisPortal`, `os`, `.ju`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Why does `ki` connect `mn` to `pn`, `zi`, `lightweight-charts.js`, `ps`, `lightweight-charts.js`, `an`, `.Ot`, `ds`, `u`, `ht`, `yi`, `ht`, `.Ia`, `.Ab`, `.qt`, `yn`, `c`, `.i_`, `__init__.py`, `.Ou`, `f`, `.Bn`, `format_ist`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Why does `sn()` connect `.Ou` to `.qt`, `pn`, `c`, `lightweight-charts.js`, `lightweight-charts.js`, `an`, `ds`, `.i_`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Path` and `secure_response()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `$schema`, `title`, `description` to the rest of the system?**
  _1198 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `he` be split into smaller, more focused modules?**
  _Cohesion score 0.07258064516129033 - nodes in this community are weakly interconnected._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13405797101449277 - nodes in this community are weakly interconnected._