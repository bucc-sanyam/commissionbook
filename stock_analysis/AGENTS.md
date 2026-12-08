# Stock analysis

Start with `README.md` and query `stock_analysis/graphify-out/graph.json` for code discovery. Keep graph nodes, tools, prompts, tracing setup, dependencies, and tests in this module. Do not open or edit `portal/` for an analysis-only request.

Build and test the analysis workflow independently of Flask and the portal's persistence layer. When the user requests portal integration, expose a small public entry point here and put the HTTP adapter in `portal/`. Pass explicit inputs into the analysis module and return results for the adapter to render.

From the repository root, refresh the scoped graph with `graphify update stock_analysis`.
