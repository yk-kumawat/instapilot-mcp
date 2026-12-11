
CREATE TABLE IF NOT EXISTS scheduled_posts (
    id TEXT PRIMARY KEY,

    media_type TEXT NOT NULL
        CHECK (media_type IN ('IMAGE', 'REEL')),

    media_url TEXT NOT NULL,
    caption TEXT NOT NULL DEFAULT '',

    share_to_feed INTEGER NOT NULL DEFAULT 1
        CHECK (share_to_feed IN (0, 1)),

    scheduled_at TEXT NOT NULL,

    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (
            status IN (
                'pending',
                'publishing',
                'published',
                'failed',
                'cancelled'
            )
        ),

    creation_id TEXT,
    published_media_id TEXT,

    error_message TEXT,
    retry_count INTEGER NOT NULL DEFAULT 0
        CHECK (retry_count >= 0),

    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_scheduled_posts_due
ON scheduled_posts (status, scheduled_at);
