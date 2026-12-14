BEGIN;
CREATE TABLE IF NOT EXISTS public.analysis_refresh_runs (
    run_id text PRIMARY KEY, trigger text NOT NULL, slot text NOT NULL,
    created_at text NOT NULL, updated_at text NOT NULL, publication text NOT NULL,
    lease_until bigint NOT NULL DEFAULT 0, claim text, payload text NOT NULL
);
CREATE INDEX IF NOT EXISTS analysis_refresh_runs_created_idx ON public.analysis_refresh_runs (created_at);
ALTER TABLE public.analysis_refresh_runs ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.analysis_refresh_runs FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.analysis_refresh_runs TO service_role;
COMMIT;
