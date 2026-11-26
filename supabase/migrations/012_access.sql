BEGIN;
CREATE TABLE IF NOT EXISTS public.auth_sessions (token_hash text PRIMARY KEY, expires_at bigint NOT NULL);
CREATE INDEX IF NOT EXISTS idx_auth_sessions_expiry ON public.auth_sessions(expires_at);
CREATE TABLE IF NOT EXISTS public.login_attempts (
    bucket text PRIMARY KEY, expires_at bigint NOT NULL, attempts integer NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_login_attempts_expiry ON public.login_attempts(expires_at);
CREATE TABLE IF NOT EXISTS public.payment_reports (
    id text PRIMARY KEY,
    client_id bigint NOT NULL UNIQUE REFERENCES public.clients(id) ON DELETE CASCADE,
    amount numeric(20,2) NOT NULL CHECK (amount > 0),
    reported_at timestamptz NOT NULL DEFAULT now()
);
ALTER TABLE public.auth_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.login_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.payment_reports ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.auth_sessions, public.login_attempts, public.payment_reports FROM PUBLIC, anon, authenticated;

-- Replace links disclosed by the old sign-in page once, including on migration retries.
DO $$
BEGIN
    INSERT INTO public.settings(key,value) VALUES ('access_schema_v1','1') ON CONFLICT DO NOTHING;
    IF FOUND THEN
        DELETE FROM public.settings WHERE key IN ('upload_token', 'upload_short_url');
        UPDATE public.clients SET password_hash=NULL WHERE password_plain='Client@1234';
        UPDATE public.clients SET password_plain=NULL WHERE password_plain IS NOT NULL;
    END IF;
END;
$$;
COMMIT;
