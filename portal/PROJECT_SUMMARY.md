# Alder & Vane — Project Summary

> **Purpose of this file:** Single source of truth for new development sessions. Read this + `graphify-out/GRAPH_REPORT.md` first; do not scan the whole repo unless something here is insufficient or contradicted. Keep this file updated after every meaningful change.

---

## 1. Project Overview
**Alder & Vane** is an equity portfolio, trade ledger, and commission management platform built for traders and account managers. It handles multi-client trade tracking, profit-sharing commission calculations, client portfolios (cumulative holdings, average buy price, FIFO deductions), live market prices, screenshot trade parsing, and client portal access with Web Push alerts.

- **Admin Interface:** Record and close trades, manage clients, reconcile trade batches, configure custom fee structures, import screenshots/trade exports, and view candlestick charts.
- **Client Portal:** Clients can add holdings, record trades and adjust funds. The portal also shows their open positions, trade history, realised P&L, statement downloads, and commission owed/paid with tap-to-reveal privacy controls and push alerts.

---

## 2. Technology Stack
- **Backend Framework:** Python 3.10+ / Flask (`portal/backend/web.py`, `app.py`)
- **Database:**
  - Local/Dev: SQLite (`commission.db`) via `sqlite3`
  - Production: Supabase (PostgreSQL) via `psycopg` with one transaction connection per request
  - Unified Database Abstraction: `portal/backend/database.py` with automatic dialect translation (`?` vs `%s`, schemas, constraints)
- **Frontend / UI:**
  - Jinja2 server-rendered templates (`portal/templates/`)
  - Vanilla JavaScript (`portal/static/app.js`, `portal/static/dashboard.js`, `portal/static/upload.js`)
  - Charts: TradingView Lightweight Charts (`portal/static/lightweight-charts.js`)
  - CSS: Warm ivory and aubergine visual system with statement-style summaries and ruled ledgers (`portal/static/style.css`), airport departure-board (Solari flap) live number animations, and a token-bridged dark theme (`portal/static/theme-dark.css`) that preserves light-mode colors
- **Market Data & Prices:**
  - Real-time stock prices fetched from Yahoo Finance via the Yahoo chart HTTP endpoint (`portal/backend/prices.py`, `portal/update_prices.py`) with caching and NSE ticker normalization
- **Deployment:**
  - Serverless on Vercel (`api/index.py`, `vercel.json`)
  - Scheduled market data sync via GitHub Actions (`.github/workflows/market-hours-sync.yml`)

---

## 3. Directory Structure & Key Files

See [REPO_STRUCTURE.txt](../REPO_STRUCTURE.txt) for module boundaries, entry points, and the file inventory.

---

## 4. Financial & Business Logic

### Commission Rules
Supported commission models per client:
1. **Profit Share:** Percentage of positive realised profit on closed trades. Losses strictly carry 0 commission (client bears trading losses; losses are never subtracted from advisor commission).
2. **Turnover Fee:** Percentage of total turnover (Buy Value + Sell Value) applied only to profitable closed trades.
3. **Flat Fee:** Fixed monetary fee per closed profitable trade.
4. **Override:** Optional per-trade manual fee override that takes precedence over client defaults.
5. **Advisory Agreement Display Gating:** Advisory contract agreement tile is conditionally shown only to clients with commission set strictly below 35% (`eff_rate < 35%`).

### Trading Charges & Exit Price Breakup
Comprehensive transaction cost breakup for client demat sales:
- **Capital Gains Tax:** STCG (20% if held < 365 days) or LTCG (12.5% if held >= 365 days).
- **STT (Securities Transaction Tax):** 0.1% of delivery sell turnover.
- **Exchange Turnover Charges:** 0.00345% of turnover.
- **SEBI Charges:** 0.0001% of turnover (₹10 per crore).
- **DP Charges:** Demat transaction fee per scrip per day based on demat account holder gender:
  - Standard / Male primary holder: ₹15.34 (₹9.50 broker + ₹3.50 CDSL + 18% GST).
  - Female primary holder: ₹15.045 (₹9.50 broker + ₹3.25 CDSL + 18% GST, reflecting the CDSL female investor concession).
