# Phase 03 · Renderer parity for v2 stories

## Goal

An imported v2 story renders the same components as the curated stories: flow, sales bars, margin and profit, cash versus profit, valuation table, shareholding, business versus price, candles with RSI, timeline with chart markers, both-sides verdict, takeaways with a lesson card, and outlook bands with a leaning. Each component renders only when its data exists. Blocks used by a component are removed from "Evidence and details". The admin preview shows the real page plus a list of rendering checks. Gold-specific wording becomes data-driven, and the curated Gold page renders exactly as today.

## Files

- `portal/backend/story_view_model.py`: the adapter (most of the work)
- `portal/templates/analysis/story.html`: generalised wording and the new conditions listed below
- `portal/backend/research_stories.py`: move Gold's lot and proxy wording into data
- `portal/backend/analysis_routes.py`: v2 preview renders `analysis/story.html`
- `portal/templates/analysis/import.html`: handle the "Back to editing" round trip
- `portal/static/analysis-story.css`: `.story-preview-banner`, `.story-diagnostics`, `.story-driver-reading`, `.story-component-refs`
- `portal/tests/test_story_parity.py`: part 2

## Chapter to component map

```python
CHAPTER_KINDS = {
    "equity": {"business": "flow", "growth": "sales_bars", "profit": "profit_margin", "cash": "cash_vs_profit",
               "valuation": "valuation_lesson", "shareholding": "shareholding", "divergence": "growth_vs_price",
               "chart": "technical", "news": "timeline", "verdict": "verdict", "takeaways": "takeaways",
               "outlook": "outlook"},
    "commodity": {"business": "flow", "demand": "demand_bars", "drivers": "drivers", "contract": "lot_lesson",
                  "chart": "technical", "news": "timeline", "verdict": "verdict", "takeaways": "takeaways",
                  "outlook": "outlook"},
}
DEFAULT_SCENARIO_NAMES = {"bull": "Upside case", "base": "Base case", "bear": "Downside case"}
```

| kind | Set only when | Data the template reads (provided by the VM) | Consumed block |
| --- | --- | --- | --- |
| `flow` | The chapter has a `flow` block | `ch.flow = [(label, text), …]` | first `flow` |
| `sales_bars`, `profit_margin`, `cash_vs_profit` | `fundamentals` is not None (≥3 complete annual rows) | `fundamentals`; `story.fundamentals = {"basis": annuals.basis, "source": "S1, S4"}` | none |
| `valuation_lesson` | `peer_valuation` is not None | `peer_valuation` | none |
| `shareholding` | `shareholding` has ≥2 usable quarters | `shareholding` | none |
| `growth_vs_price` | `divergence` has ≥1 row with `status == "ok"` | `divergence` | none |
| `technical` | `market.source_kind == "feed"` and ≥2 sessions | `market` (feed snapshot) | none |
| `timeline` | The chapter has a `timeline` block | `story.events` | first `timeline` |
| `verdict` | The verdict chapter has a `verdict` block | `story.optimism`, `story.caution`, `story.scenarios`, `story.watch` | first `verdict` |
| `takeaways` | The chapter has a `bullets` block | `story.takeaways` (≤5 items), `story.lesson_term` | first `bullets` |
| `demand_bars` | `datasets.balances` yields a chartable group (see below) | `story.demand = {title, unit, rows, source, caption}` | none |
| `drivers` | The chapter has a `drivers` block | `ch.drivers = [(driver, mechanism, effect)]`, `ch.driver_readings = [reading]` | first `drivers` |
| `lot_lesson` | `datasets.contract_spec` exists | `story.lot` (see below) | none |
| `outlook` | always | `outlook`, `story.scenarios`, `story.watch` | none |

When a block is consumed, set `ch["component_refs"] = blk.get("refs") or ch["refs"]` so the component can show its sources. When a wanted kind cannot be set, leave `kind = None`. The chapter then shows its answer and evidence, which is today's behaviour, and the reason is added to the diagnostics.

