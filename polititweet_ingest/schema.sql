-- Schema for PolitiTweet ingest

CREATE TABLE IF NOT EXISTS raw_tweets (
    tweet_id BIGINT PRIMARY KEY,
    account_id BIGINT NOT NULL,
    source_provider TEXT NOT NULL,
    fetched_at TIMESTAMPTZ NOT NULL,
    raw_json JSONB NOT NULL
);

CREATE TABLE IF NOT EXISTS tweets (
    tweet_id BIGINT PRIMARY KEY,
    account_id BIGINT NOT NULL,
    author_screen_name TEXT,
    author_name TEXT,
    created_at TIMESTAMPTZ NOT NULL,
    text TEXT NOT NULL,
    has_hashtags BOOLEAN,
    has_urls BOOLEAN,
    has_mentions BOOLEAN,
    text_len INTEGER
);

CREATE INDEX IF NOT EXISTS idx_tweets_account_created_at
    ON tweets (account_id, created_at);

CREATE INDEX IF NOT EXISTS idx_tweets_created_at
    ON tweets (created_at);

CREATE INDEX IF NOT EXISTS idx_raw_tweets_account_id
    ON raw_tweets (account_id);
