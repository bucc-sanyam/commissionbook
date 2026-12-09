# LangGraph & Durable Research Architecture Guide

This document explains how the `stock_analysis/` research workflow, durable checkpoints, job leases, Langfuse observability, and Vercel bounded daily updates work in this repository.

---

## 1. High-Level Architecture

The research system is split into two distinct execution environments:

1. **Admin Environment (`stock_analysis/graph.py` + `stock_analysis/cli.py`):**
   - Runs **initial research**, historical backfills, and model evaluation.
   - Executes all stages in sequence, checkpointing after each stage so an interrupted run can resume without repeating completed work.
2. **Vercel Serverless Environment (`stock_analysis/daily_updates.py`):**
   - Runs **bounded incremental updates** within Vercel's 60-second limit (using a 40-second soft wall-clock budget in `DEFAULT_CONFIG.vercel_budget_seconds`).
   - Claims due work with a lease, fetches a bounded amount of new data, checkpoints, and returns `completed`, `pending`, and `failed` counts.

---

## 2. Core Modules & Every Function

### A. `stock_analysis/contracts.py`
Defines the typed data contracts shared across `stock_analysis/` and `portal/`:
- `Asset`: Canonical instrument identity (`asset_id`, `name`, `asset_type`, `exchange`, `isin`, `provider_mappings`, `currency`, `units`).
- `Series`: Distinguishes `adjusted_equity`, `active_contract`, and `rolling_reference` (crucial for MCX GOLD).
- `Quote`: Timestamped OHLCV bar with `provider`, `retrieved_at`, and `delay_status`.
- `ResearchRequest`: Client-submitted request (`requested` → `under_review` → `approved` / `declined` → `fulfilled`). Never triggers a `ResearchRun` automatically.
- `ResearchRun`: Admin-initiated or scheduled job (`queued` → `running` → `waiting_for_retry` / `draft_ready` / `failed` / `complete`) with `idempotency_key`, `lease_owner`, `lease_expires_at`, and `checkpoint`.
- `Forecast`: 5-horizon scenario output (`1w`, `1m`, `3m`, `6m`, `1y`) with `downside <= central <= upside`.

### B. `stock_analysis/persistence.py` — `AnalysisStore`
Manages durable state, idempotency, and atomic publication:
- `create_or_get_run(run)`: Looks up `run.idempotency_key` (e.g. `eq_bls_polymers:initial:2026-12-08`). If a run with that key already exists, returns `(existing_run, False)` so duplicate jobs are never created.
- `claim_lease(run_id, owner, ttl_seconds=40)`: Atomically claims a run if its `lease_expires_at` is in the past or owned by `owner`. Sets `state="running"`.
- `save_checkpoint(run_id, stage, payload, state="running")`: Persists the output of a completed stage into `run["checkpoint"][stage]` so a resumed run skips already-completed stages.
- `publish_atomically(asset_id, report_id, forecast_ids)`: Updates the published pointer for an asset in one transaction.

### C. `stock_analysis/graph.py` — `run_initial_research`
The staged workflow executes `STAGES` in order:
1. `asset_resolution`: Verifies `asset_id` and its canonical units (`₹ / share` or `₹ / 10 g`).
2. `evidence_acquisition`: Calls the configured provider (`FixtureProvider` when live keys are absent) to fetch historical quotes/evidence.
3. `deterministic_calculations`: Computes reproducible indicators (e.g. `compute_rsi(closes, period=14)`).
4. `forecast_calculation`: Generates or loads the 5-horizon scenario candidates.
5. `validation`: Verifies unit consistency and readiness for draft review.

**Resume behavior:** Before each stage, `run_initial_research` checks `if stage in claimed.checkpoint: continue`. If a stage fails (or is interrupted), `save_checkpoint(..., state="waiting_for_retry")` records the error; re-running with the same `asset_id` and `cutoff` resumes from the exact failed stage.

### D. `stock_analysis/observability.py` — `record_stage_trace`
Records allowlisted metadata (`run_id`, `asset_id`, `stage`, `model_version`, `duration_ms`, `tokens`, `cost_usd`, `retries`, `validation_ok`) to Langfuse when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set. If Langfuse is unconfigured or unreachable, it logs a warning and returns `{"traced": False}` without ever failing the research run.

### E. `stock_analysis/daily_updates.py` — `run_bounded_daily_updates`
Called by `/analysis/api/daily-update` (authenticated via `ANALYSIS_CRON_SECRET` or admin session):
- Loops over enabled assets.
- Checks `time.monotonic() - start >= max(1, budget - 2)` before each asset; if time is nearly up, increments `pending` and exits cleanly so the next invocation can resume.
- Uses `idempotency_key = f"{aid}:update:{cutoff}:{config_version}"` so repeated cron calls on the same day are idempotent.

### F. `stock_analysis/cli.py`
Admin CLI entry points:
- `python -m stock_analysis.cli initial --asset-id eq_bls_polymers --cutoff 2026-12-09`
- `python -m stock_analysis.cli publish --asset-id eq_bls_polymers --report-id rep_bls_v1`
- `python -m stock_analysis.cli news --asset-id eq_bls_polymers --days 30`
- `python -m stock_analysis.cli mcx-bhavcopy path/to/udiff.csv`
