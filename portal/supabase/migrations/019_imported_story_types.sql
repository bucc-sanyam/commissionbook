BEGIN;

ALTER TABLE public.imported_stock_stories
    ADD COLUMN IF NOT EXISTS asset_type text NOT NULL DEFAULT 'equity',
    ADD COLUMN IF NOT EXISTS instrument text DEFAULT 'equity',
    ADD COLUMN IF NOT EXISTS currency text DEFAULT 'INR',
    ADD COLUMN IF NOT EXISTS quote_unit text DEFAULT '₹ / share',
    ADD COLUMN IF NOT EXISTS chapter_count integer NOT NULL DEFAULT 12,
    ADD COLUMN IF NOT EXISTS identity_key text;

UPDATE public.imported_stock_stories
SET identity_key = COALESCE(identity_key, asset_type || ':' || normalized_name || ':' || COALESCE(listing, ''))
WHERE identity_key IS NULL;

ALTER TABLE public.imported_stock_stories
    DROP CONSTRAINT IF EXISTS imported_stock_stories_normalized_name_key;

CREATE UNIQUE INDEX IF NOT EXISTS idx_imported_stock_stories_identity_key
    ON public.imported_stock_stories (identity_key);

COMMIT;
