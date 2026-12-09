BEGIN;

CREATE TABLE IF NOT EXISTS public.imported_stock_stories (
    asset_id text PRIMARY KEY,
    stock_name text NOT NULL,
    normalized_name text NOT NULL UNIQUE,
    listing text,
    publication_state text NOT NULL DEFAULT 'published',
    raw_markdown text NOT NULL,
    story_payload text NOT NULL,
    summary_payload text NOT NULL,
    created_at text NOT NULL,
    updated_at text NOT NULL,
    published_at text
);
ALTER TABLE public.imported_stock_stories ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.imported_stock_stories FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.imported_stock_stories TO service_role;

COMMIT;
