# Graph Report - Commission  (2026-12-15)

## Corpus Check
- 162 files · ~436,050 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4352 nodes · 9009 edges · 214 communities (176 shown, 38 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 201 edges (avg confidence: 0.69)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `20b7149b`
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
- .Fi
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
- IndexPulseRouteTests
- yn
- kt
- ti
- research_as_of
- blocks
- build_fundamental_story
- _make_commodity_v2
- test_ledger.py
- on
- kpis
- datasets
- kpis
- blocks
- TestEquityStoryNewSections

## God Nodes (most connected - your core abstractions)
1. `get_db()` - 109 edges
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

## Communities (214 total, 38 thin omitted)

### Community 0 - "he"
Cohesion: 0.05
Nodes (46): minLength, type, properties, minLength, type, anyOf, pattern, type (+38 more)

### Community 2 - "pn"
Cohesion: 0.07
Nodes (4): et, pn, un(), ys()

### Community 3 - "zi"
Cohesion: 0.07
Nodes (32): minLength, type, properties, minLength, type, anyOf, pattern, type (+24 more)

### Community 4 - "zi"
Cohesion: 0.22
Nodes (7): bs(), gs(), hs(), ms(), ps, rs(), ws()

### Community 5 - "create_app"
Cohesion: 0.05
Nodes (37): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+29 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.10
Nodes (3): ds(), fs(), Ts()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (45): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+37 more)

