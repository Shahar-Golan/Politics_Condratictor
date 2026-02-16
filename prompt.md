# FILE: polititweet_to_postgres_kamala_harris.prompt
# PURPOSE: Guide Copilot to implement a minimal pipeline:
#          (1) scrape PolitiTweet tweets for a single account (Kamala Harris, account=30354991)
#          (2) store into Postgres (local)
#          (3) decide + implement a clean storage schema (raw + canonical) + engineered flags
#
# IMPORTANT:
# - Start with Kamala Harris only and make it work end-to-end.
# - Be polite to the website: add rate limiting + retries + resumability.
# - Ensure idempotency (no duplicates on re-run).

#
# INPUT:
# - Base URL: https://polititweet.org/tweets?account=30354991
# - Coverage goal for this pilot: 2020-01-01 -> 2023-04-03 (or whatever the site provides)
#
# OUTPUT:
# - Postgres tables populated with tweets
# - A small report printed at the end (counts, date range)
#
# MANUAL STEPS I (the user) WILL DO:
# - Provide Postgres connection string as env var DATABASE_URL
#   Examples:
#     Local:  its in .env

# - Create the Postgres DB instance (local) and ensure network access.
# - Install Python deps in a venv (copilot should list requirements.txt).
#
# MANUAL STEPS COPILOT MUST ASK ME FOR (ONLY IF NEEDED):
# - If the site requires cookies/auth (unlikely): ask me to provide them.
# - If pagination pattern is unclear: print discovered "next page" links for me to confirm.
#
# =========================
# MISSION 0 — Decide schema
# =========================
# Implement TWO storage layers:
#
# (A) raw_tweets table (store full JSON blob for reproducibility)
# Required columns:
# - tweet_id BIGINT PRIMARY KEY
# - account_id BIGINT NOT NULL          # 30354991
# - source_provider TEXT NOT NULL       # "polititweet"
# - fetched_at TIMESTAMPTZ NOT NULL
# - raw_json JSONB NOT NULL
#
# (B) tweets table (canonical fields used by later agents/search)
# Required columns:
# - tweet_id BIGINT PRIMARY KEY
# - account_id BIGINT NOT NULL
# - author_user_id BIGINT               # from JSON: user.id
# - author_screen_name TEXT             # from JSON: user.screen_name
# - author_name TEXT                    # from JSON: user.name
# - created_at TIMESTAMPTZ NOT NULL     # parse JSON created_at to UTC timestamptz
# - lang TEXT
# - text TEXT NOT NULL
# - source_app TEXT                     # from JSON: source (HTML string ok or strip tag)
# - retweet_count INTEGER
# - favorite_count INTEGER
# - is_quote_status BOOLEAN
# - in_reply_to_status_id BIGINT
# - in_reply_to_user_id BIGINT
# - entities JSONB                      # keep hashtags/urls/mentions/symbols arrays
# - collected_at TIMESTAMPTZ NOT NULL   # same as fetched_at
#
# Engineered flags (computed at ingest time):
# - is_reply BOOLEAN                    # in_reply_to_status_id is not null
# - has_hashtags BOOLEAN                # entities.hashtags length > 0
# - has_urls BOOLEAN                    # entities.urls length > 0
# - has_mentions BOOLEAN                # entities.user_mentions length > 0
# - text_len INTEGER                    # length(text)
#
# Indexes:
# - tweets(account_id, created_at)
# - tweets(created_at)
# - raw_tweets(account_id)
#
# NOTE: Keep the schema minimal. Prefer storing "entities" as JSONB rather than exploding tables for v0.
#
# ===============================
# MISSION 1 — Scraper (PolitiTweet)
# ===============================
# Build a Python scraper that:
# 1) Fetches paginated tweet pages for account=30354991
# 2) Extracts tweet JSON objects (as shown in the example the user provided)
# 3) Stops when:
#    - no more pages OR
#    - oldest tweet on page is older than 2020-01-01 (configurable)
#
# Requirements:
# - Use requests + BeautifulSoup (or similar) to fetch/parse HTML.
# - Identify where the tweet JSON lives in the page (script tag / embedded data / data attribute).
# - Implement robust parsing:
#   - If page structure changes, fail with a clear error and dump the HTML snippet to logs.
#
# Politeness:
# - Rate limit: sleep 0.5–1.5 seconds between pages (random jitter).
# - Retry: exponential backoff on 429/5xx.
#
# Resumability:
# - Store progress in a local checkpoint file:
#   checkpoint.json: { "account_id": 30354991, "last_page_fetched": N, "last_fetched_at": ... }
# - On rerun, continue from last_page_fetched + 1.
#
# Idempotency:
# - Each tweet has tweet_id; inserts must be ON CONFLICT DO NOTHING / upsert.
#
# Config:
# - account_id=30354991
# - start_date=2020-01-01
# - max_pages optional (for testing)
#
# CLI interface:
# - python ingest_polititweet.py --account 30354991 --start-date 2020-01-01 --max-pages 5
#
# ======================================
# MISSION 2 — Postgres (local or AWS RDS)
# ======================================
# Build a Postgres integration that:
# - Reads DATABASE_URL from environment
# - Creates tables if not exist (migrations or a simple "create_tables.sql")
# - Inserts raw + canonical rows in a single transaction per page
#
# Implementation guidance:
# - Use psycopg (psycopg3) or SQLAlchemy (pick one, not both).
# - Use server-side prepared statements or batched inserts for speed.
#
# Data parsing:
# - Convert created_at string like "Sat Apr 01 15:12:01 +0000 2023" into timestamptz.
# - Ensure tweet_id fits BIGINT (it does).
#
# ======================================
# MISSION 3 — Validation + small reporting
# ======================================
# After ingest completes:
# Print:
# - total tweets stored for that account
# - min(created_at), max(created_at)
# - count replies vs non-replies
# - count tweets with urls/hashtags/mentions
#
# Also write a small "run_report.json" with the above stats.
#
# ======================================
# PROJECT STRUCTURE (suggested)
# ======================================
# /polititweet_ingest/
#   ingest_polititweet.py
#   db.py
#   schema.sql
#   checkpoint.json          # auto-generated
#   requirements.txt
#   README.md
#
# README must include:
# - How to set DATABASE_URL
# - How to run a 5-page test
# - How to run full backfill
#
# ======================================
# ACCEPTANCE CRITERIA
# ======================================
# 1) Running max-pages=2 successfully stores tweets in Postgres.
# 2) Re-running does not duplicate tweets (same tweet_id).
# 3) Full run (no max-pages) can continue via checkpoint if interrupted.
# 4) Basic report prints and matches DB content.
#
# END OF PROMPT
