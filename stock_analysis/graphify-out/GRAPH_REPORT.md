# Graph Report - stock_analysis  (2026-12-14)

## Corpus Check
- 50 files · ~37,395 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 402 nodes · 631 edges · 25 communities (15 shown, 10 thin omitted)
- Extraction: 83% EXTRACTED · 17% INFERRED · 0% AMBIGUOUS · INFERRED: 105 edges (avg confidence: 0.78)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1a18c1b1`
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
1. `answer()` - 19 edges
2. `Private market analysis and learning portal` - 18 edges
3. `build_technical_snapshot()` - 16 edges
4. `AnalysisStore` - 16 edges
5. `collect_news()` - 14 edges
6. `GeminiError` - 13 edges
7. `build_daily_briefing()` - 12 edges
8. `BriefingTests` - 11 edges
9. `NewsFeedTests` - 10 edges
10. `ResearchRun` - 9 edges

## Surprising Connections (you probably didn't know these)
- `run_initial_research()` --calls--> `compute_rsi()`  [INFERRED]
  stock_analysis/graph.py → stock_analysis/calculations/metrics.py
- `_compute_horizon_baselines()` --calls--> `historical_return_baseline()`  [INFERRED]
  stock_analysis/chat/retrieval.py → stock_analysis/forecasting/evaluator.py
- `main()` --calls--> `discover_news()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/providers/public_data.py
- `run_bounded_daily_updates()` --calls--> `ResearchRun`  [INFERRED]
  stock_analysis/daily_updates.py → stock_analysis/contracts.py
- `AnalysisStore` --uses--> `ResearchRun`  [INFERRED]
  stock_analysis/persistence.py → stock_analysis/contracts.py

## Import Cycles
- None detected.

## Communities (25 total, 10 thin omitted)

### Community 4 - "Private market analysis and learning portal"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 5 - "AnalysisStore"
Cohesion: 0.08
Nodes (16): Asset, Evidence, Forecast, LearningProgress, Any, Quote, Typed data contracts and validation shared at the stock_analysis boundary., Report (+8 more)

### Community 6 - "answer"
Cohesion: 0.10
Nodes (25): AdminContext, Evidence, Research, Research-only retrieval and answer selection, independent of Flask., classify(), normalize(), _out_of_scope_shared(), Guardrails for user requests and evidence rendered verbatim. (+17 more)

### Community 7 - "main"
Cohesion: 0.12
Nodes (18): build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words(), _median_positive() (+10 more)

### Community 8 - "metrics.py"
Cohesion: 0.17
Nodes (13): adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX, Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split). (+5 more)

### Community 9 - "datetime"
Cohesion: 0.13
Nodes (13): GlossaryEntry, datetime, evaluate_calculator(), evaluate_concept_check(), get_glossary_entry(), list_glossary_entries(), pick_daily_concept(), Any (+5 more)

### Community 10 - "evaluator.py"
Cohesion: 0.25
Nodes (9): evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome., resolve_target_date() (+1 more)

### Community 11 - "main"
Cohesion: 0.07
Nodes (27): main(), Admin-operated CLI for initial research, resume, and publication., utc_now_iso(), Any, Time-bounded incremental update entry point for Vercel., Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), Staged research workflow with durable checkpoints. (+19 more)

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
Cohesion: 0.14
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

- **Why does `historical_return_baseline()` connect `evaluator.py` to `answer`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Why does `GeminiError` connect `GeminiError` to `briefing.py`, `BriefingTests`, `collect_news`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `answer()` (e.g. with `.test_admin_can_answer_buy_sell_and_live_setup_questions()` and `.test_advice_and_personalization_bypass_model()`) actually correct?**
  _`answer()` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `build_technical_snapshot()` (e.g. with `.test_missing_volume_skips_activity_sentence()` and `.test_short_history_is_limited_and_explained()`) actually correct?**
  _`build_technical_snapshot()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `AnalysisStore` (e.g. with `main()` and `ResearchRun`) actually correct?**
  _`AnalysisStore` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 7 inferred relationships involving `collect_news()` (e.g. with `.test_collection_deadline_skips_late_feeds()` and `.test_one_broken_feed_does_not_stop_the_rest()`) actually correct?**
  _`collect_news()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `AnalysisConfig`, `Stock analysis`, `Publication defaults` to the rest of the system?**
  _51 weakly-connected nodes found - possible documentation gaps or missing edges._