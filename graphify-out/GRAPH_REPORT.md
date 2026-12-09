# Graph Report - Commission  (2026-12-09)

## Corpus Check
- 101 files · ~312,064 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1981 nodes · 4685 edges · 112 communities (60 shown, 52 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 101 edges (avg confidence: 0.62)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `edf1d35d`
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
- .Nu
- fundamentals.py
- d
- FixtureProvider
- gn
- analysis_market.py
- .m_
- ri
- theme.js
- format_ist
- ThemeTests
- et
- README.md
- .od
- ci
- renderChartAndTable
- k
- ResearchRequest
- ei
- ys
- graphify.md
- graphify.md
- __init__.py

## God Nodes (most connected - your core abstractions)
1. `ki` - 81 edges
2. `an()` - 68 edges
3. `sn()` - 65 edges
4. `f()` - 64 edges
5. `vn` - 57 edges
6. `create_app()` - 56 edges
7. `ds()` - 55 edges
8. `get_db()` - 54 edges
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

## Communities (112 total, 52 thin omitted)

### Community 0 - "he"
Cohesion: 0.16
Nodes (5): gi(), he(), mi, Vt(), wn()

### Community 1 - "web.py"
Cohesion: 0.05
Nodes (77): click, defusedxml_common, itsdangerous, openpyxl, openpyxl_cell_cell, openpyxl_styles, openpyxl_utils_exceptions, client_access_enabled() (+69 more)

### Community 3 - "zi"
Cohesion: 0.07
Nodes (16): alpha(), barChart(), baseOptions(), colors(), cssVar(), drawAll(), drawFundamentals(), drawOutlook() (+8 more)

### Community 4 - "zi"
Cohesion: 0.22
Nodes (7): bs(), gs(), hs(), ms(), ps, rs(), ws()

### Community 5 - "create_app"
Cohesion: 0.10
Nodes (18): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., hashlib, hmac, Path, configure_app(), csrf_token(), has_cron_credential(), local_setup_allowed() (+10 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.09
Nodes (4): cs(), ds(), fs(), Ts()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (46): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+38 more)

### Community 10 - "lightweight-charts.js"
Cohesion: 0.06
Nodes (14): ae(), bt(), di(), E, ee(), H, jt, le() (+6 more)

### Community 13 - "ValidationError"
Cohesion: 0.18
Nodes (20): LocalStorage, validate_image(), inspect_local(), Explicit, preflighted migration from a read-only SQLite source to an empty cloud, client_name(), identifier(), number(), rule_values() (+12 more)

### Community 14 - "se"
Cohesion: 0.06
Nodes (28): ge(), O(), se(), xe, addRow(), authorization(), checkRow(), commitSubmission() (+20 more)

### Community 15 - "te"
Cohesion: 0.16
Nodes (7): close_db(), complete_request(), Database, install_database(), _params(), Result, _row()

### Community 16 - "prices.py"
Cohesion: 0.08
Nodes (30): concurrent_futures, _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_stock_candles(), fetch_stock_quote(), format_ist_timestamp(), get_all_held_stocks() (+22 more)

### Community 17 - "database.py"
Cohesion: 0.12
Nodes (25): datetime, decimal, flask, httpx, io, json, os, pathlib (+17 more)

### Community 19 - "ht"
Cohesion: 0.10
Nodes (3): A(), ht, qn()

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 22 - "TestAnalysisPortal"
Cohesion: 0.18
Nodes (3): payment_signer(), AccessTests, TestAnalysisPortal

### Community 23 - "analysis_routes.py"
Cohesion: 0.09
Nodes (28): functools, analysis_detail(), analysis_glossary(), analysis_index(), api_calculate_term(), api_check_concept(), api_get_glossary(), api_save_learning_progress() (+20 more)

### Community 24 - "u"
Cohesion: 0.11
Nodes (4): I, ni, st, u()

### Community 26 - "ResearchStoryTests"
Cohesion: 0.24
Nodes (4): build_illustrative_outlook(), Zero-drift volatility scenarios, not a fitted forecasting model., ResearchStoryTests, synthetic_candles()

### Community 28 - "j"
Cohesion: 0.20
Nodes (5): bi(), fi(), ui(), vi(), wi()

### Community 29 - "on"
Cohesion: 0.15
Nodes (4): as(), on, ut, wt()

### Community 31 - ".Ab"
Cohesion: 0.14
Nodes (3): j, qt, xi

### Community 33 - "c"
Cohesion: 0.12
Nodes (6): ai(), c(), kn, li(), Pe(), R()

### Community 34 - "push.py"
Cohesion: 0.20
Nodes (8): _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), MarketTests, Session

### Community 36 - "et"
Cohesion: 0.13
Nodes (16): logging, api_daily_update(), Refresh public discovery links for published assets., main(), Admin-operated CLI for initial research, resume, and publication., Staged research workflow with durable checkpoints., Run or resume staged initial research in the admin environment., run_initial_research() (+8 more)

### Community 37 - "ki"
Cohesion: 0.08
Nodes (7): dt, G(), ki, os(), vs(), xn(), _()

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
Cohesion: 0.34
Nodes (3): safe_path(), StorageUnavailable, SupabaseStorage

### Community 46 - "z"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 48 - "Dark theme rebuild, research stories and site upgrades"
Cohesion: 0.05
Nodes (43): 0.1 What you are building, 0.2 Golden rules, 0.3 Environment and commands (run from the repository root), 0.4 Definition of done, 0. Read this first, 1. Owner decisions (defaults already applied in this plan), 2.1 Dark theme: why it looks broken, 2.2 Light theme (kept as is) (+35 more)

