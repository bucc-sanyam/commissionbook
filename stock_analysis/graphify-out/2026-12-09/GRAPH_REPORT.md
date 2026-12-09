# Graph Report - stock_analysis  (2026-12-08)

## Corpus Check
- 26 files · ~16,316 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 186 nodes · 246 edges · 19 communities (10 shown, 9 thin omitted)
- Extraction: 85% EXTRACTED · 15% INFERRED · 0% AMBIGUOUS · INFERRED: 38 edges (avg confidence: 0.77)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `02e790fc`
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

## God Nodes (most connected - your core abstractions)
1. `Private market analysis and learning portal` - 18 edges
2. `AnalysisStore` - 16 edges
3. `ResearchRun` - 9 edges
4. `run_initial_research()` - 9 edges
5. `main()` - 8 edges
6. `run_bounded_daily_updates()` - 8 edges
7. `TestContractsAndFixtures` - 7 edges
8. `utc_now_iso()` - 6 edges
9. `select_mcx_contract()` - 5 edges
10. `build_mcx_rolling_series()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `run_initial_research()` --calls--> `compute_rsi()`  [INFERRED]
  stock_analysis/graph.py → stock_analysis/calculations/metrics.py
- `main()` --calls--> `utc_now_iso()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/contracts.py
- `main()` --calls--> `run_initial_research()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/graph.py
- `main()` --calls--> `AnalysisStore`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/persistence.py
- `main()` --calls--> `discover_news()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/providers/public_data.py

## Import Cycles
- None detected.

## Communities (19 total, 9 thin omitted)

### Community 4 - "Private market analysis and learning portal"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 5 - "AnalysisStore"
Cohesion: 0.13
Nodes (16): ResearchRun, utc_now_iso(), Any, Time-bounded incremental update entry point for Vercel., Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), Staged research workflow with durable checkpoints., Run or resume staged initial research in the admin environment. (+8 more)

### Community 6 - "contracts.py"
Cohesion: 0.10
Nodes (12): Asset, Evidence, Forecast, LearningProgress, Any, Quote, Typed data contracts and validation shared at the stock_analysis boundary., Report (+4 more)

### Community 7 - "main"
Cohesion: 0.18
Nodes (8): main(), Admin-operated CLI for initial research, resume, and publication., discover_news(), Keyless research inputs. News results are discovery links, not forecasts., Extract dated standard GOLD futures closes from an official UDiFF CSV., read_mcx_gold_bhavcopy(), Tests for mcx-bhavcopy and GDELT news CLI tools., TestCliTools

### Community 8 - "metrics.py"
Cohesion: 0.17
Nodes (13): adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX, Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split). (+5 more)

### Community 9 - "datetime"
Cohesion: 0.20
Nodes (12): GlossaryEntry, datetime, evaluate_calculator(), evaluate_concept_check(), get_glossary_entry(), list_glossary_entries(), pick_daily_concept(), Any (+4 more)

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

## Knowledge Gaps
- **30 isolated node(s):** `AnalysisConfig`, `Stock analysis`, `Publication defaults`, `2. Approved page structure`, `Required behavior` (+25 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `run_initial_research()` connect `AnalysisStore` to `metrics.py`, `record_stage_trace`, `main`?**
  _High betweenness centrality (0.133) - this node is a cross-community bridge._
- **Why does `ResearchRun` connect `AnalysisStore` to `TestContractsAndFixtures`, `contracts.py`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Why does `AnalysisStore` connect `AnalysisStore` to `datetime`, `main`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `AnalysisStore` (e.g. with `main()` and `ResearchRun`) actually correct?**
  _`AnalysisStore` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `ResearchRun` (e.g. with `run_bounded_daily_updates()` and `AnalysisStore`) actually correct?**
  _`ResearchRun` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `run_initial_research()` (e.g. with `main()` and `compute_rsi()`) actually correct?**
  _`run_initial_research()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `AnalysisConfig`, `Stock analysis`, `Publication defaults` to the rest of the system?**
  _30 weakly-connected nodes found - possible documentation gaps or missing edges._