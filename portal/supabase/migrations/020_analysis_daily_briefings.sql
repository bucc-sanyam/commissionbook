BEGIN;
CREATE TABLE IF NOT EXISTS public.analysis_daily_briefings (
    briefing_id text PRIMARY KEY, slot text NOT NULL, status text NOT NULL,
    payload text NOT NULL, created_at text NOT NULL, updated_at text NOT NULL
);
CREATE INDEX IF NOT EXISTS analysis_daily_briefings_created_idx ON public.analysis_daily_briefings (created_at DESC);
ALTER TABLE public.analysis_daily_briefings ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.analysis_daily_briefings FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.analysis_daily_briefings TO service_role;
COMMIT;