### Community 49 - "vercel.json"
Cohesion: 0.29
Nodes (6): bom1, builds, crons, regions, routes, version

### Community 51 - ".i_"
Cohesion: 0.31
Nodes (4): hn(), ln(), rn(), tn()

### Community 52 - "AnalysisStore"
Cohesion: 0.26
Nodes (8): ResearchRun, Any, Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), AnalysisStore, Any, File-backed transactional store for runs, checkpoints, and published pointers., TestWorkflowAndUpdates

### Community 53 - ".Fc"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

### Community 56 - "__init__.py"
Cohesion: 0.20
Nodes (14): Deterministic financial, technical, and commodity series calculations., adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX (+6 more)

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 62 - "at"
Cohesion: 0.10
Nodes (8): drawDonut(), drawEarnings(), monthLabel(), svgElement(), at, In, qs(), Zn

### Community 65 - "contracts.py"
Cohesion: 0.12
Nodes (12): Asset, Evidence, Forecast, Any, Quote, Typed data contracts and validation shared at the stock_analysis boundary., Report, Series (+4 more)

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "analysis_repository.py"
Cohesion: 0.25
Nodes (21): create_research_request(), decide_research_request(), get_asset_bundle(), get_learning_progress(), _get_live_ticker_quote(), get_market_snapshot(), list_assets(), list_research_requests() (+13 more)

### Community 74 - "gt"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Commission Book — Project Summary, Commission Rules (+3 more)

### Community 75 - "typing"
Cohesion: 0.22
Nodes (11): Horizon, evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome. (+3 more)

### Community 78 - "Appendix A: Dark theme code"
Cohesion: 0.17
Nodes (11): A1. Colour bridge codemod (`/tmp/dark_bridge_codemod.py`), A2. Dark stylesheet, A3. Finalise `style.css` (`/tmp/style_finalize.py`), A4. Theme controller, A5. Chart patch (`/tmp/chart_patch.py`), A6. `base.html`, A7. `settings.html`, A8. `web.py` (+3 more)

### Community 85 - "ft"
Cohesion: 0.14
Nodes (4): ft(), gt, tt, y()

### Community 86 - "Appendix C: Quality assurance"
Cohesion: 0.25
Nodes (7): Appendix C: Quality assurance, C1. Sample data, C1a. `qa_seed.py` (save as `/tmp/qa_seed.py`), C2. Two servers for comparison, C3. Dark audit (`/tmp/qa_dark_audit.py`), C4. Light-mode equivalence (`/tmp/qa_light_equivalence.py`), C5. Manual checklist (390 px phone and 1440 px desktop)

### Community 88 - "fundamentals.py"
Cohesion: 0.12
Nodes (18): build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words(), _median_positive() (+10 more)

### Community 89 - "d"
Cohesion: 0.25
Nodes (3): Ce(), d(), v()

### Community 90 - "FixtureProvider"
Cohesion: 0.27
Nodes (6): Protocol, FixtureProvider, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback., Provider adapters for stock_analysis.

### Community 92 - "analysis_market.py"
Cohesion: 0.21
Nodes (10): math, _complete_sessions(), Any, datetime, Refresh stored price snapshots for research stories. Called by the scheduler or, Drop today's candle while the Indian session is still open, so volume and close, refresh_market_snapshot(), refresh_market() (+2 more)

### Community 96 - "theme.js"
Cohesion: 0.50
Nodes (7): apply(), preference(), resolved(), setPreference(), syncControls(), theme(), writeCookie()

### Community 97 - "format_ist"
Cohesion: 0.50
Nodes (4): format_ist(), parse_utc_datetime(), Parse any datetime, string, or timestamp into a timezone-aware UTC datetime., Format UTC timestamp to IST in various formats:     - chip: '09:20 AM' if today,

### Community 105 - "k"
Cohesion: 0.16
Nodes (5): openTerm(), post(), b(), k, S()

## Knowledge Gaps
- **153 isolated node(s):** `name`, `short_name`, `start_url`, `display`, `background_color` (+148 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **52 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ki` connect `ki` to `pn`, `zi`, `zi`, `lightweight-charts.js`, `ps`, `lightweight-charts.js`, `an`, `ds`, `se`, `u`, `ht`, `yi`, `u`, `j`, `ks`, `.Ab`, `yn`, `c`, `.ko`, `.od`, `.i_`, `bn`, `at`, `f`, `.Bn`, `.O_`, `ft`, `.m_`, `ri`, `k`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Why does `sn()` connect `.Ou` to `he`, `f`, `.Cu`, `yt`, `ps`, `lightweight-charts.js`, `.i_`, `.Nu`, `.Ot`, `.ju`, `.Fi`, `mn`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Why does `yi()` connect `yi` to `.br`, `c`, `ci`, `oi`, `lightweight-charts.js`, `an`, `ji`, `.i_`, `vn`, `ht`, `d`, `.Ii`, `.Ot`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **What connects `name`, `short_name`, `start_url` to the rest of the system?**
  _153 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.047619047619047616 - nodes in this community are weakly interconnected._
- **Should `zi` be split into smaller, more focused modules?**
  _Cohesion score 0.07207792207792207 - nodes in this community are weakly interconnected._
- **Should `create_app` be split into smaller, more focused modules?**
  _Cohesion score 0.10317460317460317 - nodes in this community are weakly interconnected._