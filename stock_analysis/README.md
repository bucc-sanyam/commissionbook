# Stock analysis

This package is the workspace for the planned LangGraph stock-analysis workflow and Langfuse tracing. It currently contains the package boundary and development instructions. The dependencies and workflow will be added when implementation begins.

Keep model and tracing configuration here. Use independent dependencies and tests so development can run without a Flask application, a client session, or ledger credentials. The portal can later call the analysis package through a small adapter.

Query the analysis graph from the repository root.

```sh
graphify query "stock analysis" --graph stock_analysis/graphify-out/graph.json
graphify update stock_analysis
```
