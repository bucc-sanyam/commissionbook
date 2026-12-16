# Graph Report - Commission  (2026-12-16)

## Corpus Check
- 144 files · ~310,450 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3454 nodes · 8074 edges · 151 communities (122 shown, 29 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 202 edges (avg confidence: 0.69)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95c38ccf`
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
- StoryParityRenderTests
- .Ii
- at
- mn
- fundamentals.py
- contracts.py
- .Hs
- .l
- analysis_repository.py
- .br
- di
- .Bn
- yt
- .O_
- _has_table
- database.py
- AGENTS.md
- Alder & Vane redesign brief
- renderChartAndTable
- __init__.py
- AGENTS.md
- __init__.py
- README.md
- vn
- ps
- .Ot
- os
- .Ot
- gn
- analysis_market.py
- .Fi
- AnalysisStore
- theme.js
- .key
- et
- upload.js
- mi
- graphify.md
- graphify.md
- __init__.py
- price_feed
- blocks
- enum
- enum
- .br
- gn
- .Hu
- datasets
- blocks
- ResearchStoryTests
- properties
- label
- properties
- label
- properties
- properties
- properties
- ht
- historical_return_baseline
- properties
- properties
- properties
- definitions
- on
- daily_briefing.py
- tracking
- DailyBriefingTests
- properties
- properties
- $ref
- $ref
- AdminSignalsTests
- required
- required
- enum
- yn
- story-v2.1.schema.json
- dependencies
- Research stories from Gemini
- story-v2.1.schema.json
- dependencies
- TestStoryV21
- base.py
- ResearchRequest
- kpis
- AccessTests
- kt
- ti
- research_as_of
- on

## God Nodes (most connected - your core abstractions)
1. `get_db()` - 112 edges
2. `ki` - 81 edges
3. `create_app()` - 74 edges
4. `an()` - 68 edges
5. `sn()` - 65 edges
6. `f()` - 64 edges
7. `vn` - 57 edges
8. `ds()` - 55 edges
9. `yi()` - 49 edges
10. `StoryImportError` - 45 edges

## Surprising Connections (you probably didn't know these)
- `run_admin_signals()` --indirect_call--> `GeminiError`  [INFERRED]
  portal/backend/admin_signals.py → stock_analysis/news/gemini_client.py
- `run_daily_briefing()` --indirect_call--> `GeminiError`  [INFERRED]
  portal/backend/daily_briefing.py → stock_analysis/news/gemini_client.py
- `_build_news()` --indirect_call--> `GeminiError`  [INFERRED]
  portal/backend/research_refresh.py → stock_analysis/news/gemini_client.py
- `run_admin_signals()` --references--> `BriefingConfig`  [EXTRACTED]
  portal/backend/admin_signals.py → stock_analysis/news/config.py
- `run_admin_signals()` --calls--> `generate_json()`  [EXTRACTED]
  portal/backend/admin_signals.py → stock_analysis/news/gemini_client.py

## Import Cycles
- None detected.

## Communities (151 total, 29 thin omitted)

### Community 0 - "he"
Cohesion: 0.07
Nodes (35): minLength, type, properties, minLength, type, anyOf, pattern, type (+27 more)

### Community 2 - "pn"
Cohesion: 0.07
Nodes (4): d(), pn, un(), ys()

### Community 3 - "zi"
Cohesion: 0.06
Nodes (37): minLength, type, properties, minLength, type, anyOf, pattern, type (+29 more)

### Community 4 - "zi"
Cohesion: 0.06
Nodes (19): alpha(), barChart(), baseOptions(), colors(), cssVar(), drawAll(), drawFundamentals(), drawOutlook() (+11 more)

### Community 5 - "create_app"
Cohesion: 0.17
Nodes (24): addRow(), authorization(), checkRow(), commitSubmission(), csrfToken(), extractTrades(), goToStep(), handleFiles() (+16 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.09
Nodes (3): cs(), ds(), Ts()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (45): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+37 more)

### Community 8 - "oi"
Cohesion: 0.20
Nodes (9): 1. High-Level Architecture, 2. Core Modules & Every Function, A. `stock_analysis/contracts.py`, B. `stock_analysis/persistence.py` — `AnalysisStore`, C. `stock_analysis/graph.py` — `run_initial_research`, D. `stock_analysis/observability.py` — `record_stage_trace`, E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`, F. `stock_analysis/cli.py` (+1 more)

### Community 9 - "ps"
Cohesion: 0.08
Nodes (3): Es, fs(), z()

### Community 10 - "lightweight-charts.js"
Cohesion: 0.06
Nodes (16): ae(), bt(), di(), E, ee(), ei, H, jt (+8 more)

### Community 11 - "an"
Cohesion: 0.07
Nodes (3): an(), ct, ss()

### Community 13 - "ValidationError"
Cohesion: 0.15
Nodes (27): hashlib, init_local(), get_storage(), LocalStorage, validate_image(), inspect_local(), migrate_local(), Explicit, preflighted migration from a read-only SQLite source to an empty cloud (+19 more)

### Community 14 - "se"
Cohesion: 0.05
Nodes (66): HTMLParser, itsdangerous, api_research_chat(), _add_block_evidence(), _add_chapter_evidence(), _add_curated_evidence(), _add_ipo_structured_evidence(), _add_ipo_subscription_evidence() (+58 more)

### Community 15 - "te"
Cohesion: 0.17
Nodes (4): synthetic_candles(), _hero_data(), Publish the Silver v2.1 fixture through /analysis/import with patched candles., StoryParityFeedTests

### Community 16 - "prices.py"
Cohesion: 0.10
Nodes (34): concurrent_futures, functools, _candles_from_result(), _chart_result(), _exchange_symbols(), _extract_chart_candles(), fetch_index_chart(), fetch_stock_quote() (+26 more)

### Community 17 - "database.py"
Cohesion: 0.04
Nodes (86): click, defusedxml_common, flask, hmac, openpyxl, openpyxl_cell_cell, openpyxl_styles, openpyxl_utils_exceptions (+78 more)

### Community 18 - "u"
Cohesion: 0.08
Nodes (3): Ce(), ke(), te()

### Community 19 - "ht"
Cohesion: 0.12
Nodes (13): datetime, Asset, Evidence, Forecast, Any, Quote, Typed data contracts and validation shared at the stock_analysis boundary., Report (+5 more)

### Community 20 - "yi"
Cohesion: 0.06
Nodes (5): A(), Hi(), si, y(), yi()

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 22 - "TestAnalysisPortal"
Cohesion: 0.10
Nodes (32): math, _attach_run_timeline(), _best_snapshot(), build_signal_contexts(), build_signals_dashboard(), _clean_text(), _coerce_ipo_binary_action(), evaluate_signal_row() (+24 more)

### Community 23 - "analysis_routes.py"
Cohesion: 0.16
Nodes (5): _full_equity_v21(), _full_silver_v21(), Complete equity v2.1: 5 annual rows, 3 peers, 4 ownership quarters, a full     b, Silver v2.1 extended with a chartable 4-row balances group (same period, group a, StoryParityRenderTests

### Community 24 - "u"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 25 - ".Ot"
Cohesion: 0.16
Nodes (20): build_daily_briefing(), _clean_assessment(), _clean_text(), _distinct_ids(), _none(), Assemble, validate and resume a news-impact briefing., _unique_rows(), item_facts() (+12 more)

### Community 26 - "ResearchStoryTests"
Cohesion: 0.09
Nodes (17): build_index_snapshot(), _intraday_quote(), _pct(), Return a same-day intraday level (measured against the last complete close), or, Build the compact index card payload from one fetch_index_chart result., BuildIndexSnapshotTests, FetchIndexChartTests, index_candles() (+9 more)

### Community 27 - ".l"
Cohesion: 0.07
Nodes (29): analysis_glossary(), api_calculate_term(), api_check_concept(), api_get_glossary(), api_refresh_health(), api_refresh_run(), api_save_learning_progress(), _current_principal() (+21 more)

### Community 28 - "j"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 29 - "on"
Cohesion: 0.17
Nodes (31): build_imported_story_view_model(), build_ipo_summary(), _build_market_from_v2(), build_summary_payload(), _complete_annual_rows(), _demand_from_balances(), _events_from_timeline(), _fmt_comma() (+23 more)

### Community 30 - "ks"
Cohesion: 0.05
Nodes (40): properties, minLength, type, close, dii_pct, fii_pct, financial_from, financial_to (+32 more)

### Community 31 - ".Ab"
Cohesion: 0.33
Nodes (9): _adds_context(), _complete_sentence(), _detail(), distinct_facts(), _numbers(), Extract distinct, source-verifiable facts from bounded feed descriptions., Also works on old payloads whose first report paragraph copied the summary., Reject pasted titles, rewrites with filler, and headline lists posing as summari (+1 more)

### Community 33 - "c"
Cohesion: 0.17
Nodes (11): logging, AnalysisConfig, Configuration for stock_analysis workflows, budgets, and publication defaults., Time-bounded incremental update entry point for Vercel., Staged research workflow with durable checkpoints., Any, Langfuse observability wrapper with allowlisted metadata and graceful fallback., Record allowlisted stage metadata without ever failing the research run. (+3 more)

### Community 34 - "push.py"
Cohesion: 0.24
Nodes (30): ValueError, Raised when pasted Markdown fails validation, with line/chapter context., StoryImportError, _is_finite_number(), _is_safe_http_url(), looks_like_json_candidate(), _normalize_source_url(), _normalize_verdict_items() (+22 more)

### Community 36 - "et"
Cohesion: 0.08
Nodes (4): ge(), O(), se(), xe

### Community 38 - "c"
Cohesion: 0.07
Nodes (6): Cn, dt, G(), ki, ks, vs()

### Community 41 - ".Jp"
Cohesion: 0.14
Nodes (13): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+5 more)

### Community 42 - "Appendix B: Research stories code"
Cohesion: 0.17
Nodes (8): _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), MarketTests, Session

