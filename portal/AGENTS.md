# Portal

This module owns the Flask application, templates, static assets, market-data refresh, persistence, migrations, and portal tests. Read `PROJECT_SUMMARY.md` or query the root Graphify graph for the relevant entry point.

From the repository root, run `.venv/bin/python app.py` to launch and `.venv/bin/python -m unittest discover -s portal/tests` to test. Root `app.py`, `api/index.py`, and the root requirements files are launch and deployment adapters. Keep Flask's public URLs and root local state paths compatible when moving portal files.
