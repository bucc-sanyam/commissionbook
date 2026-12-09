# Graph Report - Commission  (2026-12-09)

## Corpus Check
- 106 files · ~327,934 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2039 nodes · 4784 edges · 111 communities (65 shown, 46 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 96 edges (avg confidence: 0.61)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `51d0bcab`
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
- .Ia
- fundamentals.py
- os
- FixtureProvider
- gn
- analysis_market.py
- .m_
- .Fi
- ri
- theme.js
- .key
- xe
- et
- README.md
- nt
- kn
- k
- ResearchRequest
- ei
- graphify.md
- graphify.md
- __init__.py

## God Nodes (most connected - your core abstractions)
1. `ki` - 81 edges
2. `an()` - 68 edges
3. `sn()` - 65 edges
4. `f()` - 64 edges
5. `create_app()` - 59 edges
6. `get_db()` - 57 edges
7. `vn` - 57 edges
8. `ds()` - 55 edges
9. `yi()` - 49 edges
10. `ValidationError` - 43 edges

## Surprising Connections (you probably didn't know these)
- `refresh_market_snapshot()` --calls--> `build_technical_snapshot()`  [EXTRACTED]
  portal/backend/analysis_market.py → stock_analysis/calculations/technicals.py
- `create_research_request()` --calls--> `ResearchRequest`  [EXTRACTED]
  portal/backend/analysis_repository.py → stock_analysis/contracts.py
- `analysis_detail()` --calls--> `build_fundamental_price_divergence()`  [EXTRACTED]
  portal/backend/analysis_routes.py → stock_analysis/calculations/fundamentals.py
- `analysis_detail()` --calls--> `build_fundamental_story()`  [EXTRACTED]
  portal/backend/analysis_routes.py → stock_analysis/calculations/fundamentals.py
- `analysis_detail()` --calls--> `build_peer_valuation_summary()`  [EXTRACTED]
  portal/backend/analysis_routes.py → stock_analysis/calculations/fundamentals.py

## Import Cycles
- None detected.

## Communities (111 total, 46 thin omitted)

### Community 0 - "he"
Cohesion: 0.16
Nodes (3): gi(), he(), mi

### Community 1 - "web.py"
Cohesion: 0.06
Nodes (45): click, defusedxml_common, hmac, itsdangerous, openpyxl_cell_cell, openpyxl_styles, openpyxl_utils_exceptions, credential_version() (+37 more)

### Community 3 - "zi"
Cohesion: 0.09
Nodes (3): q(), ri, zi

### Community 4 - "zi"
Cohesion: 0.23
Nodes (6): bs(), hs(), ms(), ps, rs(), ws()

### Community 5 - "create_app"
Cohesion: 0.11
Nodes (3): ge(), O(), se()

### Community 6 - "lightweight-charts.js"
Cohesion: 0.10
Nodes (3): cs(), ds(), Ts()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (45): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+37 more)

### Community 9 - "ps"
Cohesion: 0.07
Nodes (5): Es, fs(), u(), X(), z()

### Community 10 - "lightweight-charts.js"
Cohesion: 0.06
Nodes (15): ae(), bt(), di(), E, ee(), ei, Fn, jt (+7 more)

### Community 11 - "an"
Cohesion: 0.07
Nodes (5): renderChartAndTable(), themeColors(), an(), li(), ss()

### Community 13 - "ValidationError"
Cohesion: 0.15
Nodes (26): hashlib, io, init_local(), get_storage(), LocalStorage, validate_image(), inspect_local(), migrate_local() (+18 more)

### Community 14 - "se"
Cohesion: 0.17
Nodes (24): addRow(), authorization(), checkRow(), commitSubmission(), csrfToken(), extractTrades(), goToStep(), handleFiles() (+16 more)

### Community 15 - "te"
Cohesion: 0.11
Nodes (15): datetime, decimal, flask, httpx, close_db(), complete_request(), Database, install_database() (+7 more)

### Community 16 - "prices.py"
Cohesion: 0.07
Nodes (35): concurrent_futures, functools, logging, Path, _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_stock_candles() (+27 more)

### Community 17 - "database.py"
Cohesion: 0.10
Nodes (23): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., json, openpyxl, os, pathlib, aggregate_clients_sql(), invalidate_stock_caches(), payment_signer() (+15 more)

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 23 - "analysis_routes.py"
Cohesion: 0.10
Nodes (26): analysis_detail(), analysis_glossary(), analysis_index(), api_calculate_term(), api_check_concept(), api_get_glossary(), api_save_learning_progress(), client_access_enabled() (+18 more)

