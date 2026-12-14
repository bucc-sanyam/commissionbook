# Stock analysis

This package is the workspace for the planned LangGraph stock-analysis workflow and Langfuse tracing. It currently contains the package boundary and development instructions. The dependencies and workflow will be added when implementation begins.

Keep model and tracing configuration here. Use independent dependencies and tests so development can run without a Flask application, a client session, or ledger credentials. The portal can later call the analysis package through a small adapter.

Query the analysis graph from the repository root.

```sh
graphify query "stock analysis" --graph stock_analysis/graphify-out/graph.json
graphify update stock_analysis
```

The portal integrates `stock_analysis/news/` for dated briefings and `stock_analysis/chat/` for questions on a published research story. The chat package takes an explicit evidence collection from its caller. Exact financial metrics come from typed data and deterministic calculations. A model may select evidence IDs for broader questions. The package renders only the approved evidence and carries its citation references through to the caller.
