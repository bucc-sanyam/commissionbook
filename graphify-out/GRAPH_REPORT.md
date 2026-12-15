# Graph Report - Commission  (2026-12-15)

## Corpus Check
- 144 files · ~309,308 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3442 nodes · 8047 edges · 151 communities (119 shown, 32 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 202 edges (avg confidence: 0.69)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b96966bc`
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
- database.py
- AGENTS.md
- Alder & Vane redesign brief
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
- ji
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
- ResearchRequest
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
- `collect_briefing_inputs()` --indirect_call--> `discover_gdelt()`  [INFERRED]
  portal/backend/daily_briefing.py → stock_analysis/news/feeds.py
- `_build_news()` --indirect_call--> `GeminiError`  [INFERRED]
  portal/backend/research_refresh.py → stock_analysis/news/gemini_client.py
- `run_admin_signals()` --references--> `BriefingConfig`  [EXTRACTED]
  portal/backend/admin_signals.py → stock_analysis/news/config.py

## Import Cycles
- None detected.

## Communities (151 total, 32 thin omitted)

### Community 0 - "he"
Cohesion: 0.05
Nodes (46): minLength, type, properties, minLength, type, anyOf, enum, type (+38 more)

### Community 2 - "pn"
Cohesion: 0.06
Nodes (5): d(), lt(), pn, un(), ys()

### Community 3 - "zi"
Cohesion: 0.05
Nodes (46): minLength, type, properties, minLength, type, anyOf, enum, type (+38 more)

### Community 5 - "create_app"
Cohesion: 0.17
Nodes (24): addRow(), authorization(), checkRow(), commitSubmission(), csrfToken(), extractTrades(), goToStep(), handleFiles() (+16 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.10
Nodes (3): cs(), ds(), Ts()

### Community 7 - "trade_parser.py"
Cohesion: 0.08
Nodes (46): math, SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text() (+38 more)

### Community 8 - "oi"
Cohesion: 0.20
Nodes (9): 1. High-Level Architecture, 2. Core Modules & Every Function, A. `stock_analysis/contracts.py`, B. `stock_analysis/persistence.py` — `AnalysisStore`, C. `stock_analysis/graph.py` — `run_initial_research`, D. `stock_analysis/observability.py` — `record_stage_trace`, E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`, F. `stock_analysis/cli.py` (+1 more)

### Community 10 - "lightweight-charts.js"
Cohesion: 0.05
Nodes (18): ae(), bt(), di(), dt, E, ee(), ei, Fn (+10 more)

### Community 11 - "an"
Cohesion: 0.07
Nodes (5): renderChartAndTable(), themeColors(), an(), ct, we

### Community 13 - "ValidationError"
Cohesion: 0.10
Nodes (33): hashlib, _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), get_storage() (+25 more)

### Community 14 - "se"
Cohesion: 0.06
Nodes (65): HTMLParser, itsdangerous, api_research_chat(), _add_block_evidence(), _add_chapter_evidence(), _add_curated_evidence(), _add_ipo_structured_evidence(), _add_ipo_subscription_evidence() (+57 more)

### Community 15 - "te"
Cohesion: 0.17
Nodes (4): synthetic_candles(), _hero_data(), Publish the Silver v2.1 fixture through /analysis/import with patched candles., StoryParityFeedTests

### Community 16 - "prices.py"
Cohesion: 0.08
Nodes (31): concurrent_futures, _candles_from_result(), _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_stock_quote(), format_ist_timestamp(), get_all_held_stocks() (+23 more)

### Community 17 - "database.py"
Cohesion: 0.04
Nodes (87): click, defusedxml_common, flask, hmac, openpyxl, openpyxl_cell_cell, openpyxl_styles, openpyxl_utils_exceptions (+79 more)

### Community 18 - "u"
Cohesion: 0.08
Nodes (3): Ce(), ke(), te()

### Community 19 - "ht"
Cohesion: 0.12
Nodes (10): Asset, Evidence, Forecast, Any, Quote, Report, Series, _build_observed_quotes() (+2 more)

### Community 21 - "app.js"
Cohesion: 0.14
Nodes (14): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+6 more)

### Community 22 - "TestAnalysisPortal"
Cohesion: 0.12
Nodes (32): _attach_run_timeline(), _best_snapshot(), build_signal_contexts(), build_signals_dashboard(), _clean_text(), _coerce_ipo_binary_action(), evaluate_signal_row(), evaluate_single_admin_signal() (+24 more)

