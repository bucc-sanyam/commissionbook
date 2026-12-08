# Alder & Vane

A personal bookkeeping app for tracking the stock trades of people you advise, and the commission you earn from each of them.

The website lives in `portal/`. The separate `stock_analysis/` package is reserved for the planned LangGraph and Langfuse work. See [REPO_STRUCTURE.txt](REPO_STRUCTURE.txt) for the full layout.

## Run
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python app.py          # http://localhost:5050
```
The first time you open the app it asks you to set an admin password. Data is stored in `commission.db` (SQLite), and uploaded screenshots are kept in `uploads/`.

## Features
- **Trades**: username, stock, quantity, buy and sell price, buy and sell date, and commission (calculated automatically or entered by hand). Trades with no sell price are open positions, and you can close them later with one click.
- **Commission rules** for each user, with a global default: *% of profit* (nothing is charged on losing trades), *% of turnover*, or *flat per trade*.
- **Dashboard**: commission earned, received, and outstanding; each client's realised P&L and win rate; monthly chart; commission by user; top stocks. All of it can be filtered by date.
- **Users**: a page per user with a statement, payment history, a merge option for duplicate names, and a delete option.
- **Payments**: record the commission you receive (UPI, bank transfer, or cash) and see what is still outstanding.
- **Excel**: export the filtered trades together with Summary and Payments sheets, and import trades from `.xlsx` (a template is included).
- **Trade submissions.** Guests use the private link from Settings and review their screenshot rows. An administrator checks the submission and selects its destination in Submissions. Signed-in clients use `/upload` to post directly to their own ledger. Settings supports an additional upload code.

## How screenshot reading works (no AI API calls)
1. OCR runs in the browser using the bundled Tesseract.js 7 engine and English model. The review form supports extracted text, pasted text and manual entry.
2. `portal/trade_parser.py` pulls BUY/SELL orders out of the text using rules built for:
   - Groww order details and order lists (`Buy · 5 shares`, `Qty 10`, `Avg. price ₹…`, `12 Sep 2024`)
   - Zerodha Kite orders (`BUY 10/10 COMPLETE`, `Avg. 1,500.00`; LTP values are ignored) and Console tradebook tables
   - P&L views (`Buy avg` / `Sell avg`), plus generic layouts
3. Buys and sells of the same stock are matched first-in, first-out into trades. The user checks and corrects the rows before saving.

Test the parser directly: `echo "…ocr text…" | .venv/bin/python -m portal.trade_parser`


## Production upgrade

Apply the pending SQL files from `portal/supabase/migrations/` in numerical order before releasing the matching application code. Run `.venv/bin/python -m flask --app app check-cloud` with the deployment configuration to verify the ledger permissions and evidence bucket.

The access migration expires earlier sessions and shared upload links and disables the old shared client password. Copy a fresh link from Settings and set an individual password for affected clients. Configure a fresh VAPID key pair for Web Push and set the same independent `CRON_SECRET` in Vercel and GitHub. Clients can enable notifications again from their portals.

Guest trades appear in Submissions for review. A client reporting a payment creates a pending report in Payments. Confirm it there after verifying receipt. To run the local regression suite, use `.venv/bin/python -m unittest discover -s portal/tests`.