### Community 43 - "build_technical_snapshot"
Cohesion: 0.10
Nodes (29): statistics, adjust_for_split(), build_mcx_rolling_series(), compute_pb(), compute_pe(), compute_rsi(), Any, Reproducible financial ratios, technical indicators, corporate actions, and MCX (+21 more)

### Community 45 - "ji"
Cohesion: 0.15
Nodes (3): at, Fn, In

### Community 46 - "z"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 47 - ".Hs"
Cohesion: 0.18
Nodes (12): delete_imported_story(), delete_market_snapshot(), ensure_imported_stories_schema(), lock_research_publication(), Serialize publication changes without holding a lock during fetches., Upgrade existing SQLite imported_stock_stories tables with typed columns., Persist or update an imported stock/commodity story atomically., Delete an imported story by asset_id. (+4 more)

### Community 48 - "Dark theme rebuild, research stories and site upgrades"
Cohesion: 0.26
Nodes (4): assessment(), generate(), assessment(), BriefingTests

### Community 49 - "vercel.json"
Cohesion: 0.29
Nodes (6): bom1, builds, crons, regions, routes, version

### Community 50 - ".od"
Cohesion: 0.08
Nodes (38): additionalProperties, properties, required, type, additionalProperties, properties, required, type (+30 more)

### Community 51 - ".i_"
Cohesion: 0.30
Nodes (3): safe_path(), StorageUnavailable, SupabaseStorage