## Adapter outline (`story_view_model.py`)

Always work on copies. Never mutate the stored payload or the cached `imp_story` dict.

```python
def _take_first_block(ch: dict, block_type: str) -> dict | None:
    for i, blk in enumerate(ch["blocks"]):
        if blk.get("type") == block_type:
            return ch["blocks"].pop(i)
    return None


def _complete_annual_rows(annuals) -> tuple[list[dict], list[str]]:
    keys = ("sales", "operating_profit", "net_profit", "operating_cash_flow")
    rows, dropped = [], []
    for r in sorted((annuals or {}).get("rows") or [], key=lambda r: r["year"]):
        (rows if all(isinstance(r.get(k), (int, float)) for k in keys) else dropped).append(r)
    return rows, [r["year"] for r in dropped]
```

- `_safe_fundamentals`: use `_complete_annual_rows`. Require at least 3 rows, otherwise return None. Return a diagnostic such as "growth/profit/cash: FY2023 omitted (incomplete); 4 complete years charted". If fewer than 3 years are complete, say so and name which charts are hidden.
- **`_safe_divergence` bug fix.** Map to `sales_growth_pct` and `profit_growth_pct`, the names `build_fundamental_price_divergence` reads, instead of `*_change_pct`.
- `_safe_shareholding`: turn `quarter_end` `2026-09-30` into the label `Sep 2026` (curated style). Keep only rows where `promoter_pct` and `retail_pct` are numbers, because the chart plots those two. If fewer than 2 rows remain, return None.
- `_events_from_timeline(blk)` → a list of `{"date", "when", "title", "text", "label", "affects", "refs"}`. Use `label = ev.get("label") or _short_label(ev["title"])`, where `_short_label` keeps whole words up to 12 characters. Hero chart markers display `ev.label`, so no marker may be left without text. Sort the list so dated events come first in date order, followed by undated ones in their original order.
- `_verdict_context(blk)`: copy optimism, caution and watch. For each scenario, `name = sc.get("name") or DEFAULT_SCENARIO_NAMES[sc["case"]]`. Keep the document's scenario order.
- `_lesson_term(ch, terms)`: the first ID in `ch["terms"]` that exists in the glossary. Pass the known IDs in from the caller; the routes already build `terms`.
- `_demand_from_balances(balances)`:

  ```python
  # Group rows by (period, group, unit), keeping their order. Take the first group with 3-6 rows where every
  # value is a number >= 0. If all rows share one geography, add it to the title; otherwise add it to each label.
  return {"title": f"{group[:1].upper() + group[1:]}, {period}", "unit": unit,
          "rows": [[label, value], ...], "source": ", ".join(balances["refs"]), "caption": balances["basis"]}
  ```

  If no group qualifies, the diagnostic reads: "demand: the first 3–6 balances rows must share period, group and unit with non-negative values."
- `_lot_from_spec(spec)`:

  ```python
  ratio = spec["lot_quantity"] / spec["quote_quantity"]
  quote_label = f"per {_num(spec['quote_quantity'])} {spec['physical_unit']}"     # "per 1 kg", "per 10 g"
  return {"quote_quantity": spec["quote_quantity"], "lot_quantity": spec["lot_quantity"],
          "physical_unit": spec["physical_unit"], "currency": spec["currency"], "ratio": ratio,
          "quote_label": quote_label, "move_label": f"Price move {quote_label}",
          "formula": f"Change in contract value = move {quote_label} × {_num(ratio)} × lots",
          "move_max": 5000}
  ```

  `_num` prints integers without `.0`. Do not derive the slider range from an ETF or proxy price, because a proxy must never value a futures lot.

`build_imported_story_view_model(imp_story, asset_id, *, feed_snapshot=None, market_config=None, known_terms=None, todays_news=None)`:

1. Deep-copy the chapters: `ch = {**ch, "blocks": [dict(b) for b in ch.get("blocks", [])]}`.
2. Compute the datasets: fundamentals, peers, shareholding, divergence, market (phase 02), demand and lot.
3. For each chapter, look up the wanted kind and apply the rules above, collecting `story` extras and `diagnostics`.
4. Diagnostics are `{"level": "warn" | "info", "chapter": id, "message": str}`. Cover at least these cases:
   - no price feed: "Add tracking.price_feed (for example SILVERBEES.NS as a labelled proxy) to show the daily chart, RSI and outlook."
   - feed configured but unavailable during preview
   - fewer than 60 sessions
   - incomplete annual years
   - unknown glossary IDs (ignored)
   - scenarios without names (defaults used)
   - events without exact dates (no chart markers)
   - `datasets.market` ignored because a daily feed exists
   - balances not chartable
   - missing `flow`, `drivers`, `timeline`, `verdict` or `bullets` blocks
5. Keep every existing return key. `story["contract_spec"]` stays because the existing test reads `story.contract_spec.lot_quantity`. Add `"diagnostics"`.
6. Fill `research_ctx` for imported stories:
   - `why=None` and `watch=None`.
   - `reviewed = research_date`.
   - Prefix each source label with its ID: `S3 · Title (Publisher) · 2026-12-08`.
   - `method_note`: "Research as of {date}. Figures come from the cited sources; check company or exchange filings before relying on them. {Price charts use {label} end-of-day data from Yahoo Finance{, a proxy for this asset}. | No daily price feed is configured.} Outlook ranges are illustrations of recent volatility, not forecasts."
7. Story context extras:
   - `story["scenarios_heading"] = "Three ways the story could unfold"`, because the horizon is not always one year.
   - When the feed is a proxy and `market_config` is present, add `story["market"]["proxy_outlook_note"] = f"These are {label} prices in {unit}, a stand-in for {name}. They are not futures prices or targets and cannot be applied to a futures lot."`.
8. When both a feed and `datasets.market` exist, add a supplemental evidence table to the chart chapter. Caption it "Observations cited in the research". Columns are Date, Close and Unit, with at most 30 rows taken from the report points. This keeps the research data visible without plotting it.

## Template changes (`story.html`)

Every change must keep the curated pages byte-for-byte identical in visible text, apart from the data-attributes added in item 4.

