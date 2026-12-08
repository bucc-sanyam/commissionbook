# Private market analysis and learning portal

Implementation handoff prepared on 8 December 2026.

This document specifies the agreed product and a staged implementation. The existing interactive preview is a visual reference. All figures and forecasts in that preview are illustrative. The requirements here take precedence where the preview differs, including MCX pricing and theme behavior.

## 1. Product and permissions

The portal serves the existing signed-in clients and administrators.

| Role | Allowed actions |
| --- | --- |
| Client | Read published research, explore forecasts and evidence, open definitions, use educational calculators, answer concept checks, save vocabulary, request research from the admin |
| Admin | Review requests, select assets, initiate initial research in the admin environment, review drafts, publish research, manage automatic updates and inspect failures |
| Scheduled update process | Refresh already enabled assets within the admin's publication policy and configured resource limits |

A client research request is a message to the admin's request queue. It requires an admin decision before any research job exists. Viewing a page, opening a chart, changing a horizon, using a calculator or submitting a client request must have zero research-provider calls.

All clients can read the shared published research library. Their learning history and submitted requests belong to their own account. Reports describe the asset and use market data. Account balances, private trades and client identifiers are unnecessary inputs to the research model.

Initial examples are BLS Polymers, Technocraft Ventures and MCX GOLD. Resolve each equity to its verified exchange instrument and ISIN. BLS Polymers and Technocraft Ventures must have distinct canonical identifiers and provider mappings.

### Publication defaults

- Admin reviews and publishes each first complete report.
- Publication enables daily incremental updates for that asset.
- Validated daily updates can publish automatically. The admin can instead select review-before-publication per asset.
- A significant change in outlook receives a prominent change explanation. The admin can configure such changes to require review.
- Failed validation retains the last complete published version, with its timestamp and update status.

## 2. Approved page structure

Add Analysis to the admin sidebar and the client sidebar, including their mobile navigation.

The Analysis landing page lists published assets with asset name, latest analysis time and a short summary. Clients have a Request research action and a view of their own request status. Admins also see drafts, pending requests and update status.

An asset page follows this order.

| Region | Required content |
| --- | --- |
| Header | Asset name, exchange, current price, units, price timestamp, analysis timestamp and data freshness |
| Top left | Forecast chart, horizon selector and matching downside, central and upside figures |
| Top right | Plain-language analysis summary, strongest supporting evidence, primary risk and conditions that would change the view |
| Below the top panels | What changed today, linked to the affected assumptions and evidence |
| Evidence | Supporting and conflicting findings with source links and dates |
| Fundamentals | Relevant business, financial, ownership, valuation and peer information for equities |
| Commodity drivers | Rates, currencies, demand, supply and relevant world developments for gold |
| Technical analysis | Price trend, momentum, volatility, volume and relevant patterns with their limitations |
| News and sentiment | Relevant developments, their source quality and the observed interpretation |
| Learning | One contextual lesson, small worked examples, concept checks and saved vocabulary |
| History | Original forecasts, subsequent revisions, outcomes and research sources |

Desktop uses roughly equal forecast and summary columns. Mobile stacks these panels and keeps the chart legible. Keep section order stable as evidence changes. Rank items within a section by materiality, source quality and freshness.

The summary should fit in a short paragraph and a few supporting points. Expand detailed analysis on demand. Put relevant risks beside the outlook. Use clear empty states for unavailable data, short listing history and unsupported metrics.

## 3. Forecast chart

### Required behavior

- Provide one week, one month, three months, six months and one year.
- Show dated observed prices as a solid line and future scenarios with distinct line styles and labels.
- Mark the forecast issue date and selected target date.
- Draw downside, central and upside scenario endpoints. A shaded scenario range is appropriate when supported by the chart implementation.
- Label the vertical axis with the actual quote unit. Equity prices use rupees per share. MCX GOLD uses rupees per 10 grams.
- Label the horizontal axis with dates and maintain chronological spacing.
- Hover, touch and keyboard-accessible values expose the date, price, series identity and data status.
- Keep a compact accessible data table or value list alongside the chart.
- Chart endpoints, displayed return percentages and numeric outlook cards must come from the same forecast response.
- Switching horizons changes the target and displayed range without making a research call.
- Switching themes updates existing chart instances without resetting the selected asset or horizon.
- Preserve provider gaps and missing history. Render an explanation when a forecast is unavailable.

