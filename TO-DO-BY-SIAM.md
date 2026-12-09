# To do by Siam

- Before deploying the analysis feature, apply portal/supabase/migrations/017_analysis_market_snapshots.sql (and 016_analysis_portal_state.sql if it has not already been applied). Verify the existing CRON_SECRET matches in GitHub Actions and Vercel, then confirm the daily analysis-news.yml workflow reports market_refreshed for all three assets. Decide when to enable client access. No new provider key is required for GDELT.
- Confirm which MCX data terms cover automatic retrieval and client display. Request end-of-day GOLD contract data and historical coverage from MCX or an authorized vendor. Until then, download the official UDiFF CSV and inspect it with `python -m stock_analysis.cli mcx-bhavcopy FILE.csv`.
- Verify GDELT coverage for both equity names and MCX gold. For initial research, collect links with `python -m stock_analysis.cli news --asset-id eq_bls_polymers --days 30`. The other IDs are `eq_technocraft_ventures` and `cmd_mcx_gold`. Review company filings for missed announcements.
- Obtain suitable equity historical prices and fundamentals. Consider a second news source only if GDELT coverage is insufficient.
- Connect verified price history to durable research runs and publication. Replace fixture forecasts only after validation and backtesting. Public news links are evidence to review and do not modify forecasts.
- Verify a scheduled Vercel invocation and a database write in production before releasing the analysis feature to clients.