1. **Flow**: `{% if research.why %}<p class="story-text">{{ research.why }}</p>{% endif %}`.
2. **Sales, margin and cash** need no change. Guard the notes: `{% if fundamentals.notes|length > 0 %}`, and likewise for `> 1` and `> 2`.
3. **Demand**: the aria-label unit becomes `{{ story.demand.unit or 'tonnes' }}`, and the caption becomes `{{ story.demand.caption or 'Quarterly demand estimates, not a price forecast.' }} Source [{{ story.demand.source }}].`
4. **Lot lesson**: use `{% elif ch.kind == 'lot_lesson' and story.lot %}`. Add `data-lot-quantity`, `data-quote-quantity`, `data-currency` and `data-quote-unit="{{ story.lot.quote_label }}"` to `.story-lot`, which `analysis-story.js` already reads. Print `story.lot.formula` and `story.lot.move_label`, and set the slider `max="{{ story.lot.move_max }}"`. In `research_stories.py`, add to the Gold story: `"lot": {"quote_quantity": 10, "lot_quantity": 1000, "physical_unit": "g", "currency": "INR", "ratio": 100, "quote_label": "per 10 g", "move_label": "Price move per 10 g", "formula": "Change in contract value = move per 10 g × 100 × lots", "move_max": 2000}`.
5. **Drivers**: after the mechanism, add `{% if ch.driver_readings %}<p class="story-driver-reading">Now: {{ ch.driver_readings[loop.index0] }}</p>{% endif %}`.
6. **Valuation**: on the subject row, show `company.sales_growth_pct` and `op_margin_pct` when present, otherwise `—`. Print ` ({{ symbol }})` only when the symbol is truthy, for both the company and its peers.
7. **Shareholding**: print `—` for a `None` FII, DII or retail value instead of `None%`.
8. **Business vs price**: when `asset.is_imported`, drop the "Delta (Sales+Profit − Price)" and "Reading" columns and add a "Compared" column showing `financial_from–financial_to · price_from–price_to`. Replace `divergence.note` with "Each figure is a cumulative change between the stated endpoints. Business growth and share-price moves can diverge for long periods." This follows prompt 08, which drops the combined formula. Curated stories keep their current columns.
9. **Verdict**: use `{{ story.scenarios_heading or 'Three ways the next year could unfold' }}`. For "What would change the view", render a `<ul>` of `story.watch` when present, otherwise the `research.watch` paragraph.
10. **Outlook proxy caveat**: `<strong>{{ story.market.proxy_outlook_title or 'Proxy prices only.' }}</strong> {{ story.market.proxy_outlook_note }}`. In `research_stories.py`, give Gold's `market` a `"proxy_outlook_title": "Gold proxy only."` and `"proxy_outlook_note": "These are GOLDBEES ETF prices per unit, not MCX GOLD prices per 10 g or futures targets. They cannot be applied to an MCX lot."` so its output is unchanged. Wrap `market.retrieved_at|ist('full')` in `{% if market.retrieved_at %}` in both places.
11. **Chart chapter without a feed**: add `{% elif ch.id == 'chart' and asset.is_imported %}<p class="story-empty">A daily price chart appears once this story has a price feed.</p>` before the `ch.body_html` branch.
12. **Component sources**: after each component, add `{% if ch.component_refs and asset.is_imported %}<p class="story-source story-component-refs">Sources: {{ ch.component_refs|join(', ') }}</p>{% endif %}`.
13. **Evidence**: inside the block loop, add `{% if block.refs %}<p class="story-source">Sources: {{ block.refs|join(', ') }}</p>{% endif %}`.
14. **Sources section**: `{{ research.method_note }}` when present, otherwise the current curated paragraph.
15. **Diagnostics panel** (admin only), above the first chapter: `{% if is_admin and diagnostics %}<details class="story-more story-diagnostics"><summary>Rendering checks · {{ diagnostics|length }}</summary><ul>{% for d in diagnostics %}<li class="is-{{ d.level }}"><strong>{{ d.chapter }}</strong> · {{ d.message }}</li>{% endfor %}</ul></details>{% endif %}`. Pass `diagnostics=vm["diagnostics"]` from `analysis_detail` and from the preview.
16. **Hero**: once `story.events` exists, the "Dots mark the developments…" caption works without changes.

Bump `analysis-story.css` from `v=5` to `v=6` in `story.html`, `index.html` and `import.html`.

## Preview shows the real page

For v2 only, in both `import_stock_analysis` and `edit_imported_story`: when `action == "preview"` and `parsed["format"] == "v2"`, render `analysis/story.html` with the VM. Use the same arguments as `analysis_detail`, plus:

```python
preview_form = {"action_url": request.path, "stock_name": stock_name, "raw_text": raw_markdown,
                "expected_updated_at": expected_updated_at}
```

At the top of `story.html`, when `preview_form` is set, show a sticky `.story-preview-banner` with the text "Preview: {{ asset.name }} · not published". It contains one form with `{{ csrf() }}`, hidden `stock_name`, a hidden `<textarea name="raw_markdown" hidden>` holding the raw JSON, hidden `expected_updated_at` when set, and two submit buttons: `name="action" value="publish"` and `name="action" value="edit"`. Handle `action == "edit"` in both routes by re-rendering `import.html` with the posted values and no preview. Hide the admin edit, delete and refresh controls while previewing. v1 Markdown preview stays on `import.html` unchanged; `test_story_import.py` expects "Preview: Acme Polymers Limited".

## Tests (`portal/tests/test_story_parity.py`, part 2)

