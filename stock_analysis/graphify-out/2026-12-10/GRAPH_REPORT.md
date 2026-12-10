# Graph Report - stock_analysis  (2026-12-09)

## Corpus Check
- 32 files · ~27,050 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 268 nodes · 359 edges · 22 communities (13 shown, 9 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 53 edges (avg confidence: 0.78)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `797cad06`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AGENTS.md
- __init__.py
- README.md
- README.md
- Private market analysis and learning portal
- AnalysisStore
- contracts.py
- main
- metrics.py
- datetime
- evaluator.py
- TestContractsAndFixtures
- FixtureProvider
- record_stage_trace
- config.py
- __init__.py
- __init__.py
- __init__.py
- __init__.py
- build_technical_snapshot
- ACT II — THE NUMBERS
- 2. Core Modules & Every Function

## God Nodes (most connected - your core abstractions)
1. `Private market analysis and learning portal` - 18 edges
2. `build_technical_snapshot()` - 16 edges
3. `AnalysisStore` - 16 edges
4. `ResearchRun` - 9 edges
5. `run_initial_research()` - 9 edges
6. `main()` - 8 edges
7. `run_bounded_daily_updates()` - 8 edges
8. `build_fundamental_story()` - 7 edges
9. `TestContractsAndFixtures` - 7 edges
10. `TechnicalsTests` - 7 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `discover_news()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/providers/public_data.py
- `run_initial_research()` --calls--> `compute_rsi()`  [INFERRED]
  stock_analysis/graph.py → stock_analysis/calculations/metrics.py
- `main()` --calls--> `read_mcx_gold_bhavcopy()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/providers/public_data.py
- `TestContractsAndFixtures` --uses--> `ResearchRun`  [INFERRED]
  stock_analysis/tests/test_contracts.py → stock_analysis/contracts.py
- `run_initial_research()` --calls--> `record_stage_trace()`  [INFERRED]
  stock_analysis/graph.py → stock_analysis/observability.py

## Import Cycles
- None detected.

## Communities (22 total, 9 thin omitted)

### Community 4 - "Private market analysis and learning portal"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 5 - "AnalysisStore"
Cohesion: 0.10
Nodes (20): main(), Admin-operated CLI for initial research, resume, and publication., ResearchRun, utc_now_iso(), Any, Time-bounded incremental update entry point for Vercel., Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates() (+12 more)

### Community 6 - "contracts.py"
Cohesion: 0.11
Nodes (12): Asset, Evidence, Forecast, LearningProgress, Any, Quote, Typed data contracts and validation shared at the stock_analysis boundary., Report (+4 more)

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

### Community 11 - "TestContractsAndFixtures"
Cohesion: 0.25
Nodes (3): ResearchRequest, Phase 1 unit tests for contracts and pilot fixtures., TestContractsAndFixtures

### Community 12 - "FixtureProvider"
Cohesion: 0.29
Nodes (4): Protocol, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback.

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

## Knowledge Gaps
- **51 isolated node(s):** `AnalysisConfig`, `Stock analysis`, `Publication defaults`, `2. Approved page structure`, `Required behavior` (+46 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `run_initial_research()` connect `AnalysisStore` to `metrics.py`, `record_stage_trace`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Why does `compute_rsi()` connect `metrics.py` to `build_technical_snapshot`, `AnalysisStore`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `build_technical_snapshot()` (e.g. with `.test_missing_volume_skips_activity_sentence()` and `.test_short_history_is_limited_and_explained()`) actually correct?**
  _`build_technical_snapshot()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `AnalysisStore` (e.g. with `main()` and `ResearchRun`) actually correct?**
  _`AnalysisStore` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `ResearchRun` (e.g. with `run_bounded_daily_updates()` and `AnalysisStore`) actually correct?**
  _`ResearchRun` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `AnalysisConfig`, `Stock analysis`, `Publication defaults` to the rest of the system?**
  _51 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Private market analysis and learning portal` be split into smaller, more focused modules?**
  _Cohesion score 0.05555555555555555 - nodes in this community are weakly interconnected._