### Community 8 - "oi"
Cohesion: 0.20
Nodes (9): 1. High-Level Architecture, 2. Core Modules & Every Function, A. `stock_analysis/contracts.py`, B. `stock_analysis/persistence.py` — `AnalysisStore`, C. `stock_analysis/graph.py` — `run_initial_research`, D. `stock_analysis/observability.py` — `record_stage_trace`, E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`, F. `stock_analysis/cli.py` (+1 more)

### Community 10 - "lightweight-charts.js"
Cohesion: 0.05
Nodes (17): ae(), bt(), di(), dt, E, ee(), ei, H (+9 more)

### Community 11 - "an"
Cohesion: 0.07
Nodes (5): renderChartAndTable(), themeColors(), an(), ss(), us()

### Community 12 - "ds"
Cohesion: 0.07
Nodes (4): f(), jn(), ls(), Ns

### Community 13 - "ValidationError"
Cohesion: 0.19
Nodes (22): init_local(), inspect_local(), migrate_local(), Explicit, preflighted migration from a read-only SQLite source to an empty cloud, client_name(), identifier(), number(), ValueError (+14 more)

### Community 14 - "se"
Cohesion: 0.06
Nodes (56): HTMLParser, itsdangerous, api_research_chat(), _add_block_evidence(), _add_chapter_evidence(), _add_curated_evidence(), _add_metric_evidence(), _add_v2_supplemental_evidence() (+48 more)

### Community 15 - "te"
Cohesion: 0.10
Nodes (11): synthetic_candles(), _full_equity_v21(), _full_silver_v21(), _hero_data(), Complete equity v2.1: 5 annual rows, 3 peers, 4 ownership quarters, a full     b, Silver v2.1 extended with a chartable 4-row balances group (same period, group a, Publish the Silver v2.1 fixture through /analysis/import with patched candles., StoryParityFeedTests (+3 more)

### Community 16 - "prices.py"
Cohesion: 0.07
Nodes (37): concurrent_futures, functools, _candles_from_result(), _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_index_chart(), fetch_stock_candles() (+29 more)

### Community 17 - "database.py"
Cohesion: 0.05
Nodes (69): click, defusedxml_common, openpyxl_cell_cell, openpyxl_styles, openpyxl_utils_exceptions, credential_version(), admin_credentials(), apply_sale_fifo() (+61 more)

### Community 18 - "u"
Cohesion: 0.07
Nodes (5): Ce(), d(), ke(), te(), v()

### Community 19 - "ht"
Cohesion: 0.12
Nodes (10): Asset, Evidence, Forecast, Any, Quote, Report, Series, _build_observed_quotes() (+2 more)

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 22 - "TestAnalysisPortal"
Cohesion: 0.15
Nodes (28): _attach_run_timeline(), _best_snapshot(), build_signal_contexts(), build_signals_dashboard(), _clean_text(), _coerce_ipo_binary_action(), evaluate_signal_row(), evaluate_single_admin_signal() (+20 more)

### Community 24 - "u"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 25 - ".Ot"
Cohesion: 0.20
Nodes (13): adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX, Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split). (+5 more)

### Community 26 - "ResearchStoryTests"
Cohesion: 0.13
Nodes (16): build_index_snapshot(), _intraday_quote(), _pct(), Return a same-day intraday level (measured against the last complete close), or, Build the compact index card payload from one fetch_index_chart result., BuildIndexSnapshotTests, FetchIndexChartTests, index_candles() (+8 more)

### Community 27 - ".l"
Cohesion: 0.12
Nodes (19): api_calculate_term(), edit_imported_story(), import_stock_analysis(), _refresh_feed_quietly(), _render_v2_preview(), build_summary_payload(), Build library index summary payload stored alongside imported stories., GlossaryEntry (+11 more)

### Community 28 - "j"
Cohesion: 0.16
Nodes (14): logging, Admin-operated CLI for initial research, resume, and publication., AnalysisConfig, Configuration for stock_analysis workflows, budgets, and publication defaults., Typed data contracts and validation shared at the stock_analysis boundary., ResearchRun, Time-bounded incremental update entry point for Vercel., Staged research workflow with durable checkpoints. (+6 more)

### Community 29 - "on"
Cohesion: 0.19
Nodes (25): build_imported_story_view_model(), build_ipo_summary(), _build_market_from_v2(), _complete_annual_rows(), _demand_from_balances(), _events_from_timeline(), _fmt_comma(), _fmt_iso_short() (+17 more)

### Community 30 - "ks"
Cohesion: 0.06
Nodes (36): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+28 more)

### Community 31 - ".Ab"
Cohesion: 0.24
Nodes (10): Horizon, evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome. (+2 more)

### Community 33 - "c"
Cohesion: 0.07
Nodes (34): minLength, type, properties, minLength, type, anyOf, pattern, type (+26 more)

### Community 34 - "push.py"
Cohesion: 0.17
Nodes (30): _parse_import_submission(), Decode optional .json upload or textarea and dispatch to v2 JSON or v1/legacy Ma, ValueError, Raised when pasted Markdown fails validation, with line/chapter context., StoryImportError, _is_finite_number(), _is_safe_http_url(), looks_like_json_candidate() (+22 more)

### Community 35 - "yn"
Cohesion: 0.14
Nodes (3): ci(), gi(), mi

### Community 36 - "et"
Cohesion: 0.08
Nodes (4): ge(), O(), se(), xe

### Community 37 - "ki"
Cohesion: 0.21
Nodes (7): get_storage(), LocalStorage, safe_path(), StorageUnavailable, SupabaseStorage, validate_image(), _store_portal_proof_image()

### Community 39 - ".ko"
Cohesion: 0.10
Nodes (16): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., hashlib, hmac, os, Path, configure_app(), csrf_token(), has_cron_credential() (+8 more)

### Community 41 - ".Jp"
Cohesion: 0.14
Nodes (13): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+5 more)

### Community 42 - "Appendix B: Research stories code"
Cohesion: 0.08
Nodes (24): Appendix B: Research stories code, B1. Technical indicators and readings, B2. Fundamentals story, B3. Glossary additions, B4a. Tests: calculations, B4b. Tests: glossary, B5. Story content, B6a. Local schema (+16 more)

### Community 43 - "build_technical_snapshot"
Cohesion: 0.17
Nodes (16): statistics, atr_series(), build_technical_snapshot(), _human(), max_drawdown(), _money(), _pct(), Any (+8 more)

### Community 45 - "ji"
Cohesion: 0.07
Nodes (8): at, Fn, In, kn, Pe(), qn(), R(), Zn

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
Cohesion: 0.09
Nodes (6): ai(), be(), It, li(), ut, zt

### Community 52 - "AnalysisStore"
Cohesion: 0.07
Nodes (45): additionalProperties, properties, required, type, additionalProperties, properties, required, type (+37 more)

### Community 53 - ".Fc"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

### Community 55 - "bn"
Cohesion: 0.08
Nodes (5): ie, N, ne(), nt, Vt()

### Community 56 - "__init__.py"
Cohesion: 0.16
Nodes (11): Exception, httpx, BriefingConfig, _number(), Configuration for the independently run news engine., A key is usable only as printable ASCII; anything else cannot go in an HTTP head, usable_key(), GeminiError (+3 more)

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 60 - "StoryParityRenderTests"
Cohesion: 0.14
Nodes (20): build_important_news(), Build dated editorial briefs from eligible feed records., important_candidates(), index_eligible(), _is_equity_ticker_story(), is_stock_specific(), keyword_pattern(), market_items() (+12 more)

### Community 61 - ".Ii"
Cohesion: 0.15
Nodes (15): clean_text(), collect_news(), discover_gdelt(), fetch_feed(), _fetch_google_news_phrase(), google_topic_title(), parse_feed(), parse_published() (+7 more)

### Community 62 - "at"
Cohesion: 0.06
Nodes (36): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+28 more)

### Community 63 - "mn"
Cohesion: 0.40
Nodes (5): format_ist(), get_trade_edit_history(), parse_utc_datetime(), Parse any datetime, string, or timestamp into a timezone-aware UTC datetime., Format UTC timestamp to IST in various formats:     - chip: '09:20 AM' if today,

### Community 64 - "fundamentals.py"
Cohesion: 0.18
Nodes (13): analysis_detail(), build_fundamental_price_divergence(), build_peer_valuation_summary(), build_shareholding_story(), _classify_position(), _median_positive(), _pct_vs_median(), Deterministic fundamentals storytelling from reviewed annual figures.  Input is (+5 more)

### Community 65 - "contracts.py"
Cohesion: 0.14
Nodes (14): price_feed, type, additionalProperties, allOf, description, properties, type, is_proxy (+6 more)

### Community 66 - "f"
Cohesion: 0.17
Nodes (24): addRow(), authorization(), checkRow(), commitSubmission(), csrfToken(), extractTrades(), goToStep(), handleFiles() (+16 more)

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "analysis_repository.py"
Cohesion: 0.13
Nodes (42): approve_all_pending_updates(), approve_pending_update(), create_research_request(), decide_research_request(), discard_all_pending_updates(), discard_pending_update(), get_admin_signals(), get_asset_bundle() (+34 more)

### Community 71 - ".Bn"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 72 - "yt"
Cohesion: 0.10
Nodes (19): ACT I — THE BUSINESS, ACT II — THE NUMBERS, ACT III — THE MARKET, ACT IV — THE VERDICT, Bharat Rasayan Limited, Chapter 10: Both Sides, Scenarios & Watchlist, Chapter 11: Key Takeaways & Concept to Master, Chapter 12: Illustrative 1-Month Volatility Outlook (+11 more)

### Community 73 - ".O_"
Cohesion: 0.05
Nodes (49): minLength, type, properties, minLength, type, anyOf, enum, enum (+41 more)

### Community 74 - "gt"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Commission Book — Project Summary, Commission Rules (+3 more)

### Community 75 - "database.py"
Cohesion: 0.12
Nodes (14): datetime, decimal, flask, close_db(), complete_request(), Database, install_database(), _params() (+6 more)

### Community 78 - "Appendix A: Dark theme code"
Cohesion: 0.17
Nodes (11): A1. Colour bridge codemod (`/tmp/dark_bridge_codemod.py`), A2. Dark stylesheet, A3. Finalise `style.css` (`/tmp/style_finalize.py`), A4. Theme controller, A5. Chart patch (`/tmp/chart_patch.py`), A6. `base.html`, A7. `settings.html`, A8. `web.py` (+3 more)

### Community 84 - "vn"
Cohesion: 0.06
Nodes (34): additionalProperties, required, dii_pct, fii_pct, financial_from, financial_to, geography, group (+26 more)

### Community 85 - "ft"
Cohesion: 0.07
Nodes (29): required, dii_pct, fii_pct, financial_from, financial_to, geography, group, horizon (+21 more)

### Community 86 - "Appendix C: Quality assurance"
Cohesion: 0.25
Nodes (7): Appendix C: Quality assurance, C1. Sample data, C1a. `qa_seed.py` (save as `/tmp/qa_seed.py`), C2. Two servers for comparison, C3. Dark audit (`/tmp/qa_dark_audit.py`), C4. Light-mode equivalence (`/tmp/qa_light_equivalence.py`), C5. Manual checklist (390 px phone and 1440 px desktop)

### Community 87 - "upload.js"
Cohesion: 0.13
Nodes (3): j, qt, xi

### Community 89 - "os"
Cohesion: 0.16
Nodes (21): io, json, math, openpyxl, pathlib, Tests for the admin-only Gemini buy/sell Call Tracker and accuracy audit., Tests for Phase 2 & 3: Analysis routes, permissions, isolation, and learning., Daily briefing integration and access checks, without network access. (+13 more)

### Community 90 - ".Ot"
Cohesion: 0.11
Nodes (7): c(), en(), hn(), ln(), rn(), tn(), vn

### Community 91 - "gn"
Cohesion: 0.13
Nodes (15): tracking, news_keywords, price_feed, maxItems, minItems, type, uniqueItems, anyOf (+7 more)

### Community 92 - "analysis_market.py"
Cohesion: 0.13
Nodes (29): build_feed_snapshot(), build_market_diff(), _build_monthly_hero_series(), derive_feed_symbol(), _fmt_snap_close(), market_config_for(), Any, datetime (+21 more)

### Community 93 - "format_ist"
Cohesion: 0.14
Nodes (3): bn, cs(), T()

### Community 94 - ".Fi"
Cohesion: 0.05
Nodes (39): additionalProperties, required, close, dii_pct, fii_pct, financial_from, financial_to, fixing (+31 more)

### Community 96 - "theme.js"
Cohesion: 0.50
Nodes (7): apply(), preference(), resolved(), setPreference(), syncControls(), theme(), writeCookie()

### Community 97 - ".key"
Cohesion: 0.17
Nodes (16): build_imported_story_charts_and_forecasts(), _is_safe_url(), make_asset_id(), make_identity_key(), normalize_stock_name(), _parse_pipe_table(), parse_stock_story_markdown(), Any (+8 more)

### Community 98 - "xe"
Cohesion: 0.06
Nodes (34): required, close, dii_pct, fii_pct, financial_from, financial_to, fixing, geography (+26 more)

### Community 101 - "definitions"
Cohesion: 0.08
Nodes (38): additionalProperties, properties, required, type, additionalProperties, properties, required, type (+30 more)

### Community 102 - "definitions"
Cohesion: 0.08
Nodes (33): additionalProperties, properties, type, additionalProperties, properties, type, minLength, type (+25 more)

### Community 103 - "nt"
Cohesion: 0.10
Nodes (24): additionalProperties, required, type, asset, market, adjustment, category, contract (+16 more)

### Community 104 - "upload.js"
Cohesion: 0.16
Nodes (19): build_daily_briefing(), _clean_assessment(), _clean_text(), _distinct_ids(), _none(), Assemble, validate and resume a news-impact briefing., _unique_rows(), item_facts() (+11 more)

### Community 105 - "required"
Cohesion: 0.11
Nodes (22): required, required, adjustment, category, contract, currency, effective_date, frequency (+14 more)

### Community 106 - "he"
Cohesion: 0.43
Nodes (5): drawDonut(), drawEarnings(), monthLabel(), svgElement(), qs()

### Community 107 - "kpi"
Cohesion: 0.10
Nodes (22): minLength, type, kpi, context, label, value, additionalProperties, properties (+14 more)

### Community 108 - "properties"
Cohesion: 0.12
Nodes (17): properties, pattern, type, format, pattern, type, exclusiveMinimum, type (+9 more)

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
Cohesion: 0.07
Nodes (30): additionalProperties, type, oneOf, additionalProperties, required, type, additionalProperties, type (+22 more)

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
Cohesion: 0.10
Nodes (21): minLength, type, minItems, type, properties, minLength, minLength, type (+13 more)

### Community 122 - "properties"
Cohesion: 0.13
Nodes (15): $ref, $ref, $ref, $ref, properties, $ref, $ref, $ref (+7 more)

### Community 123 - "required"
Cohesion: 0.14
Nodes (14): additionalProperties, required, type, chapter, answer, blocks, date, id (+6 more)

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
Cohesion: 0.23
Nodes (18): api_refresh_health(), api_refresh_run(), review_refresh_run(), _build_news(), _now(), _price_candidate(), _publish(), Durable, private candidates for a combined market and news refresh. (+10 more)

### Community 129 - "required"
Cohesion: 0.18
Nodes (11): asset, chapters, datasets, financials_through, hook, kpis, reporting_basis, research_as_of (+3 more)

### Community 130 - "required"
Cohesion: 0.18
Nodes (11): asset, chapters, datasets, financials_through, hook, kpis, reporting_basis, research_as_of (+3 more)

### Community 131 - "enum"
Cohesion: 0.10
Nodes (17): alpha(), barChart(), baseOptions(), colors(), cssVar(), drawAll(), drawFundamentals(), drawOutlook() (+9 more)

### Community 132 - "enum"
Cohesion: 0.17
Nodes (16): _adds_context(), _complete_sentence(), _detail(), distinct_facts(), headline(), _numbers(), Extract distinct, source-verifiable facts from bounded feed descriptions., Also works on old payloads whose first report paragraph copied the summary. (+8 more)

### Community 133 - "refs"
Cohesion: 0.20
Nodes (20): analysis_briefing(), _add_run(), archive_page(), _boundary(), briefing_events(), briefing_view(), _legacy_events(), library_highlights() (+12 more)

### Community 135 - "story-v2.schema.json"
Cohesion: 0.29
Nodes (6): additionalProperties, allOf, description, $schema, title, type

### Community 136 - "story-v2.schema.json"
Cohesion: 0.14
Nodes (20): count_pending_updates(), delete_imported_story(), delete_market_snapshot(), ensure_imported_stories_schema(), has_published_briefings_before(), _has_table(), lock_research_publication(), prune_daily_briefings() (+12 more)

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
Cohesion: 0.09
Nodes (27): additionalProperties, required, type, required, asset, adjustment, category, contract (+19 more)

### Community 141 - "blocks"
Cohesion: 0.28
Nodes (5): normalize_v2_story(), Normalize a validated v2 JSON document into the portal's internal story payload., _make_ipo_v1(), TestIpoStory, _validate()

### Community 142 - "ResearchStoryTests"
Cohesion: 0.20
Nodes (3): build_illustrative_outlook(), Zero-drift volatility scenarios, not a fitted forecasting model., ResearchStoryTests

### Community 143 - "hook"
Cohesion: 0.67
Nodes (3): minLength, type, hook

### Community 144 - "gs"
Cohesion: 0.20
Nodes (8): _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), MarketTests, Session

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
Cohesion: 0.12
Nodes (17): additionalProperties, properties, type, contract_spec, format, pattern, type, exclusiveMinimum (+9 more)

### Community 150 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 151 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 152 - "ht"
Cohesion: 0.10
Nodes (3): A(), ht, st

### Community 154 - "definitions"
Cohesion: 0.18
Nodes (6): bi(), fi(), pi(), ui(), vi(), wi()

### Community 155 - "properties"
Cohesion: 0.12
Nodes (17): additionalProperties, properties, type, contract_spec, format, pattern, type, exclusiveMinimum (+9 more)

### Community 156 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 157 - "_make_commodity_v2"
Cohesion: 0.20
Nodes (10): Any, Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), Run or resume staged initial research in the admin environment., run_initial_research(), AnalysisStore, Any, File-backed transactional store for runs, checkpoints, and published pointers. (+2 more)

### Community 158 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 159 - "definitions"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 160 - "on"
Cohesion: 0.05
Nodes (13): Cn, G(), I, ii, ki, ni, os(), u() (+5 more)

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

### Community 170 - "AdminSignalsTests"
Cohesion: 0.14
Nodes (6): openTerm(), post(), as(), b(), k, S()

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
Cohesion: 0.20
Nodes (4): equity_v21(), TestStoryV21, _validate(), _make_equity_v2()

### Community 189 - "analysis-story.js"
Cohesion: 0.27
Nodes (11): _complete_sessions(), equity_session(), expected_completed_session(), _ist_date(), load_index_pulse(), Keep one bar per IST date and drop today's bars while the session is open, so cl, Pick the latest valid trade or completed session for the Call Tracker., One card per index, in INDEX_FEEDS order. No network calls: reads stored snapsho (+3 more)

### Community 190 - "datasets"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 191 - "required"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 193 - "kpis"
Cohesion: 0.08
Nodes (35): admin_signals_view(), analysis_glossary(), analysis_index(), api_check_concept(), api_daily_briefing(), api_get_glossary(), api_save_learning_progress(), client_access_enabled() (+27 more)

### Community 194 - "main"
Cohesion: 0.17
Nodes (3): ft(), gt, tt

### Community 195 - "refs"
Cohesion: 0.54
Nodes (8): required, required, required, basis, refs, rows, required, required

### Community 196 - "ResearchRequest"
Cohesion: 0.26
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
Cohesion: 0.27
Nodes (6): Protocol, FixtureProvider, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback., Provider adapters for stock_analysis.

### Community 205 - "build_fundamental_story"
Cohesion: 0.27
Nodes (7): build_fundamental_story(), cagr(), join_words(), Any, _ratio(), rows: [{"year": "FY2022", "sales": 230, "operating_profit": 10, "net_profit": 4,, FundamentalsTests

### Community 206 - "_make_commodity_v2"
Cohesion: 0.28
Nodes (3): ResearchRequest, Phase 1 unit tests for contracts and pilot fixtures., TestContractsAndFixtures

### Community 207 - "test_ledger.py"
Cohesion: 0.38
Nodes (5): aggregate_clients_sql(), invalidate_stock_caches(), Aggregate per-client performance and commission directly in SQL.     Replaces O(, rule_label(), summarize()

### Community 209 - "kpis"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 210 - "datasets"
Cohesion: 0.50
Nodes (4): additionalProperties, required, type, datasets

### Community 211 - "kpis"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 212 - "blocks"
Cohesion: 0.50
Nodes (4): items, minItems, type, blocks

## Knowledge Gaps
- **1198 isolated node(s):** `$schema`, `title`, `description`, `type`, `additionalProperties` (+1193 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_db()` connect `story-v2.schema.json` to `blocks`, `trade_parser.py`, `ValidationError`, `se`, `ResearchStoryTests`, `prices.py`, `database.py`, `te`, `TestAnalysisPortal`, `.Ia`, `DailyBriefingTests`, `.ko`, `N`, `.ju`, `kpis`, `analysis_repository.py`, `.br`, `database.py`, `test_ledger.py`, `os`, `et`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Why does `ye` connect `.qt` to `et`, `ps`, `lightweight-charts.js`, `ds`, `bn`, `.Ou`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Why does `vn` connect `.Ot` to `pn`, `lightweight-charts.js`, `an`, `ds`, `.Fi`, `format_ist`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Path` and `secure_response()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `$schema`, `title`, `description` to the rest of the system?**
  _1198 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `he` be split into smaller, more focused modules?**
  _Cohesion score 0.050241545893719805 - nodes in this community are weakly interconnected._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.06558441558441558 - nodes in this community are weakly interconnected._