Fixtures: a complete equity v2.1 based on `_make_equity_v2()`, extended to 5 complete annual rows, 3 peers, 4 ownership quarters, a `business_vs_price` row with all values, flow, timeline (with labels), verdict (named scenarios), bullets and `terms=["operating_margin"]`. Also use Silver v2.1 from phase 01, extended with a `contract_spec` of 1 kg quote and 30 kg lot. The base fixture already has `lot_quantity` 30; keep its quote quantity. Add a balances group of 4 rows with the same period, group and unit, flow, drivers, timeline, verdict and bullets. Patch the feed with `synthetic_candles(80)`.

| Test | Assert in the HTML |
| --- | --- |
| Equity parity | `class="story-flow"`, `data-chart="sales"`, `data-chart="margin"`, `data-chart="cash"`, `story-compare-table`, `data-chart="shareholding"`, `data-chart="divergence"`, `id="story-tech-chart"`, `id="story-rsi-chart"`, `class="story-timeline"`, `class="story-sides"`, `class="story-takeaways"`, `story-lesson-card`, `id="story-outlook-chart"`, `Current leaning`. "Delta (Sales+Profit" is absent. |
| Commodity parity | `story-flow`, `data-chart="demand"`, `story-drivers`, `story-driver-reading`, `story-lot` with `data-lot-quantity="30"`, `per 1 kg`, `story-tech-chart`, `story-timeline`, `story-sides`, `story-outlook-chart`, `NSE: SILVERBEES (proxy)`. `Gold proxy only` and `tonnes` are absent. |
| No duplication | A flow step text appears exactly once. The verdict optimism text is not inside `story-chapter-evidence`. |
| Old v2 story without tracking | Store the commodity fixture's payload as it was normalised before v2.1, with no `tracking` key. Equities would derive a feed from their listing. The page renders flow, timeline, verdict and takeaways. The chart chapter shows the empty-state text. The admin sees "Rendering checks". A client does not, and gets 200. |
| One null annual row | Charts still render from the remaining ≥3 years, and the diagnostics name the dropped FY |
| Divergence keys | The VM's divergence rows have `status == "ok"` with sales, profit and price values |
| Curated unchanged | The Gold page still contains `Change in contract value = move per 10 g × 100 × lots` and `Gold proxy only.`. BLS still contains its `research.why` text. The existing `test_research_stories.py` passes. |
| Preview | A v2 POST with `action=preview` returns 200 with `Preview: TEST SILVER FUTURES`, `story-flow` and a hidden `raw_markdown`. POSTing those hidden fields with `action=publish` saves the story. `action=edit` returns the form with the JSON filled in. |
| Report vs feed | With a feed, the hero `story-data` JSON contains the feed's closes and none of the report's closes, and the chart evidence has the "Observations cited in the research" table |
| Escaping | A `<script>` inside a flow step or event title is escaped. Jinja autoescape stays on, and `|safe` is never added to v2 text. |

## Visual check (required)

Serve the app locally with disposable state, for example by copying `commission.db` or using a temporary `COMMISSION_DB`. Import both fixtures with live feeds (`BLSPOLY.NS` gives 24 sessions as a short-history case; `SILVERBEES.NS` gives a full year). Compare each with BLS Polymers and MCX Gold at widths 390 and 1280, in light and dark themes. Use Playwright if it is available locally (`python -m playwright` or `npx playwright` through Artifactory). Otherwise use a manual browser checklist with screenshots. Check that the SVG and canvas elements exist and that the series dates and values match the snapshot. HTTP status alone does not prove that a chart renders.

## Acceptance

- All portal tests pass. The new parity tests pass.
- The published Silver story upgrades automatically: flow, demand, drivers, lot, timeline, verdict and takeaways render once their data exist. After `tracking` is added through **Edit story**, it also gets the SILVERBEES proxy chart, RSI, the outlook leaning and the proxy caveat.
- Run `graphify update .`.
