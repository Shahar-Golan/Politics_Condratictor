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
    author_user_id BIGINT,
    author_screen_name TEXT,
    author_name TEXT,
    created_at TIMESTAMPTZ NOT NULL,
    lang TEXT,
    text TEXT NOT NULL,
    source_app TEXT,
    retweet_count INTEGER,
    favorite_count INTEGER,
    is_quote_status BOOLEAN,
    in_reply_to_status_id BIGINT,
    in_reply_to_user_id BIGINT,
    entities JSONB,
    collected_at TIMESTAMPTZ NOT NULL,
    is_reply BOOLEAN,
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