- **GST on Charges:** 18% applied to exchange transaction and SEBI fees.
- **Net Take-Home Calculation:** `Gross Profit - Capital Gains Tax - Total Broker Charges - Advisor Commission`.

### Stock Price Targets & Candlestick Charts
- **Admin Target Management:** Set multi-level price targets (T1, T2, etc.) for any tracked stock (`stock_price_targets` table). Targets feature inline `▲ +5` / `▼ -5` stepper updates (`/charts/targets/<id>/update`) and calculate projected profits across all clients holding that scrip.
- **Lightweight Candlestick Charts:** Both Admin and Client Portal use TradingView Lightweight Charts (`portal/static/lightweight-charts.js`) with backend candles (`/api/stocks/<stock>/candles` via Yahoo Finance) instead of restricted external iframes.
  - Interactive candlestick chart with volume histogram, live hover HUD (O, H, L, C, Vol).
  - Timeframe toggles (5D, 1M, 3M, 6M, 1Y).
  - Vertical price scale click-and-drag scaling, double-click reset, and `+` / `−` / `↺ Auto` toolbar controls.
  - Dashed green target price lines drawn dynamically on the chart.
- **Client Projected Profits Table:** Dedicated table in Client Portal calculating upside % from CMP, gain per share, total potential returns, and advisory notes for each target level.

### Portfolio & Holding Dynamics
- **FIFO Deductions:** When an open position is sold or partially closed, shares are deducted on a First-In-First-Out (FIFO) basis (`apply_sale_fifo`).
- **Cumulative Holdings:** Aggregated per client and ticker symbol, calculating average purchase price and unrealized P&L against live market prices.
- **Deduct from Funds (Available Cash):** Optional toggle on buy trades to subtract purchase cost directly from the client's available cash fund balance, preventing negative drift when unchecked.
- **Trade Reconciliation:** Bulk trade reconciliation module that detects duplicate entries and matches trade confirmations against open holdings before committing.
- **Client Portal App Shell:** Docked dark navigation sidebar on desktop with a full mobile drawer (`#portal-sidebar`) and tabbed interface (Overview, Current Holdings, Past Trades, Stock Charts, Advisory & Charges). Clean minimal breadcrumb topbar with privacy mode toggle.
- **Analysis workspace:** The research library links to responsive stories for BLS Polymers, Technocraft Ventures and MCX gold, with charts, beginner-friendly explanations, a vocabulary notebook and research requests. An admin-controlled client-access switch is off by default; when enabled, signed-in clients can read published stories and use their own vocabulary and requests, while admin controls and sample scenarios remain private. Market snapshots can be refreshed by the admin or the scheduled `analysis-news.yml` workflow; story page views make no provider calls. The gold chart is explicitly labelled as a GOLDBEES proxy, and short price histories are explained. The scenario chart shows illustrative end values rather than predicted daily paths. The shared light/dark theme carries through the analysis workspace, dashboard and candlestick charts; `theme-dark.css` layers dark tokens over the existing light theme without changing its colors.

---

## 5. Security & Authentication
- **Admin Authentication:** Password protected with secure session cookies and CSRF tokens.
- **Client Portal Authentication:** Distinct client login via phone/username and Werkzeug password hashes. Enforces 8+ character passwords, password change tracking and server-side session revocation. Shared-link submissions and reported payments enter administrator review before posting.
- **Web Push Notifications:** Implements RFC 8292 VAPID Web Push notifications with generic lock-screen previews for active subscribed clients.

---

## 6. Development & Deployment Guidelines
- **Local Development:**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  python3 app.py
  ```
- **Live Price Updates:**
  ```bash
  python3 -m portal.update_prices
  ```
- **Codebase Knowledge Graph:**
  ```bash
  graphify update .
  ```
- **Vercel Deployments:** Vercel builds production from `master`. The repository syncs `main` and `master`. The public origin is `https://alder-vane.vercel.app`. Existing client links on `aldervain.vercel.app`, `ordervain.vercel.app` and `commissionbook.vercel.app` are supported. Background threading is disabled on Vercel serverless to prevent invocation timeout issues.
# EPS lesson interaction

