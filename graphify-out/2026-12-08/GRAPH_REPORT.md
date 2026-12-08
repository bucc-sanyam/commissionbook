# Graph Report - Commission  (2026-12-08)

## Corpus Check
- 84 files · ~259,075 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1716 nodes · 4121 edges · 84 communities (46 shown, 38 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 92 edges (avg confidence: 0.61)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `02e790fc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- sn
- f
- pn
- se
- zi
- web.py
- lightweight-charts.js
- trade_parser.py
- ht
- ps
- Es
- Ns
- ds
- ki
- an
- te
- prices.py
- get_db
- u
- bn
- SupabaseStorage
- app.js
- ye
- yi
- apply_sale_fifo
- ks
- create_app
- mi
- j
- .Gn
- at
- .Ab
- .qt
- on
- .St
- .ob
- et
- oi
- c
- .Oc
- N
- .Jp
- .Hs
- .p
- yn
- S
- z
- .Ii
- manifest.json
- vercel.json
- .od
- ci
- gn
- .Fc
- ct
- kt
- ti
- Commission Book
- format_ist
- graphify.md
- graphify.md
- sw.js
- .br
- .l
- qt
- ei
- di
- .Bn
- SubmissionTests
- gt
- ci
- AGENTS.md
- Alder & Vane redesign brief
- __init__.py
- __init__.py
- AGENTS.md
- __init__.py
- README.md
- base.py
- config.py
- theme.js
- analysis.js
- README.md

## God Nodes (most connected - your core abstractions)
1. `ki` - 81 edges
2. `an()` - 68 edges
3. `sn()` - 65 edges
4. `f()` - 64 edges
5. `vn` - 57 edges
6. `ds()` - 55 edges
7. `create_app()` - 51 edges
8. `yi()` - 49 edges
9. `get_db()` - 47 edges
10. `ValidationError` - 43 edges

## Surprising Connections (you probably didn't know these)
- `create_research_request()` --calls--> `ResearchRequest`  [EXTRACTED]
  portal/backend/analysis_repository.py → stock_analysis/contracts.py
- `decide_research_request()` --calls--> `utc_now_iso()`  [EXTRACTED]
  portal/backend/analysis_repository.py → stock_analysis/contracts.py
- `upsert_learning_progress()` --calls--> `utc_now_iso()`  [EXTRACTED]
  portal/backend/analysis_repository.py → stock_analysis/contracts.py
- `save_public_news()` --calls--> `utc_now_iso()`  [EXTRACTED]
  portal/backend/analysis_repository.py → stock_analysis/contracts.py
- `api_calculate_term()` --calls--> `evaluate_calculator()`  [EXTRACTED]
  portal/backend/analysis_routes.py → stock_analysis/learning/glossary.py

## Import Cycles
- None detected.

## Communities (84 total, 38 thin omitted)

### Community 0 - "sn"
Cohesion: 0.06
Nodes (10): en(), f(), hn(), ln(), nn(), rn(), si, ti (+2 more)

### Community 1 - "f"
Cohesion: 0.05
Nodes (68): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., get_db(), credential_version(), admin_credentials(), aggregate_clients_sql(), apply_sale_fifo(), authorize_upload(), dec() (+60 more)

### Community 2 - "pn"
Cohesion: 0.06
Nodes (7): lt(), on, pn, un(), we, wt(), ys()

### Community 3 - "se"
Cohesion: 0.07
Nodes (4): ge(), se(), xe, zi

### Community 4 - "zi"
Cohesion: 0.10
Nodes (14): drawEarnings(), monthLabel(), svgElement(), bs(), gs(), hs(), ms(), ps (+6 more)

### Community 5 - "web.py"
Cohesion: 0.24
Nodes (9): configure_app(), csrf_token(), has_cron_credential(), local_setup_allowed(), _request_is_loopback(), require_csrf(), safe_redirect_target(), secure_response() (+1 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.08
Nodes (5): cs(), ds(), fs(), Ts(), xs()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (45): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+37 more)

### Community 10 - "Es"
Cohesion: 0.06
Nodes (14): ae(), bt(), di(), E, ee(), ei, Fn, jt (+6 more)

### Community 13 - "ki"
Cohesion: 0.18
Nodes (22): Path, get_storage(), LocalStorage, validate_image(), inspect_local(), migrate_local(), Explicit, preflighted migration from a read-only SQLite source to an empty cloud, client_name() (+14 more)

### Community 14 - "an"
Cohesion: 0.17
Nodes (24): addRow(), authorization(), checkRow(), commitSubmission(), csrfToken(), extractTrades(), goToStep(), handleFiles() (+16 more)

### Community 15 - "te"
Cohesion: 0.18
Nodes (8): close_db(), complete_request(), Database, init_local(), install_database(), _params(), Result, _row()

### Community 16 - "prices.py"
Cohesion: 0.09
Nodes (28): _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_stock_candles(), fetch_stock_quote(), format_ist_timestamp(), get_all_held_stocks(), get_all_ledger_stocks_summary() (+20 more)

### Community 17 - "get_db"
Cohesion: 0.09
Nodes (7): ft(), gt, ni, u(), X(), z(), _()

### Community 20 - "SupabaseStorage"
Cohesion: 0.05
Nodes (5): A(), ci(), ct, oi, yi()

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 24 - "apply_sale_fifo"
Cohesion: 0.30
Nodes (3): safe_path(), StorageUnavailable, SupabaseStorage

### Community 25 - "ks"
Cohesion: 0.06
Nodes (6): gi(), he(), mn, sn(), Vt(), wn()

### Community 28 - "j"
Cohesion: 0.12
Nodes (7): bi(), fi(), mi, pi(), ui(), vi(), wi()

### Community 30 - "at"
Cohesion: 0.11
Nodes (3): ii, ks, ls()

### Community 31 - ".Ab"
Cohesion: 0.14
Nodes (3): j, qt, xi

### Community 36 - "et"
Cohesion: 0.40
Nodes (4): Keyless research inputs. News results are discovery links, not forecasts., Extract dated standard GOLD futures closes from an official UDiFF CSV., read_mcx_gold_bhavcopy(), ValueError

### Community 37 - "oi"
Cohesion: 0.13
Nodes (5): as(), b(), S(), tt, y()

### Community 38 - "c"
Cohesion: 0.16
Nodes (4): ai(), c(), ie, ne()

### Community 41 - ".Jp"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+3 more)

### Community 42 - ".Hs"
Cohesion: 0.50
Nodes (4): format_ist(), parse_utc_datetime(), Parse any datetime, string, or timestamp into a timezone-aware UTC datetime., Format UTC timestamp to IST in various formats:     - chip: '09:20 AM' if today,

### Community 43 - ".p"
Cohesion: 0.28
Nodes (3): Pe(), qn(), R()

### Community 45 - "S"
Cohesion: 0.20
Nodes (8): _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), MarketTests, Session

### Community 46 - "z"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 47 - ".Ii"
Cohesion: 0.14
Nodes (3): be(), It, ut

### Community 48 - "manifest.json"
Cohesion: 0.08
Nodes (4): Cn, I, q(), ri

### Community 49 - "vercel.json"
Cohesion: 0.29
Nodes (6): bom1, builds, crons, regions, routes, version

### Community 51 - "ci"
Cohesion: 0.10
Nodes (6): dt, G(), H, ki, L, yn

### Community 52 - "gn"
Cohesion: 0.15
Nodes (19): main(), Admin-operated CLI for initial research, resume, and publication., ResearchRun, utc_now_iso(), Any, Time-bounded incremental update entry point for Vercel., Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates() (+11 more)

### Community 53 - ".Fc"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 64 - "sw.js"
Cohesion: 0.13
Nodes (24): analysis_detail(), analysis_glossary(), analysis_index(), api_calculate_term(), api_check_concept(), api_daily_update(), api_get_glossary(), api_save_learning_progress() (+16 more)

### Community 65 - ".br"
Cohesion: 0.09
Nodes (14): Asset, Evidence, Forecast, Any, Quote, Typed data contracts and validation shared at the stock_analysis boundary., Report, ResearchRequest (+6 more)

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "qt"
Cohesion: 0.31
Nodes (16): create_research_request(), decide_research_request(), get_asset_bundle(), get_learning_progress(), list_assets(), list_research_requests(), _load_state(), _principal_key() (+8 more)

### Community 69 - "ei"
Cohesion: 0.20
Nodes (14): Deterministic financial, technical, and commodity series calculations., adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX (+6 more)

### Community 74 - "gt"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Commission Book — Project Summary, Commission Rules (+3 more)

### Community 75 - "ci"
Cohesion: 0.24
Nodes (10): Horizon, evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome. (+2 more)

### Community 90 - "base.py"
Cohesion: 0.25
Nodes (5): Protocol, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback., Provider adapters for stock_analysis.

### Community 92 - "config.py"
Cohesion: 0.25
Nodes (6): AnalysisConfig, Configuration for stock_analysis workflows, budgets, and publication defaults., Any, Langfuse observability wrapper with allowlisted metadata and graceful fallback., Record allowlisted stage metadata without ever failing the research run., record_stage_trace()

## Knowledge Gaps
- **77 isolated node(s):** `name`, `short_name`, `start_url`, `display`, `background_color` (+72 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `te()` connect `u` to `.St`, `c`, `Es`, `.p`, `.Ii`, `get_db`, `ci`, `ye`, `.Gn`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Why does `vn` connect `sn` to `Es`, `pn`, `yn`, `ye`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Why does `an()` connect `Ns` to `sn`, `pn`, `oi`, `lightweight-charts.js`, `ps`, `Es`, `ds`, `yn`, `ye`, `yi`, `ks`, `mi`, `at`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **What connects `name`, `short_name`, `start_url` to the rest of the system?**
  _77 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sn` be split into smaller, more focused modules?**
  _Cohesion score 0.059499489274770175 - nodes in this community are weakly interconnected._
- **Should `f` be split into smaller, more focused modules?**
  _Cohesion score 0.05493827160493827 - nodes in this community are weakly interconnected._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.059907834101382486 - nodes in this community are weakly interconnected._