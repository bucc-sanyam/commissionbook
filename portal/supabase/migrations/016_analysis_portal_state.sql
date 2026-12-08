BEGIN;

CREATE TABLE IF NOT EXISTS public.analysis_portal_state (
    id integer PRIMARY KEY CHECK (id = 1),
    payload text NOT NULL
);
ALTER TABLE public.analysis_portal_state ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.analysis_portal_state FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE ON public.analysis_portal_state TO service_role;

COMMIT;