### Community 23 - "analysis_routes.py"
Cohesion: 0.16
Nodes (5): _full_equity_v21(), _full_silver_v21(), Complete equity v2.1: 5 annual rows, 3 peers, 4 ownership quarters, a full     b, Silver v2.1 extended with a chartable 4-row balances group (same period, group a, StoryParityRenderTests

### Community 24 - "u"
Cohesion: 0.20
Nodes (10): enum, benchmark, commodity, continuous_futures, equity, etf, futures, spot (+2 more)

### Community 25 - ".Ot"
Cohesion: 0.18
Nodes (17): build_daily_briefing(), _clean_assessment(), _clean_text(), _distinct_ids(), _none(), Assemble, validate and resume a news-impact briefing., _unique_rows(), item_facts() (+9 more)

### Community 26 - "ResearchStoryTests"
Cohesion: 0.09
Nodes (17): build_index_snapshot(), _intraday_quote(), _pct(), Return a same-day intraday level (measured against the last complete close), or, Build the compact index card payload from one fetch_index_chart result., BuildIndexSnapshotTests, FetchIndexChartTests, index_candles() (+9 more)

### Community 27 - ".l"
Cohesion: 0.06
Nodes (37): admin_signals_view(), analysis_glossary(), api_calculate_term(), api_check_concept(), api_daily_briefing(), api_get_glossary(), api_refresh_health(), api_refresh_run() (+29 more)

### Community 28 - "j"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 29 - "on"
Cohesion: 0.17
Nodes (31): build_imported_story_view_model(), build_ipo_summary(), _build_market_from_v2(), build_summary_payload(), _complete_annual_rows(), _demand_from_balances(), _events_from_timeline(), _fmt_comma() (+23 more)

### Community 30 - "ks"
Cohesion: 0.06
Nodes (33): properties, close, dii_pct, fii_pct, financial_from, financial_to, geography, group (+25 more)

### Community 31 - ".Ab"
Cohesion: 0.17
Nodes (15): functools, _adds_context(), _complete_sentence(), _detail(), distinct_facts(), _numbers(), Extract distinct, source-verifiable facts from bounded feed descriptions., Also works on old payloads whose first report paragraph copied the summary. (+7 more)

### Community 33 - "c"
Cohesion: 0.16
Nodes (14): logging, Admin-operated CLI for initial research, resume, and publication., AnalysisConfig, Configuration for stock_analysis workflows, budgets, and publication defaults., Typed data contracts and validation shared at the stock_analysis boundary., ResearchRun, Time-bounded incremental update entry point for Vercel., Staged research workflow with durable checkpoints. (+6 more)

### Community 34 - "push.py"
Cohesion: 0.24
Nodes (30): ValueError, Raised when pasted Markdown fails validation, with line/chapter context., StoryImportError, _is_finite_number(), _is_safe_http_url(), looks_like_json_candidate(), _normalize_source_url(), _normalize_verdict_items() (+22 more)

### Community 35 - "yn"
Cohesion: 0.20
Nodes (20): analysis_briefing(), _add_run(), archive_page(), _boundary(), briefing_events(), briefing_view(), _legacy_events(), library_highlights() (+12 more)

### Community 36 - "et"
Cohesion: 0.08
Nodes (4): ge(), O(), se(), xe

### Community 41 - ".Jp"
Cohesion: 0.14
Nodes (13): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+5 more)

### Community 43 - "build_technical_snapshot"
Cohesion: 0.16
Nodes (16): statistics, atr_series(), build_technical_snapshot(), _human(), max_drawdown(), _money(), _pct(), Any (+8 more)

### Community 44 - "SupabaseStorage"
Cohesion: 0.25
Nodes (15): alpha(), barChart(), baseOptions(), colors(), cssVar(), drawAll(), drawFundamentals(), drawOutlook() (+7 more)

### Community 45 - "ji"
Cohesion: 0.08
Nodes (4): at, In, ss(), us()

### Community 46 - "z"
Cohesion: 0.06
Nodes (35): 10. Admin research and daily updates, 11. LangGraph workflow, 12. Forecast methodology and evaluation, 13. API and user flows, 14. Implementation phases and acceptance, 15. Costs and external dependencies, 16. Context-efficient implementation handoff, 17. Copy-and-paste implementation prompt (+27 more)

