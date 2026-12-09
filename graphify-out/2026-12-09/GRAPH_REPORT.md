# Graph Report - Commission  (2026-12-09)

## Corpus Check
- 112 files · ~343,966 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2822 nodes · 5842 edges · 144 communities (110 shown, 34 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 102 edges (avg confidence: 0.61)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `57703024`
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
- typing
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
- fundamentals.py
- os
- FixtureProvider
- gn
- analysis_market.py
- .m_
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
- ResearchRequest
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
- gs
- required
- required
- enum
- enum
- refs
- refs
- story-v2.schema.json
- story-v2.schema.json
- dependencies
- blocks
- datasets
- blocks
- hook
- hook

## God Nodes (most connected - your core abstractions)
1. `ki` - 81 edges
2. `an()` - 68 edges
3. `sn()` - 65 edges
4. `f()` - 64 edges
5. `create_app()` - 61 edges
6. `get_db()` - 57 edges
7. `vn` - 57 edges
8. `ds()` - 55 edges
9. `yi()` - 49 edges
10. `ValidationError` - 43 edges

## Surprising Connections (you probably didn't know these)
- `_safe_fundamentals()` --calls--> `build_fundamental_story()`  [INFERRED]
  portal/backend/story_view_model.py → stock_analysis/calculations/fundamentals.py
- `refresh_market_snapshot()` --calls--> `build_technical_snapshot()`  [EXTRACTED]
  portal/backend/analysis_market.py → stock_analysis/calculations/technicals.py
- `create_research_request()` --calls--> `ResearchRequest`  [EXTRACTED]
  portal/backend/analysis_repository.py → stock_analysis/contracts.py
- `analysis_detail()` --calls--> `build_fundamental_story()`  [EXTRACTED]
  portal/backend/analysis_routes.py → stock_analysis/calculations/fundamentals.py
- `analysis_detail()` --calls--> `build_peer_valuation_summary()`  [EXTRACTED]
  portal/backend/analysis_routes.py → stock_analysis/calculations/fundamentals.py

## Import Cycles
- None detected.

## Communities (144 total, 34 thin omitted)

### Community 0 - "he"
Cohesion: 0.22
Nodes (4): gi(), he(), Vt(), wn()

### Community 1 - "web.py"
Cohesion: 0.05
Nodes (68): click, defusedxml_common, itsdangerous, openpyxl_cell_cell, openpyxl_styles, openpyxl_utils_exceptions, admin_credentials(), apply_sale_fifo() (+60 more)

### Community 2 - "pn"
Cohesion: 0.09
Nodes (4): d(), pn, un(), ys()

### Community 3 - "zi"
Cohesion: 0.07
Nodes (3): q(), ri, zi

### Community 4 - "zi"
Cohesion: 0.23
Nodes (6): bs(), hs(), ms(), ps, rs(), ws()

### Community 5 - "create_app"
Cohesion: 0.05
Nodes (43): additionalProperties, pattern, properties, type, items, minItems, type, close (+35 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.10
Nodes (3): cs(), ds(), Ts()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (45): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+37 more)

### Community 8 - "oi"
Cohesion: 0.20
Nodes (9): 1. High-Level Architecture, 2. Core Modules & Every Function, A. `stock_analysis/contracts.py`, B. `stock_analysis/persistence.py` — `AnalysisStore`, C. `stock_analysis/graph.py` — `run_initial_research`, D. `stock_analysis/observability.py` — `record_stage_trace`, E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`, F. `stock_analysis/cli.py` (+1 more)

### Community 10 - "lightweight-charts.js"
Cohesion: 0.05
Nodes (17): ae(), bt(), di(), E, ee(), ei, ft(), H (+9 more)

### Community 11 - "an"
Cohesion: 0.09
Nodes (3): an(), Fn, ss()

### Community 13 - "ValidationError"
Cohesion: 0.11
Nodes (30): json, _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), validate_image() (+22 more)

### Community 14 - "se"
Cohesion: 0.08
Nodes (4): ge(), O(), se(), xe

### Community 15 - "te"
Cohesion: 0.33
Nodes (5): main(), discover_news(), Extract dated standard GOLD futures closes from an official UDiFF CSV., read_mcx_gold_bhavcopy(), TestCliTools

### Community 16 - "prices.py"
Cohesion: 0.07
Nodes (35): concurrent_futures, datetime, decimal, functools, httpx, _chart_result(), DailyPriceScheduler, _exchange_symbols() (+27 more)

### Community 17 - "database.py"
Cohesion: 0.08
Nodes (17): flask, close_db(), complete_request(), Database, get_db(), init_local(), install_database(), _params() (+9 more)

### Community 18 - "u"
Cohesion: 0.08
Nodes (3): Ce(), ke(), te()

### Community 20 - "yi"
Cohesion: 0.06
Nodes (3): ct, si, yi()

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 23 - "analysis_routes.py"
Cohesion: 0.10
Nodes (27): analysis_glossary(), analysis_index(), api_calculate_term(), api_check_concept(), api_get_glossary(), api_save_learning_progress(), client_access_enabled(), _current_principal() (+19 more)

### Community 24 - "u"
Cohesion: 0.18
Nodes (3): Cn, I, xs()

### Community 26 - "ResearchStoryTests"
Cohesion: 0.24
Nodes (4): build_illustrative_outlook(), Zero-drift volatility scenarios, not a fitted forecasting model., ResearchStoryTests, synthetic_candles()

### Community 28 - "j"
Cohesion: 0.12
Nodes (7): bi(), fi(), mi, pi(), ui(), vi(), wi()

### Community 29 - "on"
Cohesion: 0.10
Nodes (7): as(), b(), ls(), on, S(), ut, wt()

### Community 30 - "ks"
Cohesion: 0.10
Nodes (3): fs(), ii, ks

### Community 31 - ".Ab"
Cohesion: 0.14
Nodes (3): j, qt, xi

### Community 33 - "c"
Cohesion: 0.09
Nodes (10): drawDonut(), drawEarnings(), monthLabel(), svgElement(), kn, Pe(), qn(), R() (+2 more)

### Community 34 - "push.py"
Cohesion: 0.22
Nodes (7): logging, AnalysisConfig, Configuration for stock_analysis workflows, budgets, and publication defaults., Any, Langfuse observability wrapper with allowlisted metadata and graceful fallback., Record allowlisted stage metadata without ever failing the research run., record_stage_trace()

### Community 36 - "et"
Cohesion: 0.19
Nodes (16): Admin-operated CLI for initial research, resume, and publication., ResearchRun, Any, Time-bounded incremental update entry point for Vercel., Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), Staged research workflow with durable checkpoints., Run or resume staged initial research in the admin environment. (+8 more)

### Community 37 - "ki"
Cohesion: 0.07
Nodes (11): dt, G(), ki, ni, tt, u(), vs(), X() (+3 more)

### Community 38 - "c"
Cohesion: 0.16
Nodes (3): gt, ie, ne()

### Community 39 - ".ko"
Cohesion: 0.19
Nodes (4): A(), c(), en(), f()

### Community 41 - ".Jp"
Cohesion: 0.14
Nodes (13): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+5 more)

### Community 42 - "Appendix B: Research stories code"
Cohesion: 0.08
Nodes (24): Appendix B: Research stories code, B1. Technical indicators and readings, B2. Fundamentals story, B3. Glossary additions, B4a. Tests: calculations, B4b. Tests: glossary, B5. Story content, B6a. Local schema (+16 more)

### Community 43 - "build_technical_snapshot"
Cohesion: 0.17
Nodes (17): compute_rsi(), atr_series(), build_technical_snapshot(), _date(), _human(), max_drawdown(), _money(), _pct() (+9 more)

### Community 44 - "SupabaseStorage"
Cohesion: 0.22
Nodes (6): hashlib, get_storage(), LocalStorage, safe_path(), StorageUnavailable, SupabaseStorage

### Community 45 - "ji"
Cohesion: 0.11
Nodes (4): bn, ji, qi(), T()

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

### Community 51 - ".i_"
Cohesion: 0.16
Nodes (5): ci(), hn(), ln(), rn(), tn()

### Community 53 - ".Fc"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

### Community 55 - "bn"
Cohesion: 0.06
Nodes (37): minLength, type, properties, minLength, type, anyOf, pattern, type (+29 more)

### Community 56 - "__init__.py"
Cohesion: 0.20
Nodes (13): Deterministic financial, technical, and commodity series calculations., adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX, Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split). (+5 more)

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 59 - ".ju"
Cohesion: 0.11
Nodes (18): hmac, Path, configure_app(), credential_version(), csrf_token(), has_cron_credential(), local_setup_allowed(), _request_is_loopback() (+10 more)

### Community 64 - "zt"
Cohesion: 0.08
Nodes (45): _parse_import_submission(), Decode optional .json upload or textarea and dispatch to v2 JSON or v1/legacy Ma, build_imported_story_charts_and_forecasts(), _is_safe_url(), make_asset_id(), make_identity_key(), normalize_stock_name(), _parse_pipe_table() (+37 more)

### Community 65 - "contracts.py"
Cohesion: 0.11
Nodes (13): Asset, Evidence, Forecast, Any, Quote, Typed data contracts and validation shared at the stock_analysis boundary., Report, Series (+5 more)

### Community 66 - "f"
Cohesion: 0.17
Nodes (16): openTerm(), post(), alpha(), barChart(), baseOptions(), colors(), cssVar(), drawAll() (+8 more)

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "analysis_repository.py"
Cohesion: 0.18
Nodes (27): create_research_request(), decide_research_request(), ensure_imported_stories_schema(), get_asset_bundle(), get_imported_story(), get_learning_progress(), _get_live_ticker_quote(), get_market_snapshot() (+19 more)

### Community 69 - ".br"
Cohesion: 0.15
Nodes (3): be(), It, yt

### Community 72 - "yt"
Cohesion: 0.10
Nodes (19): ACT I — THE BUSINESS, ACT II — THE NUMBERS, ACT III — THE MARKET, ACT IV — THE VERDICT, Bharat Rasayan Limited, Chapter 10: Both Sides, Scenarios & Watchlist, Chapter 11: Key Takeaways & Concept to Master, Chapter 12: Illustrative 1-Month Volatility Outlook (+11 more)

### Community 73 - ".O_"
Cohesion: 0.07
Nodes (34): minLength, type, properties, minLength, type, anyOf, pattern, type (+26 more)

### Community 74 - "gt"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Commission Book — Project Summary, Commission Rules (+3 more)

### Community 75 - "typing"
Cohesion: 0.24
Nodes (10): Horizon, evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome. (+2 more)

### Community 78 - "Appendix A: Dark theme code"
Cohesion: 0.17
Nodes (11): A1. Colour bridge codemod (`/tmp/dark_bridge_codemod.py`), A2. Dark stylesheet, A3. Finalise `style.css` (`/tmp/style_finalize.py`), A4. Theme controller, A5. Chart patch (`/tmp/chart_patch.py`), A6. `base.html`, A7. `settings.html`, A8. `web.py` (+3 more)

### Community 85 - "ft"
Cohesion: 0.06
Nodes (34): required, close, dii_pct, fii_pct, financial_from, financial_to, fixing, geography (+26 more)

### Community 86 - "Appendix C: Quality assurance"
Cohesion: 0.25
Nodes (7): Appendix C: Quality assurance, C1. Sample data, C1a. `qa_seed.py` (save as `/tmp/qa_seed.py`), C2. Two servers for comparison, C3. Dark audit (`/tmp/qa_dark_audit.py`), C4. Light-mode equivalence (`/tmp/qa_light_equivalence.py`), C5. Manual checklist (390 px phone and 1440 px desktop)

### Community 88 - "fundamentals.py"
Cohesion: 0.19
Nodes (13): build_fundamental_story(), build_peer_valuation_summary(), cagr(), _classify_position(), join_words(), _median_positive(), _pct_vs_median(), Any (+5 more)

### Community 89 - "os"
Cohesion: 0.12
Nodes (21): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., io, math, openpyxl, os, pathlib, aggregate_clients_sql(), payment_signer() (+13 more)

### Community 90 - "FixtureProvider"
Cohesion: 0.29
Nodes (4): Protocol, MarketDataProvider, Any, Provider adapters for stock_analysis.

### Community 92 - "analysis_market.py"
Cohesion: 0.19
Nodes (11): _complete_sessions(), Any, datetime, Refresh stored price snapshots for research stories. Called by the scheduler or, Drop today's candle while the Indian session is still open, so volume and close, refresh_market_snapshot(), api_daily_update(), Refresh public discovery links for published assets. (+3 more)

### Community 93 - ".m_"
Cohesion: 0.13
Nodes (4): ai(), Hi(), li(), oi

### Community 96 - "theme.js"
Cohesion: 0.50
Nodes (7): apply(), preference(), resolved(), setPreference(), syncControls(), theme(), writeCookie()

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
Cohesion: 0.08
Nodes (29): additionalProperties, required, type, required, asset, market, adjustment, category (+21 more)

### Community 104 - "upload.js"
Cohesion: 0.17
Nodes (24): addRow(), authorization(), checkRow(), commitSubmission(), csrfToken(), extractTrades(), goToStep(), handleFiles() (+16 more)

### Community 105 - "required"
Cohesion: 0.10
Nodes (24): additionalProperties, required, type, asset, market, adjustment, category, contract (+16 more)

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
Cohesion: 0.10
Nodes (21): minLength, type, additionalProperties, properties, type, chapter, minLength, minLength (+13 more)

### Community 114 - "story_view_model.py"
Cohesion: 0.18
Nodes (16): analysis_detail(), build_imported_story_view_model(), _build_market_from_v2(), _iso_to_utc_seconds(), Any, Shared view-model adapter for imported stories (v2 JSON, v1 Markdown, and legacy, Build the unified template context for both preview and published detail., _safe_divergence() (+8 more)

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
Cohesion: 0.12
Nodes (17): additionalProperties, properties, type, contract_spec, format, pattern, type, exclusiveMinimum (+9 more)

### Community 120 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 121 - "properties"
Cohesion: 0.12
Nodes (16): minLength, type, properties, minLength, type, answer, lesson, question (+8 more)

### Community 122 - "properties"
Cohesion: 0.13
Nodes (15): $ref, $ref, $ref, $ref, properties, $ref, $ref, $ref (+7 more)

### Community 123 - "required"
Cohesion: 0.14
Nodes (14): required, source, answer, blocks, date, id, publisher, question (+6 more)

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

### Community 128 - "gs"
Cohesion: 0.29
Nodes (4): gs(), qs(), Zs(), zt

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
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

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
Cohesion: 0.43
Nodes (7): high, low, open, dependencies, high, low, open

### Community 139 - "blocks"
Cohesion: 0.50
Nodes (4): items, minItems, type, blocks

### Community 140 - "datasets"
Cohesion: 0.50
Nodes (4): additionalProperties, required, type, datasets

### Community 141 - "blocks"
Cohesion: 0.50
Nodes (4): items, minItems, type, blocks

### Community 142 - "hook"
Cohesion: 0.67
Nodes (3): minLength, type, hook

### Community 143 - "hook"
Cohesion: 0.67
Nodes (3): minLength, type, hook

## Knowledge Gaps
- **628 isolated node(s):** `$schema`, `title`, `description`, `type`, `additionalProperties` (+623 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `yi()` connect `yi` to `pn`, `zi`, `c`, `.ko`, `lightweight-charts.js`, `ji`, `u`, `.i_`, `u`, `.Ot`, `.m_`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Why does `ki` connect `ki` to `pn`, `zi`, `zi`, `lightweight-charts.js`, `ps`, `lightweight-charts.js`, `an`, `ds`, `se`, `u`, `ht`, `yi`, `.Ot`, `.l`, `j`, `on`, `ks`, `.Ab`, `c`, `yn`, `c`, `.ko`, `ji`, `.od`, `.i_`, `f`, `.Bn`, `.m_`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Why does `an()` connect `an` to `c`, `pn`, `lightweight-charts.js`, `ps`, `lightweight-charts.js`, `ds`, `on`, `.i_`, `yi`, `.Ia`, `at`, `.l`, `lt`, `.m_`, `ks`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Path` and `secure_response()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `$schema`, `title`, `description` to the rest of the system?**
  _628 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.047207207207207204 - nodes in this community are weakly interconnected._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.08792270531400966 - nodes in this community are weakly interconnected._