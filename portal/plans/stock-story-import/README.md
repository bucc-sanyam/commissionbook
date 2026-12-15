# Research stories from Gemini

## Intended workflow

Research an Indian equity or commodity in Gemini Chat. Copy the complete v2 JSON into **Analysis → Add analysis**, or upload a UTF-8 JSON file. Use the same display name as `asset.name`. Preview the page and publish it for eligible clients. Update a report through **Edit story** to keep its URL. The portal owns typography, navigation, chart design and calculations. Gemini supplies sourced research, chapter content and observed data.

## Issues and decisions

| Issue | Approach |
| --- | --- |
| A pasted Markdown article looked different from BLS Polymers, Technocraft Ventures and MCX Gold. The importer recognized some tables without wiring them into chart components. | Use one versioned JSON contract with typed datasets and chapter blocks. Convert incoming data to the view model used by the story template. Keep the Markdown import path for older research. |
| The old importer created 35 artificial closes from the first numeric KPI. It sent `series.date` while the chart read `series.time`. | Use observed market data with dates, instrument identity, units and source references. Display one observation as a dated quote, multiple comparable observations as history, and use candles only where actual OHLC data supports them. |
| The Silver JSON parsed as JSON but all 29 sources used Markdown-wrapped URLs. The entered name also needed to match the JSON display name. | Put bare HTTP(S) URLs in `sources[].url`. Use the exact display name and consistent contract identifiers in the prompt. Validate at preview and publish. |
| Long hooks, repeated quotes and bulky KPI grids made Silver hard to scan. Structured blocks were also missing from parts of the published page. | Show a short opening and compact market summary. Keep the full overview, additional research figures and chapter evidence accessible through disclosures. Ask Gemini for a hook up to 45 words and answers up to 55 words, with at most one essential figure per answer. |
| The final Silver chapter looked empty and had no price-range chart. | Render the report's outlook scenarios and watchlist independently of the chart. The volatility illustration needs at least 11 comparable daily closes and suitable variability. Silver supplied six observations, including a quote described as intraday. Require evidence of comparable final closes before using them, with matching venue, expiry, price convention and units. A qualitative scenario is a conditional research view. The plotted ranges illustrate volatility. |

## Code and data map

- `portal/backend/analysis_routes.py` handles add, edit, preview, publish and reader requests. It uses the existing admin and client access rules.
- `portal/backend/story_v2.py` parses, validates and normalizes JSON. `portal/backend/story-v2.1.schema.json` is the current additive schema reference. `portal/backend/story_importer.py` handles legacy Markdown.
- `portal/backend/analysis_repository.py`, `portal/backend/database.py` and portal migrations 018 and 019 cover persistence. Preserve published URLs and access when changing storage.
- `portal/backend/story_view_model.py` adapts imported content for `portal/templates/analysis/story.html`. `portal/static/analysis-story.css` and `analysis-story.js` handle reader styling and charts. Curated examples live in `portal/backend/research_stories.py`. Gold's GOLDBEES chart is an ETF proxy and uses different units from MCX futures.
- `portal/backend/analysis_market.py` computes volatility illustrations. Chart observations, reported KPIs and qualitative scenarios have different roles. A narrative quote cannot supply missing history.
- `portal/tests/test_story_import.py`, `test_story_v2_import.py`, `test_story_v21.py`, `test_ipo_story.py` and `test_research_stories.py` are the first regression checks. Silver fixtures are test data. Compare fixture content with the actual stored report before drawing conclusions about a particular upload.

## Prompt inventory

| File | Use |
| --- | --- |
| [10 Gemini research system prompt v2.1](10-gemini-research-system-prompt-v2.1.txt) | Active system prompt for equities and commodities (`v2.1` schema with `tracking` and named outlook scenarios). |
| [12 Gemini IPO research system prompt](12-gemini-ipo-research-system-prompt.txt) | Active system prompt for Indian IPO research (`ipo_profile` section, subscription table by category, GMP context and `asset_type: "ipo"`). |
| [Reference JSON schema v2.1](story-v2.1.schema.json) | Additive revision of v2 (`schema_version` stays 2). Matches `portal/backend/story-v2.1.schema.json`. |

## Verification

The redesign previously passed 60 portal tests. Verify the current checkout independently. For visual changes, compare preview and client views at narrow and desktop widths in both themes. Confirm actual SVG or canvas output, exact series dates and values, units, sources, and a meaningful outlook when price history is insufficient. HTTP status alone cannot establish chart behavior. Use disposable database state. Keep missing observations visible as a data limitation. Check local and production versions independently when diagnosing a screenshot.

Run `.venv/bin/python -m unittest discover -s portal/tests` and `graphify update .` from the repository root for portal code changes. The root graph is the main entry point for this feature. Use `graphify update stock_analysis` for changes contained in the stock-analysis module.
