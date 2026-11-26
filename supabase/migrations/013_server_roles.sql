BEGIN;

DROP POLICY IF EXISTS "Allow all actions" ON public.client_shares;
DROP POLICY IF EXISTS "Allow all actions" ON public.client_alerts;
DROP POLICY IF EXISTS "Allow all actions" ON public.client_alert_views;
DROP POLICY IF EXISTS "Allow all actions" ON public.stock_prices;
DROP POLICY IF EXISTS "Allow all actions" ON public.stock_aliases;
DROP POLICY IF EXISTS "Allow all push actions" ON public.client_push_subscriptions;

ALTER TABLE public.stock_price_targets ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.client_shares, public.client_alerts, public.client_alert_views,
    public.stock_prices, public.stock_aliases, public.client_push_subscriptions,
    public.stock_price_targets FROM PUBLIC, anon, authenticated;
REVOKE ALL ON SEQUENCE public.client_shares_id_seq, public.client_alerts_id_seq,
    public.client_alert_views_id_seq, public.stock_aliases_id_seq,
    public.client_push_subscriptions_id_seq, public.stock_price_targets_id_seq
    FROM PUBLIC, anon, authenticated;

ALTER TABLE public.uploads
    ADD COLUMN IF NOT EXISTS review_status text NOT NULL DEFAULT 'posted'
        CHECK (review_status IN ('pending', 'posted', 'rejected')),
    ADD COLUMN IF NOT EXISTS review_rows text,
    ADD COLUMN IF NOT EXISTS submitted_phone text;

COMMIT;
