# Graph Report - commissionbook-master  (2026-12-08)

## Corpus Check
- 106 files · ~198,535 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 4, .woff2 2)

## Summary
- 2076 nodes · 5196 edges · 105 communities (54 shown, 51 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 110 edges (avg confidence: 0.67)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- .Ot
- dec
- pn
- zi
- zi
- credential_version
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
- TestAnalysisPortal
- u
- ht
- yi
- app.js
- graph.py
- analysis_routes.py
- .ko
- sync_client_holdings_from_trades
- test_research_stories.py
- .l
- j
- os
- ks
- .Ab
- .qt
- .i_
- push.py
- et
- ki
- c
- ht
- N
- .Jp
- Appendix B: Research stories code
- build_technical_snapshot
- test_research_stories.py
- ji
- z
- .Hs
- Dark theme rebuild, research stories and site upgrades
- vercel.json
- .od
- analysis-story.js
- AnalysisStore
- .Fc
- ct
- bn
- metrics.py
- .Ou
- Commission Book
- Hi
- f
- .Ii
- at
- d
- ci
- contracts.py
- .Gn
- .l
- analysis_repository.py
- ResearchRun
- .Bn
- yt
- glossary.py
- gt
- evaluator.py
- AGENTS.md
- Alder & Vane redesign brief
- Appendix A: Dark theme code
- AGENTS.md
- README.md
- vn
- _
- Appendix C: Quality assurance
- test_story_calculations.py
- .constructor
- base.py
- gn
- analysis_market.py
- AccessTests
- SubmissionTests
- et
- theme.js
- create_app
- TechnicalsTests
- dashboard.js
- README.md
- ti
- 017_analysis_market_snapshots.sql
- analysis-forecast.js
- analysis-glossary.js

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 154 edges
2. `get_db()` - 127 edges
3. `ki` - 81 edges
4. `an()` - 68 edges
5. `ValidationError` - 66 edges
6. `sn()` - 65 edges
7. `f()` - 64 edges
8. `vn` - 57 edges
9. `ds()` - 55 edges
10. `yi()` - 49 edges

## Surprising Connections (you probably didn't know these)
- `4.4 Data and honesty rules` --references--> `build_technical_snapshot()`  [INFERRED]
  portal/plans/dark-theme-and-research-stories/PLAN.md → stock_analysis/calculations/technicals.py
- `4.4 Data and honesty rules` --references--> `build_fundamental_story()`  [INFERRED]
  portal/plans/dark-theme-and-research-stories/PLAN.md → stock_analysis/calculations/fundamentals.py
- `Portfolio & Holding Dynamics` --references--> `apply_sale_fifo()`  [INFERRED]
  portal/PROJECT_SUMMARY.md → portal/backend/web.py
- `B1. Technical indicators and readings` --references--> `atr_series()`  [INFERRED]
  portal/plans/dark-theme-and-research-stories/APPENDIX_B_RESEARCH_STORIES.md → stock_analysis/calculations/technicals.py
- `B1. Technical indicators and readings` --references--> `max_drawdown()`  [INFERRED]
  portal/plans/dark-theme-and-research-stories/APPENDIX_B_RESEARCH_STORIES.md → stock_analysis/calculations/technicals.py

## Import Cycles
- None detected.

## Communities (105 total, 51 thin omitted)

### Community 0 - ".Ot"
Cohesion: 0.15
Nodes (4): gi(), he(), nn(), Vt()

### Community 1 - "dec"
Cohesion: 0.10
Nodes (32): format_ist_timestamp(), get_cached_prices(), aggregate_clients_sql(), charts_view(), client_detail(), client_pay(), client_portal(), clients_list() (+24 more)

### Community 3 - "zi"
Cohesion: 0.06
Nodes (6): L, q(), ri, yn, zi, Zs()

### Community 4 - "zi"
Cohesion: 0.16
Nodes (8): bs(), gs(), hs(), ms(), ps, rs(), ws(), zt

### Community 5 - "credential_version"
Cohesion: 0.08
Nodes (39): configure_app(), credential_version(), csrf_token(), has_cron_credential(), local_setup_allowed(), _request_is_loopback(), require_csrf(), secure_response() (+31 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.10
Nodes (3): cs(), ds(), Ts()

### Community 7 - "trade_parser.py"
Cohesion: 0.10
Nodes (36): _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders(), _extract_records() (+28 more)

### Community 10 - "lightweight-charts.js"
Cohesion: 0.05
Nodes (17): ae(), bt(), di(), dt, E, ee(), ei, H (+9 more)

### Community 13 - "ValidationError"
Cohesion: 0.10
Nodes (33): init_local(), LocalStorage, safe_path(), StorageUnavailable, SupabaseStorage, validate_image(), inspect_local(), migrate_local() (+25 more)

### Community 14 - "se"
Cohesion: 0.06
Nodes (28): ge(), O(), se(), xe, addRow(), authorization(), checkRow(), commitSubmission() (+20 more)

### Community 15 - "te"
Cohesion: 0.17
Nodes (4): Database, _params(), Result, _row()

### Community 16 - "prices.py"
Cohesion: 0.05
Nodes (19): close_db(), complete_request(), install_database(), _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_stock_candles(), fetch_stock_quote() (+11 more)

### Community 19 - "ht"
Cohesion: 0.10
Nodes (3): A(), ht, st

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 23 - "analysis_routes.py"
Cohesion: 0.17
Nodes (22): get_learning_progress(), admin_only_required(), wrapper(), admin_or_client_required(), wrapper(), analysis_detail(), analysis_glossary(), analysis_index() (+14 more)

### Community 25 - "sync_client_holdings_from_trades"
Cohesion: 0.17
Nodes (32): invalidate_prices_cache(), apply_sale_fifo(), _fetch_cs_rows(), _fetch_open_lots(), admin_save_stock_alias(), chart_delete_stock(), client_merge(), client_mismatch_fix() (+24 more)

### Community 28 - "j"
Cohesion: 0.11
Nodes (7): bi(), fi(), mi, pi(), ui(), vi(), wi()

### Community 29 - "os"
Cohesion: 0.17
Nodes (4): as(), on, ut, wt()

### Community 30 - "ks"
Cohesion: 0.06
Nodes (9): Cn, fs(), I, ii, ks, ls(), u(), X() (+1 more)

### Community 31 - ".Ab"
Cohesion: 0.14
Nodes (3): j, qt, xi

### Community 33 - ".i_"
Cohesion: 0.27
Nodes (4): hn(), ln(), rn(), tn()

### Community 34 - "push.py"
Cohesion: 0.15
Nodes (11): _decode_key(), push_endpoint(), PushSession, send_notifications(), subscription_info(), admin_push_test(), portal_push_status(), portal_push_subscribe() (+3 more)

### Community 36 - "et"
Cohesion: 0.20
Nodes (4): main(), run_initial_research(), read_mcx_gold_bhavcopy(), TestCliTools

### Community 37 - "ki"
Cohesion: 0.12
Nodes (4): G(), ki, os(), vs()

### Community 39 - "ht"
Cohesion: 0.09
Nodes (8): c(), kn, Pe(), qn(), qs(), R(), xn(), Zn

### Community 41 - ".Jp"
Cohesion: 0.15
Nodes (12): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+4 more)

### Community 42 - "Appendix B: Research stories code"
Cohesion: 0.09
Nodes (22): Appendix B: Research stories code, B2. Fundamentals story, B3. Glossary additions, B4a. Tests: calculations, B4b. Tests: glossary, B5. Story content, B6a. Local schema, B6b. Supabase migration (+14 more)

### Community 43 - "build_technical_snapshot"
Cohesion: 0.19
Nodes (12): B1. Technical indicators and readings, atr_series(), build_technical_snapshot(), _date(), _human(), max_drawdown(), _money(), _pct() (+4 more)

### Community 46 - "z"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 47 - ".Hs"
Cohesion: 0.14
Nodes (3): be(), gt, It

### Community 48 - "Dark theme rebuild, research stories and site upgrades"
Cohesion: 0.05
Nodes (41): 0.1 What you are building, 0.2 Golden rules, 0.3 Environment and commands (run from the repository root), 0.4 Definition of done, 0. Read this first, 1. Owner decisions (defaults already applied in this plan), 2.1 Dark theme: why it looks broken, 2.2 Light theme (kept as is) (+33 more)

### Community 49 - "vercel.json"
Cohesion: 0.29
Nodes (6): bom1, builds, crons, regions, routes, version

### Community 51 - "analysis-story.js"
Cohesion: 0.28
Nodes (13): alpha(), barChart(), baseOptions(), colors(), cssVar(), drawAll(), drawFundamentals(), drawOutlook() (+5 more)

### Community 52 - "AnalysisStore"
Cohesion: 0.21
Nodes (4): utc_now_iso(), run_bounded_daily_updates(), AnalysisStore, TestWorkflowAndUpdates

### Community 53 - ".Fc"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

### Community 56 - "metrics.py"
Cohesion: 0.20
Nodes (7): adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), select_mcx_contract(), TestCalculations

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 62 - "at"
Cohesion: 0.15
Nodes (3): at, Fn, In

