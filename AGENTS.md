# Repository scope

- Website work stays in `portal/`. Read `portal/AGENTS.md` for its entry points and deployment checks.
- LangGraph and Langfuse work stays in `stock_analysis/`. Start with `stock_analysis/AGENTS.md` and query its scoped Graphify graph. Open portal files only when the request changes website integration.
- See `REPO_STRUCTURE.txt` for the layout and root launchers.
- Run `graphify update .` at the repository root after changing portal code or the integration between modules. For work contained in stock analysis, use `graphify update stock_analysis` to refresh its graph without rescanning the portal.