### Community 47 - ".Hs"
Cohesion: 0.17
Nodes (17): count_pending_updates(), delete_imported_story(), delete_market_snapshot(), ensure_imported_stories_schema(), has_published_briefings_before(), _has_table(), lock_research_publication(), prune_daily_briefings() (+9 more)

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

### Community 54 - "ct"
Cohesion: 0.40
Nodes (4): main(), Extract dated standard GOLD futures closes from an official UDiFF CSV., read_mcx_gold_bhavcopy(), TestCliTools

### Community 55 - "bn"
Cohesion: 0.07
Nodes (5): et, ie, mn, N, ne()

### Community 56 - "__init__.py"
Cohesion: 0.16
Nodes (11): Exception, BriefingConfig, _number(), Configuration for the independently run news engine., A key is usable only as printable ASCII; anything else cannot go in an HTTP head, usable_key(), GeminiError, generate_json() (+3 more)

### Community 57 - ".Ou"
Cohesion: 0.07
Nodes (3): sn(), Vt(), wn()

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 60 - "StoryParityRenderTests"
Cohesion: 0.14
Nodes (20): build_important_news(), Build dated editorial briefs from eligible feed records., important_candidates(), index_eligible(), _is_equity_ticker_story(), is_stock_specific(), keyword_pattern(), market_items() (+12 more)

### Community 61 - ".Ii"
Cohesion: 0.12
Nodes (19): datetime, httpx, clean_text(), collect_news(), discover_gdelt(), fetch_feed(), _fetch_google_news_phrase(), google_topic_title() (+11 more)

### Community 62 - "at"
Cohesion: 0.05
Nodes (37): properties, close, dii_pct, fii_pct, financial_from, financial_to, geography, group (+29 more)

### Community 63 - "mn"
Cohesion: 0.40
Nodes (5): format_ist(), get_trade_edit_history(), parse_utc_datetime(), Parse any datetime, string, or timestamp into a timezone-aware UTC datetime., Format UTC timestamp to IST in various formats:     - chip: '09:20 AM' if today,

### Community 64 - "fundamentals.py"
Cohesion: 0.09
Nodes (33): analysis_detail(), build_fundamental_price_divergence(), build_fundamental_story(), build_peer_valuation_summary(), build_shareholding_story(), cagr(), _classify_position(), join_words() (+25 more)

### Community 65 - "contracts.py"
Cohesion: 0.13
Nodes (15): additionalProperties, type, oneOf, definitions, asset, block, market, price_feed (+7 more)

### Community 66 - ".Hs"
Cohesion: 0.12
Nodes (4): be(), ft(), gt, It

### Community 67 - ".l"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 68 - "analysis_repository.py"
Cohesion: 0.13
Nodes (41): approve_all_pending_updates(), approve_pending_update(), create_research_request(), decide_research_request(), discard_all_pending_updates(), discard_pending_update(), get_admin_signals(), get_asset_bundle() (+33 more)

### Community 71 - ".Bn"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 72 - "yt"
Cohesion: 0.10
Nodes (19): ACT I — THE BUSINESS, ACT II — THE NUMBERS, ACT III — THE MARKET, ACT IV — THE VERDICT, Bharat Rasayan Limited, Chapter 10: Both Sides, Scenarios & Watchlist, Chapter 11: Key Takeaways & Concept to Master, Chapter 12: Illustrative 1-Month Volatility Outlook (+11 more)

### Community 73 - ".O_"
Cohesion: 0.50
Nodes (4): items, minItems, type, kpis

### Community 75 - "database.py"
Cohesion: 0.16
Nodes (7): close_db(), complete_request(), Database, install_database(), _params(), Result, _row()

### Community 84 - "vn"
Cohesion: 0.06
Nodes (34): additionalProperties, required, dii_pct, fii_pct, financial_from, financial_to, geography, group (+26 more)

### Community 87 - "ps"
Cohesion: 0.23
Nodes (6): bs(), hs(), ms(), ps, rs(), ws()

### Community 88 - ".Ot"
Cohesion: 0.10
Nodes (4): gi(), he(), nn(), yt

### Community 89 - "os"
Cohesion: 0.17
Nodes (22): decimal, io, json, os, pathlib, init_local(), Tests for the admin-only Gemini buy/sell Call Tracker and accuracy audit., Daily briefing integration and access checks, without network access. (+14 more)

