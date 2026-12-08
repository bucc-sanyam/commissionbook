BEGIN;

-- Some existing installations created these tables before their RLS migrations ran.
ALTER TABLE public.client_push_subscriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.stock_aliases ENABLE ROW LEVEL SECURITY;

COMMIT;
