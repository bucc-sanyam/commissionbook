# Phase 07 · QA and rollout

## Automated checks (each phase, then all together)

```sh
.venv/bin/python -m unittest discover -s portal/tests
.venv/bin/python -m unittest discover -s stock_analysis/tests -p "test_*.py"
grep -rn "flask\|from portal\|import portal" stock_analysis/news && echo "boundary violated" || echo "boundary ok"
grep -rn "GEMINI_API_KEY" portal/templates portal/static && echo "key leaked into front end" || echo "no key in front end"
graphify update .
graphify update stock_analysis
```

All network calls in tests are mocked. If a test hangs for about 2.5 s, it has probably reached Yahoo or a feed directly, so add the missing patch.

## Regression: curated stories must not change

For `eq_bls_polymers`, `eq_technocraft_ventures` and `cmd_mcx_gold`, save the page HTML before phase 03. Compare it with the HTML after phase 06, with snapshots patched to the same `synthetic_candles(80)`. Strip `csrf` tokens, nonces and asset version query strings before comparing. Only these differences are allowed:

- the `data-lot-*` attributes on Gold's `.story-lot`
- the "Today's news impact" panel, which appears only when a briefing exists
- the bumped stylesheet version

## Visual check

Run the app locally with disposable state (`COMMISSION_DB=/tmp/…`) at widths 390 and 1280, in light and dark themes. Use Playwright if it is installed, otherwise a manual browser check with screenshots.

| Page | Check |
| --- | --- |
| Library | Nifty 50 and Bank Nifty cards show the close, % change, close date and sparkline. The intraday line says "may be delayed" and appears only during market hours. The news card lists 3 linked headlines. The admin button shows progress text, and clients do not see it. |
| BLS Polymers (curated) | Identical to before, plus the news panel in "What happened" |
| Imported equity fixture | Every component in the phase 03 equity list renders. With a short history (24 sessions) there is a "Limited history" note and no crash. |
| Imported Silver (fixture plus tracking) | SILVERBEES proxy chart and RSI, proxy caveat, demand bars in the dataset unit, drivers with "Now: …" readings, a per-kg lot calculator (`₹100 per 1 kg × 30 × 1 lot = ₹3,000`), timeline markers with labels, named scenarios, a dated watch list, and an outlook leaning with reasons |
| Old v2 story without tracking | Readable chapters, a chart empty state, and admin-only "Rendering checks" |
| Admin preview (v2) | The real story page with a sticky "Preview: … · not published" banner. **Publish** and **Back to editing** both work. |
| Briefing page | Market summary, two index impacts, assets grouped by impact, disclaimer, and history. Admins also see source status. |

Confirm in the DOM, not only from HTTP status, that the charts are real SVG or canvas elements and that the `#story-data` JSON series dates and values match the stored snapshot.

## Rollout order (after a separate request to deploy)

1. **Deploy phases 01–03.** No configuration changes are needed. Existing published v2 stories immediately show the curated components their data supports.
2. **Upgrade Silver.** In the portal, open the Silver story, choose **Edit story**, add this root field to the JSON, click **Preview**, check the page, then **Publish**:

   ```json
   "tracking": {
     "price_feed": {
       "symbol": "SILVERBEES.NS",
       "label": "NSE: SILVERBEES (proxy)",
       "unit": "₹ / ETF unit",
       "is_proxy": true,
       "proxy_note": "Nippon India Silver ETF (SILVERBEES) stands in for the Indian silver price. Its units, costs and trading hours differ from MCX SILVER futures, which are quoted per kg."
     },
     "news_keywords": ["silver price", "MCX silver", "COMEX silver"]
   }
   ```

   Publishing saves the first SILVERBEES snapshot. For scenario names, timeline labels and named watch items, regenerate Silver with prompt 10, or add the `name`, `label` and `affects` fields by hand.
3. **Switch Gemini Chat to prompt 10** (`portal/plans/stock-story-import/10-gemini-research-system-prompt-v2.1.txt`) for every new or updated story.
4. **Deploy phase 04.** Run the "Daily analysis news" workflow manually, or POST `part=indices` with the cron bearer. Check that both cards have values.
5. **Configure the briefing:**
   1. Apply `portal/supabase/migrations/020_analysis_daily_briefings.sql` in Supabase. Use the SQL editor or the project's usual migration path.
   2. In Google AI Studio, create an API key for a dedicated project. Restrict it to the Generative Language API if the console allows. Add it to Vercel as `GEMINI_API_KEY` (Production, plus Preview only if previews should run briefings). Add the same key to the local `.env`. Never commit it. Rotate it if it ever appears in logs or chat.
   3. Optional: set `GEMINI_MODEL` and the other tuning variables.
6. **Deploy phases 05–06** together with the workflow changes. Run the "Daily analysis news" workflow manually with `slot=manual`. Check `/analysis`, a story's news panel and `/analysis/briefing`.
7. **Watch the first three scheduled runs** (pre-open, post-close, pre-open). On the briefing page, check `status`, `failed`, `remaining` and `sources_status`. If a publisher feed fails repeatedly from Vercel's `bom1` region, remove it from `FEEDS` rather than working around the block.

## Rollback

- **Briefing:** remove `GEMINI_API_KEY` from Vercel and redeploy. The endpoint returns 503 `gemini_not_configured`, the pages hide the panels and the library shows the placeholder. The workflow step fails visibly, so disable it or let it fail.
- **Index cards:** the cards fall back to "Awaiting update" when there is no snapshot. No other state depends on them.
- **Renderer:** revert `story_view_model.py` and `story.html`. Stored payloads are unchanged, because v2.1 only added optional fields and the renderer never writes.

## Documentation updates

- `REPO_STRUCTURE.txt`: mention `stock_analysis/news/` (news collection and the Gemini briefing engine) and the `portal/backend/daily_briefing.py` adapter.
- `portal/plans/stock-story-import/README.md`: prompt 10 is the current prompt after phase 01 ships. 11 is the local-model kickoff, and the v2.1 schema is the current reference.
- Leave the historical prompts (01–09) unchanged.

## Report back (for each phase)

- the files changed and why
- what was reproduced before the change
- the tests and commands actually run, with their results
- the visual checks done, with widths and themes
- anything deferred or blocked

Do not deploy or push without a separate request.