### Community 52 - "AnalysisStore"
Cohesion: 0.08
Nodes (38): additionalProperties, properties, required, type, additionalProperties, properties, required, type (+30 more)

### Community 55 - "bn"
Cohesion: 0.06
Nodes (6): et, ie, N, ne(), nt, yt

### Community 56 - "__init__.py"
Cohesion: 0.15
Nodes (12): Exception, httpx, BriefingConfig, _number(), Configuration for the independently run news engine., A key is usable only as printable ASCII; anything else cannot go in an HTTP head, usable_key(), GeminiError (+4 more)

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 60 - "StoryParityRenderTests"
Cohesion: 0.11
Nodes (22): build_important_news(), Build dated editorial briefs from eligible feed records., important_candidates(), index_eligible(), _is_equity_ticker_story(), is_stock_specific(), keyword_pattern(), market_items() (+14 more)

### Community 61 - ".Ii"
Cohesion: 0.14
Nodes (16): collect_briefing_inputs(), clean_text(), collect_news(), discover_gdelt(), fetch_feed(), _fetch_google_news_phrase(), google_topic_title(), parse_feed() (+8 more)

### Community 62 - "at"
Cohesion: 0.05
Nodes (39): additionalProperties, properties, items, minItems, type, close, dii_pct, fii_pct (+31 more)