### Community 90 - ".Ot"
Cohesion: 0.12
Nodes (7): en(), f(), hn(), ln(), rn(), tn(), vn

### Community 91 - "gn"
Cohesion: 0.13
Nodes (15): tracking, news_keywords, price_feed, maxItems, minItems, type, uniqueItems, anyOf (+7 more)

### Community 92 - "analysis_market.py"
Cohesion: 0.09
Nodes (44): build_feed_snapshot(), build_illustrative_outlook(), build_market_diff(), _build_monthly_hero_series(), _complete_sessions(), derive_feed_symbol(), equity_session(), expected_completed_session() (+36 more)

### Community 94 - ".Fi"
Cohesion: 0.06
Nodes (34): additionalProperties, required, dii_pct, fii_pct, financial_from, financial_to, geography, group (+26 more)

### Community 95 - "AnalysisStore"
Cohesion: 0.20
Nodes (10): Any, Claim due work for enabled assets within wall-clock budget and return counts., run_bounded_daily_updates(), Run or resume staged initial research in the admin environment., run_initial_research(), AnalysisStore, Any, File-backed transactional store for runs, checkpoints, and published pointers. (+2 more)

### Community 96 - "theme.js"
Cohesion: 0.50
Nodes (7): apply(), preference(), resolved(), setPreference(), syncControls(), theme(), writeCookie()

### Community 97 - ".key"
Cohesion: 0.14
Nodes (17): build_imported_story_charts_and_forecasts(), _is_safe_url(), make_asset_id(), make_identity_key(), normalize_stock_name(), _parse_pipe_table(), parse_stock_story_markdown(), Any (+9 more)

### Community 104 - "upload.js"
Cohesion: 0.10
Nodes (5): ai(), li(), oi, si, y()

### Community 106 - "mi"
Cohesion: 0.12
Nodes (7): bi(), fi(), mi, pi(), ui(), vi(), wi()

### Community 114 - "price_feed"
Cohesion: 0.13
Nodes (15): additionalProperties, type, oneOf, definitions, asset, block, market, price_feed (+7 more)

### Community 128 - "blocks"
Cohesion: 0.25
Nodes (16): _build_news(), _now(), _price_candidate(), _publish(), Durable, private candidates for a combined market and news refresh., Report expected slots from the clock even if no worker started., _refresh_part(), resume() (+8 more)

### Community 131 - "enum"
Cohesion: 0.13
Nodes (5): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., Path, configure_app(), create_app(), TestEquityStoryNewSections

### Community 132 - "enum"
Cohesion: 0.11
Nodes (4): j, nt, qt, xi

### Community 133 - ".br"
Cohesion: 0.18
Nodes (3): Cn, I, xs()

### Community 138 - ".Hu"
Cohesion: 0.11
Nodes (24): required, required, adjustment, category, contract, currency, effective_date, frequency (+16 more)

### Community 140 - "datasets"
Cohesion: 0.11
Nodes (24): required, required, adjustment, category, contract, currency, effective_date, frequency (+16 more)

### Community 141 - "blocks"
Cohesion: 0.26
Nodes (5): normalize_v2_story(), Normalize a validated v2 JSON document into the portal's internal story payload., _make_ipo_v1(), TestIpoStory, _validate()

### Community 145 - "properties"
Cohesion: 0.09
Nodes (23): minLength, type, properties, maxLength, minLength, pattern, type, minLength (+15 more)

### Community 146 - "label"
Cohesion: 0.12
Nodes (19): minLength, type, kpi, context, label, value, additionalProperties, properties (+11 more)

### Community 147 - "properties"
Cohesion: 0.09
Nodes (23): minLength, type, properties, maxLength, minLength, pattern, type, minLength (+15 more)

### Community 148 - "label"
Cohesion: 0.10
Nodes (23): minLength, type, kpi, context, label, value, additionalProperties, properties (+15 more)

### Community 149 - "properties"
Cohesion: 0.10
Nodes (20): additionalProperties, properties, type, pattern, type, contract_spec, format, pattern (+12 more)

### Community 150 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 151 - "properties"
Cohesion: 0.11
Nodes (19): $ref, $ref, $ref, $ref, additionalProperties, properties, required, type (+11 more)

### Community 152 - "ht"
Cohesion: 0.06
Nodes (8): ht, kn, Pe(), qn(), R(), st, xn(), Zn

