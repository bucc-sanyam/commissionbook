# Graph Report - stock_analysis  (2026-12-15)

## Corpus Check
- 53 files · ~40,162 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 448 nodes · 766 edges · 31 communities (21 shown, 10 thin omitted)
- Extraction: 83% EXTRACTED · 17% INFERRED · 0% AMBIGUOUS · INFERRED: 131 edges (avg confidence: 0.78)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `399c5a96`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AGENTS.md
- __init__.py
- README.md
- README.md
- Private market analysis and learning portal
- AnalysisStore
- answer
- main
- metrics.py
- datetime
- evaluator.py
- main
- AnalysisStore
- record_stage_trace
- config.py
- __init__.py
- __init__.py
- __init__.py
- __init__.py
- build_technical_snapshot
- ACT II — THE NUMBERS
- 2. Core Modules & Every Function
- collect_news
- GeminiError
- briefing.py
- BriefingTests
- TestContractsAndFixtures
- main
- TestWorkflowAndUpdates
- run_bounded_daily_updates
- prompts.py

## God Nodes (most connected - your core abstractions)
1. `answer()` - 23 edges
2. `Private market analysis and learning portal` - 18 edges
3. `build_daily_briefing()` - 17 edges
4. `collect_news()` - 17 edges
5. `build_technical_snapshot()` - 16 edges
6. `AnalysisStore` - 16 edges
7. `BriefingTests` - 14 edges
8. `NewsFeedTests` - 14 edges
9. `GeminiError` - 13 edges
10. `Feed` - 12 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `discover_news()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/providers/public_data.py
- `run_initial_research()` --calls--> `compute_rsi()`  [INFERRED]
  stock_analysis/graph.py → stock_analysis/calculations/metrics.py
- `_compute_horizon_baselines()` --calls--> `historical_return_baseline()`  [INFERRED]
  stock_analysis/chat/retrieval.py → stock_analysis/forecasting/evaluator.py
- `main()` --calls--> `utc_now_iso()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/contracts.py
- `main()` --calls--> `run_initial_research()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/graph.py

## Import Cycles
- None detected.

## Communities (31 total, 10 thin omitted)

### Community 4 - "Private market analysis and learning portal"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 5 - "AnalysisStore"
Cohesion: 0.14
Nodes (9): Asset, Evidence, LearningProgress, Any, Typed data contracts and validation shared at the stock_analysis boundary., Report, ResearchRequest, ResearchRun (+1 more)

### Community 6 - "answer"
Cohesion: 0.09
Nodes (29): AdminContext, Evidence, Research, Research-only retrieval and answer selection, independent of Flask., classify(), normalize(), _out_of_scope_shared(), Guardrails for user requests and evidence rendered verbatim. (+21 more)

### Community 7 - "main"
Cohesion: 0.12
Nodes (18): build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words(), _median_positive() (+10 more)

### Community 8 - "metrics.py"
Cohesion: 0.17
Nodes (13): adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX, Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split). (+5 more)

### Community 9 - "datetime"
Cohesion: 0.10
Nodes (17): GlossaryEntry, datetime, evaluate_calculator(), evaluate_concept_check(), get_glossary_entry(), list_glossary_entries(), pick_daily_concept(), Any (+9 more)

### Community 10 - "evaluator.py"
Cohesion: 0.25
Nodes (9): evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome., resolve_target_date() (+1 more)

### Community 11 - "main"
Cohesion: 0.29
Nodes (4): Protocol, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback.

### Community 12 - "AnalysisStore"
Cohesion: 0.47
Nodes (4): utc_now_iso(), AnalysisStore, Any, File-backed transactional store for runs, checkpoints, and published pointers.

### Community 13 - "record_stage_trace"
Cohesion: 0.40
Nodes (4): Any, Langfuse observability wrapper with allowlisted metadata and graceful fallback., Record allowlisted stage metadata without ever failing the research run., record_stage_trace()

### Community 19 - "build_technical_snapshot"
Cohesion: 0.16
Nodes (16): atr_series(), build_technical_snapshot(), _date(), _human(), max_drawdown(), _money(), _pct(), Any (+8 more)

### Community 20 - "ACT II — THE NUMBERS"
Cohesion: 0.10
Nodes (19): ACT I — THE BUSINESS, ACT II — THE NUMBERS, ACT III — THE MARKET, ACT IV — THE VERDICT, Bharat Rasayan Limited, Chapter 10: Both Sides, Scenarios & Watchlist, Chapter 11: Key Takeaways & Concept to Master, Chapter 12: Illustrative 1-Month Volatility Outlook (+11 more)

### Community 21 - "2. Core Modules & Every Function"
Cohesion: 0.20
Nodes (9): 1. High-Level Architecture, 2. Core Modules & Every Function, A. `stock_analysis/contracts.py`, B. `stock_analysis/persistence.py` — `AnalysisStore`, C. `stock_analysis/graph.py` — `run_initial_research`, D. `stock_analysis/observability.py` — `record_stage_trace`, E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`, F. `stock_analysis/cli.py` (+1 more)