### Community 63 - "mn"
Cohesion: 0.40
Nodes (5): format_ist(), get_trade_edit_history(), parse_utc_datetime(), Parse any datetime, string, or timestamp into a timezone-aware UTC datetime., Format UTC timestamp to IST in various formats:     - chip: '09:20 AM' if today,

### Community 64 - "fundamentals.py"
Cohesion: 0.12
Nodes (20): analysis_detail(), build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words() (+12 more)

### Community 65 - "contracts.py"
Cohesion: 0.13
Nodes (15): additionalProperties, type, oneOf, definitions, asset, block, market, price_feed (+7 more)

### Community 66 - ".Hs"
Cohesion: 0.10
Nodes (5): be(), ft(), gt, It, zt

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "analysis_repository.py"
Cohesion: 0.12
Nodes (39): approve_all_pending_updates(), approve_pending_update(), create_research_request(), decide_research_request(), discard_all_pending_updates(), discard_pending_update(), get_admin_signals(), get_asset_bundle() (+31 more)

### Community 71 - ".Bn"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 72 - "yt"
Cohesion: 0.10
Nodes (19): ACT I — THE BUSINESS, ACT II — THE NUMBERS, ACT III — THE MARKET, ACT IV — THE VERDICT, Bharat Rasayan Limited, Chapter 10: Both Sides, Scenarios & Watchlist, Chapter 11: Key Takeaways & Concept to Master, Chapter 12: Illustrative 1-Month Volatility Outlook (+11 more)

### Community 73 - ".O_"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 74 - "_has_table"
Cohesion: 0.40
Nodes (5): count_pending_updates(), has_published_briefings_before(), _has_table(), published_briefings_between(), refresh_ledger_available()

### Community 75 - "database.py"
Cohesion: 0.14
Nodes (11): decimal, close_db(), complete_request(), Database, install_database(), _params(), Result, _row() (+3 more)

### Community 84 - "vn"
Cohesion: 0.06
Nodes (33): required, close, dii_pct, fii_pct, financial_from, financial_to, fixing, geography (+25 more)

### Community 87 - "ps"
Cohesion: 0.22
Nodes (7): bs(), gs(), hs(), ms(), ps, rs(), ws()

### Community 88 - ".Ot"
Cohesion: 0.09
Nodes (6): ci(), gi(), he(), mi, nn(), Vt()

### Community 89 - "os"
Cohesion: 0.17
Nodes (20): io, json, os, pathlib, Tests for the admin-only Gemini buy/sell Call Tracker and accuracy audit., Tests for Phase 2 & 3: Analysis routes, permissions, isolation, and learning., Daily briefing integration and access checks, without network access., Tests for IPO (ipo-v1) schema validation, view model, glossary, and portal route (+12 more)

### Community 90 - ".Ot"
Cohesion: 0.09
Nodes (8): en(), f(), hn(), ln(), rn(), tn(), us(), vn

### Community 91 - "gn"
Cohesion: 0.13
Nodes (15): tracking, news_keywords, price_feed, maxItems, minItems, type, uniqueItems, anyOf (+7 more)

### Community 92 - "analysis_market.py"
Cohesion: 0.10
Nodes (44): build_feed_snapshot(), build_market_diff(), _build_monthly_hero_series(), _complete_sessions(), derive_feed_symbol(), equity_session(), expected_completed_session(), _fmt_snap_close() (+36 more)

### Community 94 - ".Fi"
Cohesion: 0.05
Nodes (39): additionalProperties, required, close, dii_pct, fii_pct, financial_from, financial_to, fixing (+31 more)

### Community 95 - "AnalysisStore"
Cohesion: 0.16
Nodes (14): main(), Admin-operated CLI for initial research, resume, and publication., Any, Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), Run or resume staged initial research in the admin environment., run_initial_research(), AnalysisStore (+6 more)

### Community 96 - "theme.js"
Cohesion: 0.50
Nodes (7): apply(), preference(), resolved(), setPreference(), syncControls(), theme(), writeCookie()

### Community 97 - ".key"
Cohesion: 0.16
Nodes (16): build_imported_story_charts_and_forecasts(), _is_safe_url(), make_asset_id(), make_identity_key(), normalize_stock_name(), _parse_pipe_table(), parse_stock_story_markdown(), Any (+8 more)

