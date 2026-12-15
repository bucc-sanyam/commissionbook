# Graph Report - stock_analysis  (2026-12-15)

## Corpus Check
- 54 files · ~39,563 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 476 nodes · 856 edges · 31 communities (23 shown, 8 thin omitted)
- Extraction: 82% EXTRACTED · 18% INFERRED · 0% AMBIGUOUS · INFERRED: 155 edges (avg confidence: 0.78)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b96966bc`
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
- evaluate_calculator
- TestContractsAndFixtures
- briefing.py
- __init__.py
- prompts.py
- index_eligible

## God Nodes (most connected - your core abstractions)
1. `answer()` - 30 edges
2. `build_daily_briefing()` - 19 edges
3. `Private market analysis and learning portal` - 18 edges
4. `collect_news()` - 17 edges
5. `build_technical_snapshot()` - 16 edges
6. `AnalysisStore` - 16 edges
7. `NewsFeedTests` - 16 edges
8. `index_eligible()` - 14 edges
9. `BriefingTests` - 14 edges
10. `distinct_facts()` - 13 edges

## Surprising Connections (you probably didn't know these)
- `run_initial_research()` --calls--> `compute_rsi()`  [INFERRED]
  stock_analysis/graph.py → stock_analysis/calculations/metrics.py
- `_compute_horizon_baselines()` --calls--> `historical_return_baseline()`  [INFERRED]
  stock_analysis/chat/retrieval.py → stock_analysis/forecasting/evaluator.py
- `main()` --calls--> `discover_news()`  [INFERRED]
  stock_analysis/cli.py → stock_analysis/providers/public_data.py
- `TestContractsAndFixtures` --uses--> `ResearchRun`  [INFERRED]
  stock_analysis/tests/test_contracts.py → stock_analysis/contracts.py
- `IndexScopeTests` --uses--> `NewsItem`  [INFERRED]
  stock_analysis/tests/test_index_news_scope.py → stock_analysis/news/models.py

## Import Cycles
- None detected.

## Communities (31 total, 8 thin omitted)

### Community 3 - "README.md"
Cohesion: 0.20
Nodes (13): build_important_news(), Build dated editorial briefs from eligible feed records., important_candidates(), _is_equity_ticker_story(), is_stock_specific(), keyword_pattern(), match_assets(), Bounded keyword matching for supplied headlines. (+5 more)

### Community 4 - "Private market analysis and learning portal"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 5 - "AnalysisStore"
Cohesion: 0.17
Nodes (7): Asset, Evidence, LearningProgress, Any, Typed data contracts and validation shared at the stock_analysis boundary., Report, Series

### Community 6 - "answer"
Cohesion: 0.09
Nodes (35): AdminContext, Evidence, Research, Research-only retrieval and answer selection, independent of Flask., classify(), ipo_table_kind(), is_published_ipo_table_query(), is_published_subscription_query() (+27 more)

### Community 7 - "main"
Cohesion: 0.07
Nodes (34): build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words(), _median_positive() (+26 more)

### Community 8 - "metrics.py"
Cohesion: 0.17
Nodes (13): adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX, Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split). (+5 more)

### Community 9 - "datetime"
Cohesion: 0.33
Nodes (4): datetime, evaluate_concept_check(), Any, Durable job leases, idempotent runs, checkpoints, and atomic publication.

### Community 10 - "evaluator.py"
Cohesion: 0.25
Nodes (9): evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome., resolve_target_date() (+1 more)

### Community 11 - "main"
Cohesion: 0.06
Nodes (32): main(), Admin-operated CLI for initial research, resume, and publication., ResearchRun, utc_now_iso(), Any, Time-bounded incremental update entry point for Vercel., Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates() (+24 more)

### Community 12 - "AnalysisStore"
Cohesion: 0.22
Nodes (5): Forecast, Quote, _build_observed_quotes(), _make_forecasts(), Labeled pilot fixtures for BLS Polymers, Technocraft Ventures, and MCX GOLD.  Al

### Community 13 - "record_stage_trace"
Cohesion: 0.36
Nodes (6): GlossaryEntry, get_glossary_entry(), list_glossary_entries(), pick_daily_concept(), Versioned glossary definitions, calculators, and concept checks., Offer one relevant daily concept based on asset type and saved/due terms.

### Community 19 - "build_technical_snapshot"
Cohesion: 0.25
Nodes (5): Exception, GeminiError, generate_json(), Minimal Gemini Interactions transport; never send tools or log credentials., GeminiClientTests

### Community 20 - "ACT II — THE NUMBERS"
Cohesion: 0.10
Nodes (19): ACT I — THE BUSINESS, ACT II — THE NUMBERS, ACT III — THE MARKET, ACT IV — THE VERDICT, Bharat Rasayan Limited, Chapter 10: Both Sides, Scenarios & Watchlist, Chapter 11: Key Takeaways & Concept to Master, Chapter 12: Illustrative 1-Month Volatility Outlook (+11 more)

### Community 21 - "2. Core Modules & Every Function"
Cohesion: 0.20
Nodes (9): 1. High-Level Architecture, 2. Core Modules & Every Function, A. `stock_analysis/contracts.py`, B. `stock_analysis/persistence.py` — `AnalysisStore`, C. `stock_analysis/graph.py` — `run_initial_research`, D. `stock_analysis/observability.py` — `record_stage_trace`, E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`, F. `stock_analysis/cli.py` (+1 more)