### Community 22 - "collect_news"
Cohesion: 0.14
Nodes (16): canonical_url(), clean_text(), collect_news(), discover_gdelt(), fetch_feed(), _fetch_google_news_phrase(), google_topic_title(), parse_feed() (+8 more)

### Community 23 - "GeminiError"
Cohesion: 0.14
Nodes (8): BriefingConfig, _number(), Configuration for the independently run news engine., A key is usable only as printable ASCII; anything else cannot go in an HTTP head, usable_key(), AssetContext, assessment(), BriefingTests

### Community 24 - "briefing.py"
Cohesion: 0.07
Nodes (41): Exception, build_daily_briefing(), _clean_assessment(), _clean_text(), _distinct_ids(), _none(), Assemble, validate and resume a news-impact briefing., _unique_rows() (+33 more)

### Community 25 - "BriefingTests"
Cohesion: 0.22
Nodes (5): Forecast, Quote, _build_observed_quotes(), _make_forecasts(), Labeled pilot fixtures for BLS Polymers, Technocraft Ventures, and MCX GOLD.  Al

### Community 27 - "main"
Cohesion: 0.29
Nodes (4): main(), Admin-operated CLI for initial research, resume, and publication., Tests for mcx-bhavcopy and GDELT news CLI tools., TestCliTools

### Community 28 - "TestWorkflowAndUpdates"
Cohesion: 0.33
Nodes (3): Path, Tests for Phase 6 (workflow/resume), Phase 7 (forecasting), and Phase 8 (daily u, TestWorkflowAndUpdates

### Community 29 - "run_bounded_daily_updates"
Cohesion: 0.20
Nodes (8): Any, Time-bounded incremental update entry point for Vercel., Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), Staged research workflow with durable checkpoints., Run or resume staged initial research in the admin environment., run_initial_research(), FixtureProvider

### Community 30 - "prompts.py"
Cohesion: 0.44
Nodes (7): _header(), _ist(), _item(), Inline prompts and response schemas are included in serverless bundles., Render a UTC timestamp in IST so the model states Indian dates correctly., render_assets_input(), render_market_input()

## Knowledge Gaps
- **51 isolated node(s):** `AnalysisConfig`, `Stock analysis`, `Publication defaults`, `2. Approved page structure`, `Required behavior` (+46 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GeminiError` connect `briefing.py` to `answer`, `GeminiError`?**
  _High betweenness centrality (0.098) - this node is a cross-community bridge._
- **Why does `historical_return_baseline()` connect `evaluator.py` to `answer`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `answer()` (e.g. with `.test_admin_returns_only_requested_market_fields()` and `.test_advice_and_personalization_bypass_model()`) actually correct?**
  _`answer()` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `build_daily_briefing()` (e.g. with `.call()` and `.build()`) actually correct?**
  _`build_daily_briefing()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `collect_news()` (e.g. with `.test_collection_deadline_skips_late_feeds()` and `.test_google_topic_dedupes_against_later_direct_story()`) actually correct?**
  _`collect_news()` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `build_technical_snapshot()` (e.g. with `.test_missing_volume_skips_activity_sentence()` and `.test_short_history_is_limited_and_explained()`) actually correct?**
  _`build_technical_snapshot()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `AnalysisConfig`, `Stock analysis`, `Publication defaults` to the rest of the system?**
  _51 weakly-connected nodes found - possible documentation gaps or missing edges._