### Community 104 - "upload.js"
Cohesion: 0.15
Nodes (4): ai(), c(), li(), oi

### Community 106 - "mi"
Cohesion: 0.09
Nodes (8): bi(), fi(), ji, pi(), qi(), ui(), vi(), wi()

### Community 114 - "price_feed"
Cohesion: 0.14
Nodes (14): price_feed, type, additionalProperties, allOf, description, properties, type, is_proxy (+6 more)

### Community 128 - "blocks"
Cohesion: 0.19
Nodes (19): api_daily_update(), Refresh public discovery links, market snapshots, and/or index levels., _build_news(), _now(), _price_candidate(), _publish(), Durable, private candidates for a combined market and news refresh., Report expected slots from the clock even if no worker started. (+11 more)

### Community 131 - "enum"
Cohesion: 0.07
Nodes (16): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., Path, DailyPriceScheduler, invalidate_prices_cache(), is_market_hours(), datetime, Check if current time is within Indian stock market trading hours (Mon-Fri 09:15, Fetch and update prices for all held stocks in parallel, saving aliases and tick (+8 more)

### Community 132 - "enum"
Cohesion: 0.14
Nodes (3): j, qt, xi

### Community 133 - ".br"
Cohesion: 0.12
Nodes (3): I, ii, xs()

### Community 134 - "gn"
Cohesion: 0.13
Nodes (4): bn, gn, T(), wn()

### Community 138 - ".Hu"
Cohesion: 0.11
Nodes (24): required, required, adjustment, category, contract, currency, effective_date, frequency (+16 more)

### Community 140 - "datasets"
Cohesion: 0.11
Nodes (24): required, required, adjustment, category, contract, currency, effective_date, frequency (+16 more)

### Community 141 - "blocks"
Cohesion: 0.31
Nodes (5): normalize_v2_story(), Normalize a validated v2 JSON document into the portal's internal story payload., _make_ipo_v1(), TestIpoStory, _validate()

### Community 145 - "properties"
Cohesion: 0.09
Nodes (23): minLength, type, properties, maxLength, minLength, pattern, type, minLength (+15 more)

### Community 146 - "label"
Cohesion: 0.10
Nodes (23): minLength, type, kpi, context, label, value, additionalProperties, properties (+15 more)

### Community 147 - "properties"
Cohesion: 0.09
Nodes (23): minLength, type, properties, maxLength, minLength, pattern, type, minLength (+15 more)

### Community 148 - "label"
Cohesion: 0.10
Nodes (23): minLength, type, kpi, context, label, value, additionalProperties, properties (+15 more)

### Community 149 - "properties"
Cohesion: 0.12
Nodes (17): additionalProperties, properties, type, contract_spec, format, pattern, type, exclusiveMinimum (+9 more)

### Community 150 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 151 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 152 - "ht"
Cohesion: 0.09
Nodes (11): drawDonut(), drawEarnings(), monthLabel(), svgElement(), kn, Pe(), qn(), qs() (+3 more)

### Community 154 - "historical_return_baseline"
Cohesion: 0.25
Nodes (9): Horizon, evaluate_forecast_outcome(), historical_return_baseline(), Any, Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome., resolve_target_date() (+1 more)

### Community 155 - "properties"
Cohesion: 0.12
Nodes (17): additionalProperties, properties, type, contract_spec, format, pattern, type, exclusiveMinimum (+9 more)

### Community 156 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 158 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 159 - "definitions"
Cohesion: 0.08
Nodes (27): additionalProperties, type, oneOf, additionalProperties, required, type, definitions, asset (+19 more)

### Community 160 - "on"
Cohesion: 0.12
Nodes (4): ni, tt, u(), _()

### Community 161 - "daily_briefing.py"
Cohesion: 0.50
Nodes (4): research_as_of, format, pattern, type

### Community 162 - "tracking"
Cohesion: 0.13
Nodes (15): tracking, news_keywords, price_feed, maxItems, minItems, type, uniqueItems, anyOf (+7 more)

### Community 164 - "DailyBriefingTests"
Cohesion: 0.21
Nodes (3): prune_daily_briefings(), get_db(), DailyBriefingTests

### Community 165 - "properties"
Cohesion: 0.14
Nodes (14): $ref, anyOf, minLength, type, properties, asset, financials_through, hook (+6 more)

### Community 166 - "properties"
Cohesion: 0.14
Nodes (14): $ref, anyOf, minLength, type, properties, asset, financials_through, hook (+6 more)

### Community 167 - "$ref"
Cohesion: 0.15
Nodes (13): items, minItems, type, items, minItems, type, $ref, blocks (+5 more)

### Community 168 - "$ref"
Cohesion: 0.15
Nodes (13): items, minItems, type, items, minItems, type, $ref, blocks (+5 more)

### Community 170 - "AdminSignalsTests"
Cohesion: 0.16
Nodes (5): openTerm(), post(), b(), k, S()

### Community 171 - "required"
Cohesion: 0.18
Nodes (11): asset, chapters, datasets, financials_through, hook, kpis, reporting_basis, research_as_of (+3 more)

### Community 172 - "required"
Cohesion: 0.18
Nodes (11): asset, chapters, datasets, financials_through, hook, kpis, reporting_basis, research_as_of (+3 more)

### Community 175 - "enum"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 181 - "story-v2.1.schema.json"
Cohesion: 0.29
Nodes (6): additionalProperties, allOf, description, $schema, title, type

### Community 182 - "dependencies"
Cohesion: 0.43
Nodes (7): high, low, open, dependencies, high, low, open

### Community 183 - "Research stories from Gemini"
Cohesion: 0.29
Nodes (6): Code and data map, Intended workflow, Issues and decisions, Prompt inventory, Research stories from Gemini, Verification

### Community 184 - "story-v2.1.schema.json"
Cohesion: 0.29
Nodes (6): additionalProperties, allOf, description, $schema, title, type

### Community 185 - "dependencies"
Cohesion: 0.43
Nodes (7): high, low, open, dependencies, high, low, open

### Community 186 - "TestStoryV21"
Cohesion: 0.24
Nodes (5): equity_v21(), silver_v21(), TestStoryV21, _validate(), _make_equity_v2()

### Community 189 - "base.py"
Cohesion: 0.27
Nodes (6): Protocol, FixtureProvider, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback., Provider adapters for stock_analysis.

### Community 191 - "ResearchRequest"
Cohesion: 0.29
Nodes (4): ResearchRequest, ResearchRun, Phase 1 unit tests for contracts and pilot fixtures., TestContractsAndFixtures

### Community 193 - "kpis"
Cohesion: 0.11
Nodes (45): analysis_briefing(), analysis_index(), api_daily_briefing(), review_pending_updates(), _add_run(), archive_page(), _boundary(), briefing_events() (+37 more)

### Community 197 - "AccessTests"
Cohesion: 0.54
Nodes (7): appendTurn(), ask(), renderTable(), setBusy(), showAnswer(), stopRequest(), textElement()

### Community 203 - "research_as_of"
Cohesion: 0.50
Nodes (4): research_as_of, format, pattern, type

### Community 208 - "on"
Cohesion: 0.13
Nodes (5): as(), ls(), on, ut, wt()

## Knowledge Gaps
- **573 isolated node(s):** `$schema`, `title`, `description`, `type`, `additionalProperties` (+568 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_db()` connect `DailyBriefingTests` to `blocks`, `enum`, `trade_parser.py`, `ValidationError`, `se`, `blocks`, `prices.py`, `database.py`, `ResearchStoryTests`, `te`, `TestAnalysisPortal`, `analysis_routes.py`, `.l`, `N`, `.Hs`, `.ju`, `kpis`, `analysis_repository.py`, `.br`, `_has_table`, `database.py`, `os`, `et`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Why does `create_app()` connect `enum` to `et`, `DailyBriefingTests`, `trade_parser.py`, `N`, `.ju`, `Appendix B: Research stories code`, `database.py`, `ValidationError`, `blocks`, `prices.py`, `database.py`, `.i_`, `TestAnalysisPortal`, `os`, `ResearchStoryTests`, `.l`, `analysis_market.py`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Why does `definitions` connect `definitions` to `gn`, `.od`, `price_feed`, `label`, `story-v2.1.schema.json`, `properties`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Path` and `secure_response()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `$schema`, `title`, `description` to the rest of the system?**
  _573 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `he` be split into smaller, more focused modules?**
  _Cohesion score 0.06554621848739496 - nodes in this community are weakly interconnected._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.07456140350877193 - nodes in this community are weakly interconnected._