### Community 22 - "collect_news"
Cohesion: 0.14
Nodes (15): canonical_url(), clean_text(), collect_news(), discover_gdelt(), fetch_feed(), _fetch_google_news_phrase(), google_topic_title(), parse_feed() (+7 more)

### Community 23 - "GeminiError"
Cohesion: 0.14
Nodes (8): BriefingConfig, _number(), Configuration for the independently run news engine., A key is usable only as printable ASCII; anything else cannot go in an HTTP head, usable_key(), AssetContext, assessment(), BriefingTests

### Community 24 - "briefing.py"
Cohesion: 0.23
Nodes (13): _adds_context(), _complete_sentence(), _detail(), distinct_facts(), headline(), _numbers(), Extract distinct, source-verifiable facts from bounded feed descriptions., Also works on old payloads whose first report paragraph copied the summary. (+5 more)

### Community 25 - "evaluate_calculator"
Cohesion: 0.29
Nodes (3): evaluate_calculator(), Deterministic educational calculators for market terms., StoryGlossaryTests

### Community 26 - "TestContractsAndFixtures"
Cohesion: 0.25
Nodes (3): ResearchRequest, Phase 1 unit tests for contracts and pilot fixtures., TestContractsAndFixtures

### Community 27 - "briefing.py"
Cohesion: 0.26
Nodes (10): build_daily_briefing(), _clean_assessment(), _clean_text(), _distinct_ids(), _none(), Assemble, validate and resume a news-impact briefing., _unique_rows(), title_and_source() (+2 more)

### Community 28 - "__init__.py"
Cohesion: 0.26
Nodes (5): Public API for fetched-headline news briefings., IndexContext, NewsItem, Inputs and fetched headlines, with no persistence or web dependencies., ImportantNewsTests

### Community 29 - "prompts.py"
Cohesion: 0.35
Nodes (9): item_facts(), Only these sentences may be selected for an index or a covered asset., _header(), _ist(), _item(), Inline prompts and response schemas are included in serverless bundles., Render a UTC timestamp in IST so the model states Indian dates correctly., render_assets_input() (+1 more)

### Community 30 - "index_eligible"
Cohesion: 0.25
Nodes (5): index_eligible(), Return whether a title can support this index, or either index if unspecified., IndexScopeTests, item(), Index scope is checked on the title before model selection and on saved citation

## Knowledge Gaps
- **50 isolated node(s):** `AnalysisConfig`, `Stock analysis`, `Publication defaults`, `2. Approved page structure`, `Required behavior` (+45 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GeminiError` connect `build_technical_snapshot` to `briefing.py`, `__init__.py`, `answer`, `GeminiError`?**
  _High betweenness centrality (0.111) - this node is a cross-community bridge._
- **Why does `historical_return_baseline()` connect `evaluator.py` to `answer`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `answer()` (e.g. with `.test_admin_returns_only_requested_market_fields()` and `.test_advice_and_personalization_bypass_model()`) actually correct?**
  _`answer()` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `build_daily_briefing()` (e.g. with `.call()` and `.build()`) actually correct?**
  _`build_daily_briefing()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `collect_news()` (e.g. with `.test_collection_deadline_skips_late_feeds()` and `.test_google_topic_dedupes_against_later_direct_story()`) actually correct?**
  _`collect_news()` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `build_technical_snapshot()` (e.g. with `.test_missing_volume_skips_activity_sentence()` and `.test_short_history_is_limited_and_explained()`) actually correct?**
  _`build_technical_snapshot()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `AnalysisConfig`, `Stock analysis`, `Publication defaults` to the rest of the system?**
  _50 weakly-connected nodes found - possible documentation gaps or missing edges._