If a model produces terminal values only, show the endpoints and label any connecting lines as visual scenario guides. Daily projected values require a model that actually produces a daily path. Display statistical interval coverage only when it has been measured. Until then, use the label Scenario range.

Avoid adding a manually chosen daily price path or arbitrary percentages to make a chart look complete. A production forecast record must identify the model, inputs, data cutoff and evaluation status.

### Library choice

The repository includes TradingView Lightweight Charts 4.1.1 at \`portal/static/lightweight-charts.js\`. Reuse its installed API, including \`addLineSeries\`, and existing chart integration patterns. Inspect the version before writing integration code. Implement the required observed and scenario lines first. Add range shading through a compatible extension only if it remains readable and maintainable.

Preserve required library notices and attribution. Use a resize observer and destroy chart instances when their page component is removed.

## 4. MCX GOLD identity, price and forecasts

Use actual MCX data for the gold page. A dollar gold quote converted into rupees is an educational comparison with a different data identity.

The standard MCX GOLD contract is quoted per 10 grams and has a 1 kilogram trading unit. Each futures contract has an expiry. Read current specifications and contract metadata from the selected provider. [MCX quote and units](https://www.mcxindia.com/en/market-data/get-quote/FUTCOM/GOLD/05FEB2027), [MCX contract specifications](https://www.mcxindia.com/en/products/bullion/gold)

### Header and quote record

Display MCX GOLD, the selected contract and expiry, ₹ / 10 g, feed timestamp and whether the quote is real-time, delayed or end-of-day. Store the exchange, product, provider instrument ID, contract expiry, quotation unit, lot size, currency, timestamp and provider together.

Choose the nearest eligible unexpired contract using exchange metadata and a documented liquidity rule. Display the actual selection. Avoid permanently embedding an example expiry in application code.

### Long-horizon target

A single expiring contract supports forecasts only through its expiry. To support all five product horizons, introduce a clearly labeled rolling MCX GOLD reference series.

Use the provider's documented rolling series if its terms and construction are suitable. Otherwise, define and version an explicit rollover rule using available contracts and the MCX trading calendar. Specify when contracts change, how gaps are handled and whether historical prices are adjusted.

Store the active contract quote and the rolling research reference as separate series identities. The forecast panel must identify which series it predicts. Mark roll dates on the reference chart and retain the mapping used for every forecast evaluation.

The initial implementation may show unavailable long-horizon forecasts while this reference and evaluation are being validated. Keep those horizons visible with the reason.

### Commodity teaching

Start with quote unit versus lot size. In an illustrative example, a ₹100 move per 10 g corresponds to ₹10,000 for a 1 kg GOLD lot before costs. Explain that lot size, margin and contract exposure are different quantities.

Additional terms include expiry, rollover, futures, spot, open interest, volatility, USD/INR and real yield. Global dollar prices can appear as contextual evidence, with their own units.

MCX offers several feed types, and intended display and redistribution depend on the data agreement. Select a feed that covers the private portal's use. [MCX data services](https://www.mcxindia.com/faq/technology-services)

## 5. Light and dark themes across the website

### Light theme

Use the current production light-theme tokens in \`portal/static/style.css\`. At planning time, these include the values below. Recheck the stylesheet at implementation time and preserve the then-current light design.

| Token | Current light value |
| --- | --- |
| Background | #f8f6f0 |
| Card | #ffffff |
| Primary text | #202529 |
| Muted text | #565f62 |
| Border | #dcd8cf |
| Accent | #542d49 |
| Accent hover | #402238 |
| Soft accent | #ede3eb |
| Positive | #236146 |
| Negative | #913e42 |
| Amber | #906527 |
| Sidebar | #29232b |

### Dark theme

Use the approved preview's dark palette as the starting specification.

| Semantic role | Proposed dark value |
| --- | --- |
| Page background | #211e22 |
| Card or dialog surface | #2c272d |
| Primary text | #eee7ed |
| Muted text | #bbb0bc |
| Border | #4b424d |
| Main accent | #deb4d1 |
| Soft accent | #3b2e39 |
| Positive | #9cd6bc |
| Negative | #f3b2a6 |
| Gold or caution accent | #dec17f |

Map these semantic roles onto the existing stylesheet variables. Add any missing foreground-on-accent and chart-specific tokens so text remains readable. Retain DM Sans and the portal's existing typography conventions.

### Theme implementation requirements

- Add Light, Dark and System choices to accessible account controls.
- Use a root theme attribute and resolve the preference before the first paint.
- Default existing users to the current light appearance until they select another preference.
- Persist the choice locally. Apply system changes only while System is selected.
- Handle unavailable browser storage gracefully.
- Apply the theme to admin pages, client pages, navigation, tables, inputs, menus, alerts, dialogs, login, upload, payment and error views.
- Audit inline and hardcoded colors in templates and JavaScript-generated elements. Use semantic tokens where those colors affect the theme.
- Update existing charts as well as the new forecast chart.
- Keep print and exported-document styling explicit.
- Check contrast and focus visibility in both themes. Pair chart colors and gain/loss colors with labels or line styles.

Theme work changes presentation throughout the website. Existing ledger actions, authentication, payments, uploads, alerts and ticker schedules remain regression-test targets.

## 6. Contextual learning

Every supported market term can open an explanation by click, tap or keyboard. Start with frequently used terms and extend the glossary deliberately.

### Explanation content

1. One short definition in language suitable for a reader who has completed school.
2. Why the term matters for the selected asset.
3. Its formula, where a formula applies.
4. The exact example inputs, units and period.
5. A small interactive calculation where it aids understanding.
6. One limitation or common interpretation mistake.
7. One question checking understanding, with explanatory feedback.
8. Save for review and a link to the source.

Use reviewed, versioned definitions shared across reports. Generated research should reference glossary identifiers. A language model can draft lesson text, with definitions and mathematical rules checked before publication.

### Initial equity terms

| Term | Explanation and checks |
| --- | --- |
| P/E | Price divided by annual earnings per share. Specify trailing or forward earnings, period and reporting basis. Explain non-positive and exceptional earnings. |
| P/B | Price divided by recorded net assets per share. Explain asset quality, sector context and non-positive book value. |
| Face value | Amount assigned to a share in share-capital records. Explain splits and percentage-based dividend announcements. |
| EPS | Earnings attributed to each share under the selected accounting basis. Show period and diluted/basic choice. |
| Cash flow | Actual money moving through the business. Connect it to reported profit and customer collections. |
| Order book | Contracted work awaiting execution. Link it to delivery, costs, revenue recognition and payment timing. |
| RSI | A momentum calculation based on recent gains and losses, with its lookback and limitations. |

BLS Polymers lessons can connect input costs, margins and valuation. Technocraft Ventures lessons can connect contracted work, execution and cash collection. These are teaching contexts, not automatic conclusions about either company.

### Learning progression

- Offer one relevant daily concept per client based on the assets they view and their saved terms.
- Track viewed, saved, attempted and correctly answered states separately.
- Offer review after configurable intervals, initially 1, 3 and 7 days after a successful check.
- An incorrect response receives an explanation and an earlier review opportunity.
- Use alternate examples for review so the client practices the concept.
- Keep a vocabulary notebook with term, progress and next review date.
- Learning progress persists per signed-in account. Opening a page or saving a term does not imply mastery.

Use accessible dialogs with focus placement, focus containment, Escape, a visible close action and focus restoration. Support narrow screens and readable calculator feedback.

The learning approach draws on short lessons and quizzes, expandable metric explanations and contextual knowledge checks. [Varsity](https://zerodha.com/varsity/), [Tickertape scorecards](https://www.tickertape.in/blog/introducing-scorecard-stock-analysis-got-quicker-and-better-with-quantitative-insights/), [CME gold education](https://www.cmegroup.com/education/lessons/product-gold)

## 7. Module ownership and integration

Keep research development within \`stock_analysis/\`. Keep HTTP handlers, permission checks, templates, assets and theme work within \`portal/\`.

Use shared PostgreSQL persistence in production, with analysis-owned tables and a small versioned result contract. Portal handlers read published records and create admin-approved work records. Initial research runs in an admin-controlled Python environment. Daily bounded updates execute on Vercel.

The analysis package must run without a Flask application, client session or imports from portal route code. Its dependencies should be independent. Thin portal adapters can import lightweight contracts and the bounded update entry point.

### Proposed file map

Create each file when its implementation phase needs it.

| Path | Responsibility |
| --- | --- |
| stock_analysis/contracts.py | Typed data contracts and validation shared at the boundary |
| stock_analysis/config.py | Provider, model, budget, schedule and publication settings |
| stock_analysis/providers/ | Market, fundamentals, filings, news and macro adapters |
| stock_analysis/calculations/ | Reproducible ratios, indicators, corporate actions and commodity series |
| stock_analysis/graph.py | Initial and incremental LangGraph workflows |
| stock_analysis/persistence.py | Analysis storage, versions, job leases and transactions |
| stock_analysis/forecasting/ | Horizon models, scenarios, evaluation and calibration |
| stock_analysis/learning/ | Glossary, lessons, calculation rules and concept checks |
| stock_analysis/prompts/ | Versioned prompts and structured-output specifications |
| stock_analysis/observability.py | Langfuse initialization and trace metadata |
| stock_analysis/cli.py | Admin-operated initial research and resume commands |
| stock_analysis/daily_updates.py | Time-bounded incremental update entry point for Vercel |
| stock_analysis/migrations/ | Versioned analysis data migrations owned by this module |
| stock_analysis/tests/ | Calculation, provider, graph, forecast and retry tests |
| stock_analysis/requirements.txt | Full research environment dependencies |
| stock_analysis/requirements-updates.txt | Dependencies needed by the Vercel update path |
| portal/backend/analysis_routes.py | Shared read routes, client requests and admin actions |
| portal/backend/analysis_repository.py | Small adapter using the portal's existing database access |
| portal/templates/analysis/ | Library, detail page, request queue and learning partials |
| portal/static/analysis.js | Chart, horizon, glossary and learning interactions |
| portal/static/analysis.css | Analysis-specific layout |
| portal/static/theme.js | Preference and first-paint theme behavior |
| portal/static/style.css | Existing light tokens and website-wide dark overrides |

The admin navigation is in \`portal/templates/base.html\`. The client overrides the shell in \`portal/templates/portal.html\`. Update both entry points and active states.

The existing admin-only and client-only decorators are different. Add a deliberate admin-or-client read guard that participates in existing session revocation and active-account checks. Client-specific writes still derive identity from the session.

## 8. Data contracts and persistence

| Record | Minimum fields |
| --- | --- |
| Asset | Stable ID, name, asset type, exchange, ISIN when applicable, provider mappings, currency, units, research-enabled status |
| Series | ID, underlying asset, contract/rolling/adjusted identity, expiry, roll policy version and adjustment basis |
| Quote or candle | Series ID, timestamp, currency/unit, provider, retrieval time, OHLCV when available, completeness and delay status |
| Evidence | ID, asset, canonical URL, publisher, published time, retrieved time, document/reporting period, content hash, revision and coverage status |
| Research request | Request ID, requesting client, asset text or resolved ID, note, status, admin decision and timestamps |
| Run | ID, asset, initial/update kind, cutoff, unique idempotency key, state, lease, checkpoint, attempts, model/config versions, costs and error |
| Report | ID, asset, version, cutoff, sections, cited evidence IDs, quality checks, publication state and published time |
| Forecast | ID, series ID, issue time, fixed target date, horizon, anchor price, scenario values, model version, evaluation status and source report |
| Forecast revision | New forecast ID, prior forecast ID and reason, preserving the prior record |
| Evaluation | Forecast ID, actual observed outcome, basis, observation time and error/coverage metrics |
| Glossary entry | Stable term ID, version, definition, formula, applicability, source and review date |
| Learning progress | Principal type/ID, term/version, viewed/saved/attempted timestamps, answer status and next review |

Use UTC for storage and IST for presentation. Store publication, reporting and retrieval times independently. Each claim references evidence. Each calculated number references input records, units and calculation version.

Use foreign keys, unique keys and indexes for normal reads and job claiming. Scope learning and request queries by the authenticated principal. Apply appropriate database access policies to new tables.

Publish report, forecast records and the pointer to the latest published version in one transaction. A partial or retried run must not expose half a report.

Preserve the existing local portal development flow. Provide local schema support for portal-facing analysis tests, with PostgreSQL integration tests for production-specific leases and checkpoint behavior.

## 9. Tools and data acquisition

| Need | Initial implementation direction |
| --- | --- |
| Workflow | LangGraph with durable checkpoints and structured state |
| Execution tracing | Langfuse integration for calls, errors, latency, tokens, cost and evaluation metadata |
| Technical indicators | TA-Lib or another maintained, tested library with equivalent verified definitions |
| Indian equity fundamentals | Structured licensed feed plus official company/exchange filings |
| MCX quotes and contracts | MCX or an authorized provider with the required contract metadata and display terms |
| News discovery | Existing Tavily integration or another documented search API with dates, domains and citations |
| Global events | GDELT where coverage and language support fit the asset |
| Numeric forecasts | Reproducible quantitative models and historical evaluation |
| Explanations | Configurable language model using retrieved evidence and calculated values |

Community packages reduce connector and indicator work. Verify maintenance, licenses, coverage and dependency compatibility before adopting one. Pin a tested dependency set and keep secrets server-side.

Provider selection needs a short capability check using the actual three pilot instruments. Verify history length, financial periods, corporate actions, contract metadata, news coverage, rate limits and portal usage terms. Record gaps explicitly.

The first research run collects the available history and records its coverage. Daily updates request new or revised records. Deduplicate syndicated news and retain corrections to filings.

Read web documents as untrusted data. Tool instructions come from the application. Constrain retrieved content size and validate provider responses before storage.

LangGraph provides persistence and recovery, while Langfuse captures model and tool execution. Configure durable storage and bounded trace flushing for deployment. [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [Langfuse integration](https://langfuse.com/integrations/frameworks/langchain)

## 10. Admin research and daily updates

### Initial research

1. Client submits a request or admin chooses an asset.
2. Admin reviews the asset identity and approves research.
3. Admin initiates the initial research command in the configured admin environment.
4. LangGraph gathers historical evidence, calculates metrics and builds the report and forecast candidates.
5. Quality checks produce a draft and a readable list of missing evidence.
6. Admin reviews and publishes the complete report.
7. The asset becomes eligible for configured daily updates.

The initial runner can operate on the administrator's machine with its own environment and credentials. Document the exact research, resume and publish commands during implementation. Browser-based admin initiation can be connected to a hosted runner later if desired.

### Vercel incremental updates

The current Vercel build sets a 60-second maximum duration. This is a per-invocation runtime setting, including scheduled requests. Measure the normal incremental workload rather than assuming every update will exceed it.

Use a conservative wall-clock budget, initially 40 seconds per invocation, leaving time for saving progress and responding. Provider timeouts and model output limits must fit within the remaining budget.

Each authenticated update invocation claims due work for enabled published assets, resumes its saved checkpoint, fetches a bounded amount of new data and persists completed steps. It returns completed, pending and failed counts. A batch that cannot finish leaves resumable work.

Keep the work ID and data cutoff fixed across resumed invocations. Check the remaining execution budget before each provider or model call. Set that call's timeout below the remaining budget after reserving time for checkpointing and responding.

Model training, historical backfills and walk-forward backtests run in the admin environment. The daily Vercel path loads a versioned, validated model artifact from trusted storage and performs bounded inference. Store its checksum, feature schema, dependency compatibility and evaluation metadata. A change that requires retraining creates an admin task and keeps the last valid model available with its status.

Use the repository's existing authenticated GitHub Actions-to-Vercel pattern as the default scheduler driver. The driver calls a dedicated analysis-update endpoint repeatedly while due batches remain, with bounded retries and an overall deadline. Research and calculations for these incremental steps execute on Vercel. The driver must inspect the application result as well as the HTTP status.

Choose the daily schedule from provider freshness and exchange calendars. Equity and MCX sessions have different closing times. Store a separate data cutoff per asset and support delayed runs after holidays or outages. Research freshness must be independent of browser visits.

If the deployment's Vercel scheduler supports the required repeated invocations, it can drive the same bounded endpoint. Verify the actual plan and scheduling capabilities during release.

Refresh prices and relevant technical inputs as available. Refresh financial calculations when new statements or corrections arrive. Reassess relevant news and macro changes. Record No material change when the evidence supports the existing outlook.

### Retry and concurrency rules

- Unique work key based on asset, update kind, cutoff and configuration version.
- Atomic job claiming with a lease and expiry.
- Bounded retries, provider backoff and explicit terminal error states.
- Checkpoints after completed acquisition and calculation steps.
- Idempotent storage of evidence, report versions and publication pointers.
- One asset's failure allows other due assets to progress.
- Admin retry resumes the saved run or creates an explicitly linked replacement.

The Vercel configuration currently excludes \`stock_analysis/**\`, and \`.vercelignore\` also excludes \`stock_analysis/\`. The root \`requirements.txt\` currently delegates to portal requirements. Update both deployment inclusion mechanisms and the production requirements chain together so the bounded-update requirements are installed. Package the precise incremental-update modules and their dependencies when implementing this path. Verify import startup, build size and execution time. Keep research-only packages in the admin environment.

## 11. LangGraph workflow

Use explicit stages with structured outputs.

Asset resolution → input coverage check → evidence acquisition → normalization and deduplication → deterministic calculations → fundamental or commodity assessment → technical assessment → news assessment → forecast calculation → evidence-backed synthesis → validation → draft or publication.

An initial run collects historical context. An incremental run compares stored evidence and reruns affected stages. Every stage records its input cutoff and output references.

Publishable output checks include correct asset identity, consistent units, valid reporting periods, traceable claims, supported metric definitions, forecast metadata and the expected privacy scope.

Langfuse traces should record run ID, asset ID, stage, model/prompt version, duration, tokens, cost, retries and validation outcomes. Use allowlisted research metadata. Redact credentials and keep client account details out of traces. A tracing outage should record a recoverable observability failure without corrupting publication state.

## 12. Forecast methodology and evaluation

Implement separate models or explicit model configurations for the five horizons. Define one week as five applicable trading sessions and the other horizons as calendar offsets resolved by the relevant exchange calendar. Store the resulting target date permanently.

Start with transparent historical-return baselines. Compare candidate models with those baselines using expanding or rolling historical evaluation. Inputs must have been available by the original prediction time.

Technical features may include returns, trend, volatility and volume. Equity features can add point-in-time financial and sector data. Gold features can add rates, currency and relevant demand data. News features require explicit extraction rules, publication timestamps and evaluation.

Select a maintainable baseline first, then evaluate a modest model such as horizon-specific quantile regression. Record the model and training data rather than treating a language-model narrative as the source of numeric targets.

Evaluate price/return error, directional accuracy and range coverage by asset class and horizon. Record sample counts and data limitations. Decide publication eligibility through versioned criteria, including minimum usable history and validation results.

Where evidence supports only a scenario analysis, label it accordingly. Expose missing history and unvalidated model states. Short listings can still receive descriptive research and lessons.

Preserve original forecasts and every revision. Compare outcomes using the same currency, corporate-action basis and MCX reference-series definition. Record adjustments and rollovers so evaluation can be reproduced.

## 13. API and user flows

Names below are proposed endpoints and can follow the project's naming conventions.

| Action | Access and behavior |
| --- | --- |
| Read analysis library/detail | Authenticated client or admin, published data for clients |
| Read chart/history/glossary | Authenticated client or admin, explicit asset and report version |
| Submit research request | Client, CSRF protected, own request record, zero provider calls |
| Read own requests | Client, session-derived identity |
| Review request/enable asset | Admin only, recorded decision |
| Read draft/publish/retry | Admin only, explicit report or run ID |
| Save term/answer question | Signed-in account, isolated learning progress |
| Run daily batch | Scheduler credential or authorized admin invocation, bounded incremental processing |

Use server-side permission enforcement for direct API access. Apply sensible request deduplication and resource limits. Render external text safely and use private caching policies for private responses.

Use request states requested, under_review, approved, declined and fulfilled. Research runs have their own queued, running, waiting_for_retry, draft_ready, failed and complete states. Approving a request permits an admin to initiate research. The request status becomes fulfilled when the corresponding report is published.

Clients can see publication time and freshness. Admins can see internal run progress, provider failures and review controls. Each operation should have loading, empty, successful and failed states.

## 14. Implementation phases and acceptance

| Phase | Scope and deliverables | Acceptance evidence |
| --- | --- | --- |
| 1. Baseline and contracts | Read module instructions, record current state, define asset/series/report/forecast contracts and labeled pilot fixtures | Existing portal tests pass, three instrument identities are explicit, client requests are separate from runs |
| 2. Private page and learning | Thin routes, both navigation entries, responsive top layout, request queue, glossary dialogs, calculations and vocabulary | Clients read published fixtures, request submission makes zero provider calls, role and account isolation pass |
| 3. Forecast chart | Observed/scenario series, horizons, timestamps, units and accessible values | Chart/table parity, all five horizons, MCX unit labels, empty states and mobile interaction verified |
| 4. Website themes | Current light theme plus dark palette, preference controls, token audit and chart recoloring | Representative admin/client/login/upload/payment views checked in both themes, preference survives navigation and reload |
| 5. Data and calculations | Provider adapters, coverage records, financial calculations, technicals, MCX contracts and series | Verified pilot coverage, formula tests, corporate-action tests, source timestamps, contract expiry and rollover checks |
| 6. Admin initial research | Admin runner, durable LangGraph, Langfuse, draft review and atomic publication | Initial research can resume after interruption, only admin approval creates a run, published data is complete |
| 7. Forecast evaluation | Baselines, horizon models, point-in-time evaluation and immutable revisions | Reproducible model results, documented limitations, preserved target dates and outcome tracking |
| 8. Vercel daily updates | Bounded update endpoint, deployment packaging, scheduler driver and retry states | Measured execution budget, automatic updates with no browser visit, duplicate and partial-run tests |
| 9. Release verification | Build checks, migrations, environment setup, end-to-end tests and operator instructions | Feature works through normal portal entry points, private data stays private, independent portal behavior passes regression checks |

Implement phases in order, carrying on through independent work when a provider credential is unavailable. Mark fixture data clearly and record exactly which live checks remain blocked. Complete mock behavior does not establish production data readiness.

### Required verification

- Run \`.venv/bin/python -m unittest discover -s portal/tests\`.
- Add focused analysis tests for calculations, units, provider failures, duplicate jobs, checkpoints, permissions and forecasts.
- Test unauthorized direct URLs and APIs, client attempts to start research and cross-account learning/request access.
- Verify admin research approval, publication and client request status transitions.
- Test chart values against the underlying forecast response.
- Test missing earnings, negative earnings, missing price history, revised statements and stock splits.
- Test MCX expiry, roll dates, missing next contracts and delayed quotes.
- Test interruption before publication and retry after a completed publication.
- Inspect desktop and mobile layouts in both themes, including keyboard use, Escape and focus restoration.
- Confirm light appearance against the existing site and verify the new dark palette across existing screens.
- Verify that login, ledger, payments, uploads, alerts and market ticker behavior still work.
- Test the Vercel artifact's included modules, authenticated daily endpoint and budget checkpoints.

## 15. Costs and external dependencies

Initial research cost depends on the number of assets, historical coverage, retrieved documents and model calls. Recurring cost depends on tracked assets, update frequency, changed evidence, token use and provider subscriptions.

Track cost per initial run, incremental run and asset-month. Cache stable definitions and unchanged evidence. Set per-run limits for documents, tokens, runtime and retries.

Deployment inputs still needed include an eligible Indian equity/fundamentals feed, MCX feed, news provider, language-model credentials, Langfuse configuration and the scheduler credential. Choose providers against coverage and budget before committing to subscriptions.

Use the current secret-management conventions and document names and setup steps in example configuration. Actual credentials stay in the configured runtime.

## 16. Context-efficient implementation handoff

Begin with this plan and the relevant module's AGENTS.md. For analysis-only phases, inspect the scoped Graphify graph and open only the relevant analysis files. For route/theme integration, inspect the named portal entry points and their direct dependencies.

After each phase, maintain a short implementation-status note with completed work, changed files, checks, unresolved decisions and the next phase. Keep the note concise enough for a fresh implementing model to resume.

Update \`REPO_STRUCTURE.txt\` when files are introduced. Run \`graphify update stock_analysis\` after analysis-only code changes. Run \`graphify update .\` after portal or cross-module code changes. Query scoped results before reading broad reports.

Treat the current working tree as user work. Inspect existing changes before editing and keep commits or deployment actions within the user's authorization.

At planning time, the repository's post-commit hook synchronizes and pushes main and master. Inspect the configured hook before committing because that action may also publish to the deployment branches.

## 17. Copy-and-paste implementation prompt

You are implementing the private market-analysis and learning feature in /Users/bucc/Downloads/Commission.

Read stock_analysis/IMPLEMENTATION_PLAN.md and AGENTS.md first, then the relevant module's AGENTS.md. Treat the plan as the agreed specification. Inspect current repository state before editing. Use scoped Graphify queries and the phase-specific file map to minimize unrelated reading.

Implement the plan in phases 1 through 9. Make actual, working changes and verify each phase before continuing. Keep a concise implementation-status note so another model can resume. Continue authorized independent work when a missing credential blocks only a live integration.

The central requirements are a private Analysis page for admins and existing clients, five forecast horizons with a chart, MCX GOLD in rupees per 10 grams with explicit contract/reference metadata, BLS Polymers and Technocraft Ventures examples, accessible market-term explanations, interactive calculations, daily lessons and per-account vocabulary.

Clients can read published research and request an asset from the admin. A client request creates only a request record. Only the admin can approve and initiate initial research, review drafts and publish. Initial research runs in the admin-controlled environment. Daily incremental updates run on Vercel in bounded, resumable steps and operate independently of browser visits.

Use the existing light-theme design. Add the specified dark palette across the whole website, including existing pages and charts. Add Light/Dark/System preference with persistence and correct first-paint behavior.

Keep research logic, providers, calculations, prompts, LangGraph, Langfuse and forecasts within stock_analysis/. Keep routes, authentication, templates, navigation and appearance within portal/. Use the documented shared-persistence boundary and small adapters. Reuse the existing chart library's installed API.

Compute financial metrics and forecasts reproducibly. Link claims to evidence, preserve forecast issue and target dates, retain revisions and expose missing or unvalidated data. Use clearly labeled fixtures while live credentials are unavailable. Never present invented news or placeholder prices as current data.

Follow the plan's permissions, retry, publication, model-evaluation and test requirements. Verify the existing portal suite, new analysis behavior, desktop/mobile layouts in both themes, chart/number agreement, MCX units and expiry handling, and client isolation.

Before claiming completion, verify every phase's acceptance criteria. Report implemented features, test evidence, remaining external dependencies and the precise deployment status. Update the repository structure and the appropriate Graphify graph. Ask for clarification only when a genuine unresolved decision blocks dependent work.