### Community 63 - "d"
Cohesion: 0.13
Nodes (6): d(), mn, us(), v(), wn(), ys()

### Community 65 - "contracts.py"
Cohesion: 0.14
Nodes (8): Asset, Evidence, Forecast, Quote, Report, Series, _build_observed_quotes(), _make_forecasts()

### Community 66 - ".Gn"
Cohesion: 0.11
Nodes (3): b(), S(), ss()

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "analysis_repository.py"
Cohesion: 0.19
Nodes (16): create_research_request(), decide_research_request(), get_asset_bundle(), _get_live_ticker_quote(), get_market_snapshot(), list_assets(), list_research_requests(), _load_state() (+8 more)

### Community 73 - "glossary.py"
Cohesion: 0.17
Nodes (8): GlossaryEntry, LearningProgress, evaluate_calculator(), evaluate_concept_check(), get_glossary_entry(), list_glossary_entries(), pick_daily_concept(), StoryGlossaryTests

### Community 74 - "gt"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Commission Book — Project Summary, Commission Rules (+3 more)

### Community 75 - "evaluator.py"
Cohesion: 0.22
Nodes (3): evaluate_forecast_outcome(), historical_return_baseline(), resolve_target_date()

### Community 78 - "Appendix A: Dark theme code"
Cohesion: 0.17
Nodes (11): A1. Colour bridge codemod (`/tmp/dark_bridge_codemod.py`), A2. Dark stylesheet, A3. Finalise `style.css` (`/tmp/style_finalize.py`), A4. Theme controller, A5. Chart patch (`/tmp/chart_patch.py`), A6. `base.html`, A7. `settings.html`, A8. `web.py` (+3 more)