### Community 26 - "ResearchStoryTests"
Cohesion: 0.24
Nodes (4): build_illustrative_outlook(), Zero-drift volatility scenarios, not a fitted forecasting model., ResearchStoryTests, synthetic_candles()

### Community 28 - "j"
Cohesion: 0.16
Nodes (6): bi(), fi(), pi(), ui(), vi(), wi()

### Community 29 - "on"
Cohesion: 0.13
Nodes (5): as(), ls(), on, ut, wt()

### Community 30 - "ks"
Cohesion: 0.10
Nodes (3): Cn, ks, xs()

### Community 31 - ".Ab"
Cohesion: 0.14
Nodes (3): j, qt, xi

### Community 33 - "c"
Cohesion: 0.13
Nodes (5): Pe(), qn(), R(), xn(), Zn

### Community 34 - "push.py"
Cohesion: 0.20
Nodes (8): _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), MarketTests, Session

### Community 35 - "yn"
Cohesion: 0.09
Nodes (8): dt, G(), H, Hi(), ki, L, vs(), yn

### Community 36 - "et"
Cohesion: 0.13
Nodes (15): main(), Admin-operated CLI for initial research, resume, and publication., AnalysisConfig, Configuration for stock_analysis workflows, budgets, and publication defaults., Staged research workflow with durable checkpoints., Run or resume staged initial research in the admin environment., run_initial_research(), Any (+7 more)

### Community 37 - "ki"
Cohesion: 0.12
Nodes (5): ft(), ni, tt, y(), _()

### Community 39 - ".ko"
Cohesion: 0.21
Nodes (6): en(), f(), hn(), ln(), rn(), tn()

### Community 41 - ".Jp"
Cohesion: 0.15
Nodes (12): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+4 more)

### Community 42 - "Appendix B: Research stories code"
Cohesion: 0.08
Nodes (24): Appendix B: Research stories code, B1. Technical indicators and readings, B2. Fundamentals story, B3. Glossary additions, B4a. Tests: calculations, B4b. Tests: glossary, B5. Story content, B6a. Local schema (+16 more)

### Community 43 - "build_technical_snapshot"
Cohesion: 0.18
Nodes (16): atr_series(), build_technical_snapshot(), _date(), _human(), max_drawdown(), _money(), _pct(), Any (+8 more)

### Community 44 - "SupabaseStorage"
Cohesion: 0.30
Nodes (3): safe_path(), StorageUnavailable, SupabaseStorage

### Community 45 - "ji"
Cohesion: 0.12
Nodes (4): bn, ji, qi(), T()

### Community 46 - "z"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 47 - ".Hs"
Cohesion: 0.11
Nodes (7): be(), gs(), gt, It, qs(), Zs(), zt

### Community 48 - "Dark theme rebuild, research stories and site upgrades"
Cohesion: 0.05
Nodes (43): 0.1 What you are building, 0.2 Golden rules, 0.3 Environment and commands (run from the repository root), 0.4 Definition of done, 0. Read this first, 1. Owner decisions (defaults already applied in this plan), 2.1 Dark theme: why it looks broken, 2.2 Light theme (kept as is) (+35 more)

### Community 49 - "vercel.json"
Cohesion: 0.29
Nodes (6): bom1, builds, crons, regions, routes, version

### Community 52 - "AnalysisStore"
Cohesion: 0.35
Nodes (4): AnalysisStore, Any, File-backed transactional store for runs, checkpoints, and published pointers., TestWorkflowAndUpdates

### Community 53 - ".Fc"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

### Community 56 - "__init__.py"
Cohesion: 0.20
Nodes (14): Deterministic financial, technical, and commodity series calculations., adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX (+6 more)

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 59 - ".ju"
Cohesion: 0.08
Nodes (38): get_db(), apply_sale_fifo(), dec(), effective_rule(), enrich(), funds_by_client(), get_alias_mapping(), get_client() (+30 more)

### Community 60 - "lt"
Cohesion: 0.15
Nodes (3): lt(), un(), we

### Community 64 - "zt"
Cohesion: 0.11
Nodes (20): edit_imported_story(), import_stock_analysis(), _is_safe_url(), make_asset_id(), make_identity_key(), normalize_stock_name(), _parse_pipe_table(), parse_stock_story_markdown() (+12 more)

