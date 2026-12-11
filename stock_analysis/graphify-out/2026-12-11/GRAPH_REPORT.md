# Graph Report - stock_analysis  (2026-12-11)

## Corpus Check
- 44 files · ~32,567 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 361 nodes · 547 edges · 24 communities (14 shown, 10 thin omitted)
- Extraction: 83% EXTRACTED · 17% INFERRED · 0% AMBIGUOUS · INFERRED: 91 edges (avg confidence: 0.78)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `63c99f16`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AGENTS.md
- __init__.py
- README.md
- README.md
- Private market analysis and learning portal
- AnalysisStore
- main
- metrics.py
- datetime
- evaluator.py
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
- collect_news
- GeminiError
- briefing.py
- BriefingTests

## God Nodes (most connected - your core abstractions)
1. `Private market analysis and learning portal` - 18 edges
2. `build_technical_snapshot()` - 16 edges
3. `AnalysisStore` - 16 edges
4. `collect_news()` - 14 edges
5. `build_daily_briefing()` - 12 edges
6. `GeminiError` - 12 edges
7. `BriefingTests` - 11 edges
8. `NewsFeedTests` - 10 edges
9. `ResearchRun` - 9 edges
10. `run_initial_research()` - 9 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `discover_news()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/providers/public_data.py
- `run_initial_research()` --calls--> `compute_rsi()`  [INFERRED]
  stock_analysis/graph.py → stock_analysis/calculations/metrics.py
- `main()` --calls--> `read_mcx_gold_bhavcopy()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/providers/public_data.py
- `run_initial_research()` --calls--> `record_stage_trace()`  [INFERRED]
  stock_analysis/graph.py → stock_analysis/observability.py
- `main()` --calls--> `utc_now_iso()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/contracts.py

## Import Cycles
- None detected.

## Communities (24 total, 10 thin omitted)

### Community 4 - "Private market analysis and learning portal"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 5 - "AnalysisStore"
Cohesion: 0.05
Nodes (30): main(), Admin-operated CLI for initial research, resume, and publication., Asset, Evidence, LearningProgress, Any, Typed data contracts and validation shared at the stock_analysis boundary., Report (+22 more)

### Community 7 - "main"
Cohesion: 0.12
Nodes (18): build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words(), _median_positive() (+10 more)

### Community 8 - "metrics.py"
Cohesion: 0.17
Nodes (13): adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX, Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split). (+5 more)

### Community 9 - "datetime"
Cohesion: 0.09
Nodes (17): GlossaryEntry, datetime, evaluate_calculator(), evaluate_concept_check(), get_glossary_entry(), list_glossary_entries(), pick_daily_concept(), Any (+9 more)

### Community 10 - "evaluator.py"
Cohesion: 0.12
Nodes (14): Forecast, Quote, _build_observed_quotes(), _make_forecasts(), Labeled pilot fixtures for BLS Polymers, Technocraft Ventures, and MCX GOLD.  Al, evaluate_forecast_outcome(), historical_return_baseline(), Any (+6 more)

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

### Community 22 - "collect_news"
Cohesion: 0.12
Nodes (19): canonical_url(), clean_text(), collect_news(), discover_gdelt(), fetch_feed(), _fetch_google_news_phrase(), parse_feed(), parse_published() (+11 more)

### Community 23 - "GeminiError"
Cohesion: 0.15
Nodes (10): Exception, BriefingConfig, _number(), Configuration for the independently run news engine., A key is usable only as printable ASCII; anything else cannot go in an HTTP head, usable_key(), GeminiError, generate_json() (+2 more)

### Community 24 - "briefing.py"
Cohesion: 0.17
Nodes (17): build_daily_briefing(), _clean_assessment(), _clean_text(), _none(), Assemble, validate and resume a news-impact briefing., keyword_pattern(), market_items(), match_assets() (+9 more)

## Knowledge Gaps
- **51 isolated node(s):** `AnalysisConfig`, `Stock analysis`, `Publication defaults`, `2. Approved page structure`, `Required behavior` (+46 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `run_initial_research()` connect `AnalysisStore` to `metrics.py`, `record_stage_trace`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Why does `compute_rsi()` connect `metrics.py` to `build_technical_snapshot`, `AnalysisStore`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `build_technical_snapshot()` (e.g. with `.test_missing_volume_skips_activity_sentence()` and `.test_short_history_is_limited_and_explained()`) actually correct?**
  _`build_technical_snapshot()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `AnalysisStore` (e.g. with `main()` and `ResearchRun`) actually correct?**
  _`AnalysisStore` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 7 inferred relationships involving `collect_news()` (e.g. with `.test_collection_deadline_skips_late_feeds()` and `.test_one_broken_feed_does_not_stop_the_rest()`) actually correct?**
  _`collect_news()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `AnalysisConfig`, `Stock analysis`, `Publication defaults` to the rest of the system?**
  _51 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Private market analysis and learning portal` be split into smaller, more focused modules?**
  _Cohesion score 0.05555555555555555 - nodes in this community are weakly interconnected._