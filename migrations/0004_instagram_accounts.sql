CREATE TABLE IF NOT EXISTS instagram_accounts (
    id TEXT PRIMARY KEY,

    user_id TEXT NOT NULL
        REFERENCES "user" ("id")
        ON DELETE CASCADE,

    instagram_user_id TEXT NOT NULL,
    username TEXT NOT NULL,

    access_token_encrypted TEXT,

    token_expires_at TEXT,

    status TEXT NOT NULL DEFAULT 'connected'
        CHECK (status IN ('connected', 'disconnected')),

    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_instagram_accounts_active_unique
ON instagram_accounts (instagram_user_id)
WHERE status = 'connected';

CREATE INDEX IF NOT EXISTS idx_instagram_accounts_user_id
ON instagram_accounts (user_id);

CREATE INDEX IF NOT EXISTS idx_instagram_accounts_status
ON instagram_accounts (status);