### Community 85 - "_"
Cohesion: 0.12
Nodes (4): ft(), ni, tt, _()

### Community 86 - "Appendix C: Quality assurance"
Cohesion: 0.25
Nodes (7): Appendix C: Quality assurance, C1. Sample data, C1a. `qa_seed.py` (save as `/tmp/qa_seed.py`), C2. Two servers for comparison, C3. Dark audit (`/tmp/qa_dark_audit.py`), C4. Light-mode equivalence (`/tmp/qa_light_equivalence.py`), C5. Manual checklist (390 px phone and 1440 px desktop)

### Community 88 - "test_story_calculations.py"
Cohesion: 0.30
Nodes (5): build_fundamental_story(), cagr(), join_words(), _ratio(), FundamentalsTests

### Community 92 - "analysis_market.py"
Cohesion: 0.13
Nodes (4): build_illustrative_outlook(), _complete_sessions(), refresh_market_snapshot(), 8. Risks, pitfalls and troubleshooting

### Community 96 - "theme.js"
Cohesion: 0.50
Nodes (7): apply(), preference(), resolved(), setPreference(), syncControls(), theme(), writeCookie()

### Community 97 - "create_app"
Cohesion: 0.07
Nodes (52): get_db(), safe_redirect_target(), get_storage(), create_app(), admin_delete_stock_alias(), alert_delete(), alert_toggle(), alerts_list() (+44 more)

### Community 99 - "dashboard.js"
Cohesion: 0.70
Nodes (4): drawDonut(), drawEarnings(), monthLabel(), svgElement()

## Knowledge Gaps
- **1 isolated node(s):** `bom1`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 549 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **51 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vn` connect `vn` to `.Ot`, `.i_`, `pn`, `lightweight-charts.js`, `an`, `bn`, `.ko`, `.l`, `.Ii`, `d`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `.start()` and `database_conflict()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `bom1` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dec` be split into smaller, more focused modules?**
  _Cohesion score 0.09725158562367865 - nodes in this community are weakly interconnected._
- **Why does `get_db()` connect `create_app` to `dec`, `push.py`, `analysis_repository.py`, `credential_version`, `N`, `test_research_stories.py`, `ValidationError`, `te`, `prices.py`, `TestAnalysisPortal`, `sync_client_holdings_from_trades`, `test_research_stories.py`, `AccessTests`, `SubmissionTests`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `ValidationError` (e.g. with `PushSession` and `LocalStorage`) actually correct?**
  _`ValidationError` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.09988385598141696 - nodes in this community are weakly interconnected._