### Community 65 - "contracts.py"
Cohesion: 0.12
Nodes (11): Asset, Evidence, Forecast, Any, Quote, Typed data contracts and validation shared at the stock_analysis boundary., Report, Series (+3 more)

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
Cohesion: 0.18
Nodes (3): ai(), c(), Ce()

### Community 72 - "yt"
Cohesion: 0.10
Nodes (19): ACT I — THE BUSINESS, ACT II — THE NUMBERS, ACT III — THE MARKET, ACT IV — THE VERDICT, Bharat Rasayan Limited, Chapter 10: Both Sides, Scenarios & Watchlist, Chapter 11: Key Takeaways & Concept to Master, Chapter 12: Illustrative 1-Month Volatility Outlook (+11 more)

### Community 74 - "gt"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Commission Book — Project Summary, Commission Rules (+3 more)

### Community 75 - "typing"
Cohesion: 0.22
Nodes (11): Horizon, evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome. (+3 more)

### Community 78 - "Appendix A: Dark theme code"
Cohesion: 0.17
Nodes (11): A1. Colour bridge codemod (`/tmp/dark_bridge_codemod.py`), A2. Dark stylesheet, A3. Finalise `style.css` (`/tmp/style_finalize.py`), A4. Theme controller, A5. Chart patch (`/tmp/chart_patch.py`), A6. `base.html`, A7. `settings.html`, A8. `web.py` (+3 more)

### Community 86 - "Appendix C: Quality assurance"
Cohesion: 0.25
Nodes (7): Appendix C: Quality assurance, C1. Sample data, C1a. `qa_seed.py` (save as `/tmp/qa_seed.py`), C2. Two servers for comparison, C3. Dark audit (`/tmp/qa_dark_audit.py`), C4. Light-mode equivalence (`/tmp/qa_light_equivalence.py`), C5. Manual checklist (390 px phone and 1440 px desktop)

### Community 88 - "fundamentals.py"
Cohesion: 0.12
Nodes (18): build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words(), _median_positive() (+10 more)

### Community 90 - "FixtureProvider"
Cohesion: 0.27
Nodes (6): Protocol, FixtureProvider, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback., Provider adapters for stock_analysis.

### Community 92 - "analysis_market.py"
Cohesion: 0.16
Nodes (13): math, _complete_sessions(), Any, datetime, Refresh stored price snapshots for research stories. Called by the scheduler or, Drop today's candle while the Indian session is still open, so volume and close, refresh_market_snapshot(), api_daily_update() (+5 more)

### Community 96 - "theme.js"
Cohesion: 0.50
Nodes (7): apply(), preference(), resolved(), setPreference(), syncControls(), theme(), writeCookie()

### Community 97 - ".key"
Cohesion: 0.53
Nodes (4): drawDonut(), drawEarnings(), monthLabel(), svgElement()

### Community 106 - "ResearchRequest"
Cohesion: 0.17
Nodes (9): ResearchRequest, ResearchRun, Any, Time-bounded incremental update entry point for Vercel., Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), Durable job leases, idempotent runs, checkpoints, and atomic publication., Phase 1 unit tests for contracts and pilot fixtures. (+1 more)

## Knowledge Gaps
- **167 isolated node(s):** `name`, `short_name`, `start_url`, `display`, `background_color` (+162 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ki` connect `yn` to `pn`, `zi`, `zi`, `create_app`, `lightweight-charts.js`, `ps`, `lightweight-charts.js`, `an`, `ds`, `u`, `ht`, `yi`, `.l`, `j`, `ks`, `.Ab`, `c`, `ki`, `c`, `.ko`, `ji`, `.od`, `.i_`, `lt`, `f`, `.Bn`, `.O_`, `os`, `k`, `ei`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Why does `yi()` connect `yi` to `yn`, `.br`, `c`, `.ko`, `oi`, `lightweight-charts.js`, `ei`, `an`, `ji`, `.Fi`, `ft`, `bn`, `.Ot`, `.Ii`, `ks`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Why does `sn()` connect `.Ou` to `he`, `et`, `.ju`, `.ko`, `.O_`, `lightweight-charts.js`, `ei`, `ds`, `ps`, `.Ia`, `at`, `.Fi`, `mn`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Path` and `secure_response()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `name`, `short_name`, `start_url` to the rest of the system?**
  _167 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06095791001451379 - nodes in this community are weakly interconnected._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.10338680926916222 - nodes in this community are weakly interconnected._