### Community 154 - "historical_return_baseline"
Cohesion: 0.24
Nodes (10): Horizon, evaluate_forecast_outcome(), historical_return_baseline(), Any, Horizon target-date resolution, baseline quantile model, and outcome evaluation., Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offse, Transparent historical-return baseline; exposes insufficient history., Evaluate a preserved forecast against actual observed outcome. (+2 more)

### Community 155 - "properties"
Cohesion: 0.10
Nodes (20): additionalProperties, properties, type, pattern, type, contract_spec, format, pattern (+12 more)

### Community 156 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 158 - "properties"
Cohesion: 0.12
Nodes (17): anyOf, minLength, pattern, type, date, id, publisher, title (+9 more)

### Community 159 - "definitions"
Cohesion: 0.12
Nodes (17): additionalProperties, required, type, chapter, source, answer, blocks, date (+9 more)

### Community 160 - "on"
Cohesion: 0.06
Nodes (12): bn, G(), Hi(), ki, ni, T(), tt, u() (+4 more)

### Community 161 - "daily_briefing.py"
Cohesion: 0.50
Nodes (4): research_as_of, format, pattern, type

### Community 162 - "tracking"
Cohesion: 0.13
Nodes (15): tracking, news_keywords, price_feed, maxItems, minItems, type, uniqueItems, anyOf (+7 more)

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
Cohesion: 0.09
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
Cohesion: 0.22
Nodes (6): equity_v21(), Tests for the additive v2.1 fields: tracking, event label/affects, scenario name, silver_v21(), TestStoryV21, _validate(), _make_equity_v2()

### Community 189 - "base.py"
Cohesion: 0.27
Nodes (6): Protocol, FixtureProvider, MarketDataProvider, Any, Provider adapter interfaces and fixture-backed fallback., Provider adapters for stock_analysis.

### Community 191 - "ResearchRequest"
Cohesion: 0.28
Nodes (3): ResearchRequest, Phase 1 unit tests for contracts and pilot fixtures., TestContractsAndFixtures

### Community 193 - "kpis"
Cohesion: 0.18
Nodes (24): analysis_index(), review_pending_updates(), assessment_view(), asset_contexts(), asset_news(), briefing_config(), _briefing_diff_and_sources(), collect_briefing_inputs() (+16 more)

### Community 196 - "ResearchRequest"
Cohesion: 0.20
Nodes (8): drawDonut(), drawEarnings(), monthLabel(), svgElement(), gs(), qs(), Zs(), zt

### Community 197 - "AccessTests"
Cohesion: 0.54
Nodes (7): appendTurn(), ask(), renderTable(), setBusy(), showAnswer(), stopRequest(), textElement()

### Community 203 - "research_as_of"
Cohesion: 0.50
Nodes (4): research_as_of, format, pattern, type

### Community 208 - "on"
Cohesion: 0.14
Nodes (5): as(), ls(), on, ut, wt()

## Knowledge Gaps
- **573 isolated node(s):** `$schema`, `title`, `description`, `type`, `additionalProperties` (+568 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_db()` connect `.Hs` to `blocks`, `enum`, `trade_parser.py`, `ValidationError`, `se`, `blocks`, `prices.py`, `database.py`, `ResearchStoryTests`, `te`, `TestAnalysisPortal`, `analysis_routes.py`, `.l`, `DailyBriefingTests`, `N`, `.Fc`, `.ju`, `kpis`, `analysis_repository.py`, `.br`, `database.py`, `os`, `et`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Why does `vn` connect `.Ot` to `on`, `pn`, `lightweight-charts.js`, `an`, `AdminSignalsTests`, `.Ot`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Why does `f()` connect `.Ot` to `on`, `pn`, `enum`, `ki`, `lightweight-charts.js`, `c`, `zi`, `AdminSignalsTests`, `lightweight-charts.js`, `an`, `ds`, `ji`, `yi`, `bn`, `ps`, `.Ot`, `.Ou`, `ht`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `create_app()` (e.g. with `Path` and `secure_response()`) actually correct?**
  _`create_app()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `$schema`, `title`, `description` to the rest of the system?**
  _573 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `he` be split into smaller, more focused modules?**
  _Cohesion score 0.050241545893719805 - nodes in this community are weakly interconnected._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.061343204653622425 - nodes in this community are weakly interconnected._