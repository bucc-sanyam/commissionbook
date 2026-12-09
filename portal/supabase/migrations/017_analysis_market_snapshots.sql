BEGIN;

CREATE TABLE IF NOT EXISTS public.analysis_market_snapshots (
    asset_id text PRIMARY KEY,
    payload text NOT NULL,
    updated_at text NOT NULL
);
ALTER TABLE public.analysis_market_snapshots ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.analysis_market_snapshots FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE ON public.analysis_market_snapshots TO service_role;

COMMIT;
