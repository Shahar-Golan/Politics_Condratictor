"""Database operations for PolitiTweet ingest."""
import os
from datetime import datetime, timezone
from typing import Any

import psycopg
from dotenv import load_dotenv


class TweetDB:
    """Manages database connections and operations."""
    
    def __init__(self, database_url: str | None = None):
        """Initialize DB with connection string."""
        if not database_url:
            load_dotenv()
            database_url = os.getenv("DATABASE_URL")
        
        if not database_url:
            raise ValueError("DATABASE_URL not set in environment or .env")
        
        self.database_url = database_url
        self.conn = None
    
    def connect(self) -> None:
        """Establish database connection."""
        if not self.conn:
            self.conn = psycopg.connect(self.database_url)
    
    def close(self) -> None:
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
    
    def create_tables(self) -> None:
        """Create schema tables if they don't exist."""
        self.connect()
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        with open(schema_path, "r") as f:
            schema_sql = f.read()
        
        with self.conn.cursor() as cur:
            cur.execute(schema_sql)
        self.conn.commit()
        print("[OK] Tables created/verified")
    
    def insert_tweet(self, tweet_data: dict[str, Any]) -> bool:
        """
        Insert or update a single tweet in the database.
        
        Args:
            tweet_data: Dictionary with tweet fields (id, account_id, text, etc.)
        
        Returns:
            True if inserted/updated, False if failed
        """
        self.connect()
        
        # Parse created_at string (e.g., "Posted April 3, 2023") to timestamptz
        created_at_str = tweet_data.get("created_at", "")
        try:
            # Try to parse "Posted April 3, 2023" format
            if created_at_str.startswith("Posted "):
                date_part = created_at_str.replace("Posted ", "")
                # Assume current year if not specified
                if date_part.endswith(str(datetime.now(timezone.utc).year)):
                    created_at = datetime.strptime(date_part, "%B %d, %Y").replace(tzinfo=timezone.utc)
                else:
                    created_at = datetime.strptime(date_part + f" {datetime.now(timezone.utc).year}", "%B %d, %Y").replace(tzinfo=timezone.utc)
            else:
                created_at = datetime.now(timezone.utc)
        except Exception:
            created_at = datetime.now(timezone.utc)
        
        collected_at = datetime.now(timezone.utc)
        
        # Extract fields
        tweet_id = tweet_data.get("id")
        account_id = tweet_data.get("account_id")
        text = tweet_data.get("text", "")
        is_retweet = tweet_data.get("is_retweet", False)
        
        user = tweet_data.get("user", {})
        author_name = user.get("name", "")
        author_screen_name = user.get("screen_name", "")
        author_user_id = user.get("id")
        
        # Computed fields
        text_len = len(text)
        is_reply = False  # Can't determine from HTML
        has_hashtags = "#" in text
        has_urls = "http" in text or "t.co" in text
        has_mentions = "@" in text
        
        try:
            with self.conn.cursor() as cur:
                # Insert with ON CONFLICT for idempotency
                cur.execute(
                    """
                    INSERT INTO tweets (
                        tweet_id, account_id, author_user_id, author_screen_name, author_name,
                        created_at, lang, text, source_app, retweet_count, favorite_count,
                        is_quote_status, in_reply_to_status_id, in_reply_to_user_id, entities,
                        collected_at, is_reply, has_hashtags, has_urls, has_mentions, text_len
                    ) VALUES (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s
                    )
                    ON CONFLICT (tweet_id) DO NOTHING
                    """,
                    (
                        tweet_id, account_id, author_user_id, author_screen_name, author_name,
                        created_at, None, text, None, 0, 0,
                        False, None, None, None,
                        collected_at, is_reply, has_hashtags, has_urls, has_mentions, text_len
                    )
                )
            self.conn.commit()
            return True
        except Exception as exc:
            print(f"[FAIL] Insert failed for tweet {tweet_id}: {exc}")
            self.conn.rollback()
            return False
    
    def insert_tweets_batch(self, tweets: list[dict[str, Any]]) -> int:
        """
        Insert multiple tweets in a batch.
        
        Args:
            tweets: List of tweet data dictionaries
        
        Returns:
            Number of tweets successfully inserted
        """
        inserted_count = 0
        for tweet_data in tweets:
            if self.insert_tweet(tweet_data):
                inserted_count += 1
        return inserted_count
    
    def get_tweet_count(self, account_id: int) -> int:
        """Get count of tweets for an account."""
        self.connect()
        with self.conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM tweets WHERE account_id = %s", (account_id,))
            return cur.fetchone()[0]
    
    def get_date_range(self, account_id: int) -> tuple[str, str]:
        """Get min and max created_at dates for an account."""
        self.connect()
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT 
                    MIN(created_at)::text,
                    MAX(created_at)::text
                FROM tweets
                WHERE account_id = %s
                """,
                (account_id,)
            )
            result = cur.fetchone()
            if result and result[0]:
                return (result[0], result[1])
            return ("N/A", "N/A")
