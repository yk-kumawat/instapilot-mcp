CREATE TABLE IF NOT EXISTS instagram_oauth_states (
    state_hash TEXT PRIMARY KEY,

    user_id TEXT NOT NULL
        REFERENCES "user" ("id")
        ON DELETE CASCADE,

    expires_at TEXT NOT NULL,

    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_instagram_oauth_states_expires_at
ON instagram_oauth_states (expires_at);

CREATE INDEX IF NOT EXISTS idx_instagram_oauth_states_user_id
ON instagram_oauth_states (user_id);