The admin sidebar menu text and icons match the Personal workspace title in
both themes (white), with muted neutral section labels. Light mode keeps dark
plum text on its pale active item; dark mode keeps white on its plum highlight.

Research stories now end with an "Our outlook" chapter after Takeaways. Bull,
base and bear ranges are visualised in a responsive SVG fan chart alongside
recent recorded closes, with a concise hypothetical-scenarios caption.
The illustrations use the last 20 daily log returns (minimum 10)
and a 21-session horizon with zero drift. Ranges use +/- one and two volatility
units in log-price space; story conditions are qualitative, not valuation inputs.
No probabilities or recommendations are assigned. Missing/flat/invalid price
history gets an explicit unavailable state; gold ranges remain GOLDBEES ETF
prices, never MCX contract targets. Refresh uses the existing stored snapshots.

Outlook methodology uses readable metric cards and three plain-language steps,
with formulas in a secondary disclosure. "Current leaning" highlights bull when
the close exceeds its 20-session average and RSI >=55, bear below the average
with RSI <=45, or base for mixed/neutral signals. Missing indicators produce no
highlight. This uncalibrated technical rule supplies reasons, never probability.

The valuation chapters retain their explanations and glossary links but no longer
include the price-dependent P/E slider box. The separate EPS vocabulary sliders remain.

The vocabulary dialog uses two keyboard- and touch-accessible sliders for EPS:
illustrative net profit (-100 to 100 crore) and weighted average shares
(10 lakh to 10 crore). It starts at Rs 10 EPS, updates immediately on-device,
and explains dilution and losses. Other lesson calculators retain numeric inputs.


## Recent Additions (Analysis & Importer)

- **Research chat** reads a single published story for an authorized, signed-in reader. The Flask adapter in `portal/backend/research_chat.py` assembles a typed evidence collection. `stock_analysis/chat/` supplies deterministic metrics and lets Gemini select cited excerpts for explanations. The model receives no portfolio data, raw imports or admin calls and the browser renders validated plain text. Set `RESEARCH_CHAT_ENABLED=1` for an admin pilot. With the pilot enabled, `RESEARCH_CHAT_READERS_ENABLED=1` grants chat to signed-in readers with story access. Keep `RESEARCH_CHAT_NEWS_ENABLED=0` until the news source and timing checks pass. The current chat excludes price-derived answers.
- **Research refresh** starts at `POST /analysis/api/refresh-run`. Its run ID connects the existing market and briefing endpoints. Manual candidates wait for approval as a group. Scheduled runs can publish eligible snapshots and validated briefings. `GET /analysis/api/refresh-health` returns missing, late and degraded slots to an admin session or scheduler bearer. An independent monitor can call this endpoint and alert on non-2xx responses.
- **Operations** apply Supabase migration `022_analysis_refresh_runs.sql` before deploying this code. SQLite creates the table at startup. Use `GEMINI_MODEL` to pin a supported model, with `gemini-3.5-flash-lite` as the local default. Add exchange holidays and special session dates to the variables in `.env.example`. Verify model and data provider behavior in staging using public samples and verify the migration against PostgreSQL. The optional Supabase Cron timing trial should use the health endpoint and a restricted credential in Vault. Keep one publishing scheduler. Observe five trading days of timing and source coverage before enabling reader news. For rollback, disable the chat flags and revert the application and workflow together. The additive table can stay in place and preserve audit data.
- `portal/backend/story_importer.py`: Deterministic Markdown-to-story parser for Stock & Commodity v1 and legacy reports, plus 5-horizon forecast scenario generation.
- `portal/supabase/migrations/018_imported_stock_stories.sql` & `019_imported_story_types.sql`: PostgreSQL tables/columns for imported stock and commodity research stories with RLS.
- `portal/templates/analysis/import.html`: Admin-only "Add analysis" form with Preview and Publish.
- `stock_analysis/LANGGRAPH_GUIDE.md`: Complete architecture and function-level guide to the `stock_analysis/` workflow, checkpoints, leases, and Vercel daily updates.
