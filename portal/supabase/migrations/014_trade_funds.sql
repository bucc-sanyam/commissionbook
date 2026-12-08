BEGIN;

ALTER TABLE public.funds ADD COLUMN IF NOT EXISTS trade_id bigint
    REFERENCES public.trades(id) ON DELETE CASCADE;

-- Pre-migration postings used a generated note. Keep manual entries intact.
-- If several old rows reference the same trade, preserve their amounts for
-- review and link only the oldest posting. Applying this migration is idempotent.
WITH legacy AS (
    SELECT f.id, t.id AS tid, row_number() OVER (PARTITION BY t.id ORDER BY f.id) AS ordinal
    FROM public.funds f
    JOIN public.trades t ON t.client_id = f.client_id
        AND t.id::text = substring(f.notes FROM '\[Trade #([0-9]+)\]$')
    WHERE f.trade_id IS NULL AND f.notes ~ '^\[Realized (Profit|Loss)\] .+ \([^()]+ sh\) \[Trade #[0-9]+\]$'
      AND NOT EXISTS (SELECT 1 FROM public.funds linked WHERE linked.trade_id=t.id)
)
UPDATE public.funds f SET trade_id=legacy.tid FROM legacy WHERE f.id=legacy.id AND legacy.ordinal=1;
CREATE UNIQUE INDEX IF NOT EXISTS idx_funds_trade ON public.funds(trade_id);

COMMIT;
