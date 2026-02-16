import json
import re
import sys
import time
import random
import os
from datetime import datetime, timezone
from typing import Any, Optional

import requests
from bs4 import BeautifulSoup
from db import TweetDB


class PolititweetScraper:
    BASE_URL = "https://polititweet.org/tweets"
    DEFAULT_ACCOUNT_ID = 30354991
    CHECKPOINT_FILE = "checkpoint.json"
    
    def __init__(self, account_id: int = DEFAULT_ACCOUNT_ID, db: TweetDB | None = None):
        self.account_id = account_id
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        self.db = db
        self.checkpoint = self._load_checkpoint()
    
    def verify_connection(self) -> bool:
        """Test if the website is accessible."""
        try:
            params = {"account": self.account_id}
            resp = self.session.get(self.BASE_URL, params=params, timeout=10)
            resp.raise_for_status()
            print(f"[OK] Connection successful (status {resp.status_code})")
            return True
        except requests.RequestException as exc:
            print(f"[FAIL] Connection failed: {exc}", file=sys.stderr)
            return False
    
    def fetch_page(self, page_num: int = 1) -> Optional[str]:
        """Fetch a single page of tweets."""
        params = {"account": self.account_id}
        if page_num > 1:
            params["page"] = page_num
        
        try:
            resp = self.session.get(self.BASE_URL, params=params, timeout=15)
            resp.raise_for_status()
            print(f"[OK] Fetched page {page_num} ({len(resp.content)} bytes)")
            return resp.text
        except requests.RequestException as exc:
            print(f"[FAIL] Fetch failed: {exc}", file=sys.stderr)
            return None
    
    def extract_tweets_from_html(self, html: str) -> list[dict[str, Any]]:
        """Extract tweet data from the HTML page."""
        soup = BeautifulSoup(html, "html.parser")
        tweets = []
        
        # Find all tweet-card elements (links)
        tweet_cards = soup.find_all("a", class_="tweet-card")
        
        for card in tweet_cards:
            # Extract tweet ID from href
            href = card.get("href", "")
            if "tweet=" in href:
                tweet_id_str = href.split("tweet=")[-1]
                try:
                    tweet_id = int(tweet_id_str)
                except ValueError:
                    continue
                
                # Extract basic tweet info from the card
                # Author info
                author_strong = card.find("strong")
                author_name = author_strong.get_text(strip=True) if author_strong else ""
                
                # Username (span with has-text-grey)
                username_span = card.find("span", class_="has-text-grey")
                author_screen_name = username_span.get_text(strip=True).lstrip("@") if username_span else ""
                
                # Tweet text (p with small-top-margin)
                text_p = None
                for p in card.find_all("p"):
                    if "small-top-margin" in p.get("class", []):
                        text_p = p
                        break
                
                tweet_text = ""
                if text_p:
                    # Get text but exclude the PolitiTweet.org attribution
                    text_parts = []
                    for content in text_p.contents:
                        if isinstance(content, str):
                            text_parts.append(content.strip())
                        elif content.name != "span":  # Skip the attribution span
                            text_parts.append(content.get_text(strip=True))
                    tweet_text = " ".join(text_parts).strip()
                    # Remove the trailing attribution
                    if "— PolitiTweet.org" in tweet_text:
                        tweet_text = tweet_text.split("— PolitiTweet.org")[0].strip()
                
                # Posted date (tag with is-white)
                date_tag = card.find("span", class_="tag is-white")
                posted_at = date_tag.get_text(strip=True) if date_tag else ""
                
                # Check for retweet tag
                is_retweet = False
                for tag in card.find_all("span", class_="tag"):
                    if "Retweet" in tag.get_text():
                        is_retweet = True
                        break
                
                tweet_data = {
                    "id": tweet_id,
                    "id_str": str(tweet_id),
                    "text": tweet_text,
                    "account_id": self.account_id,
                    "user": {
                        "name": author_name,
                        "screen_name": author_screen_name,
                        "id": self.account_id,
                    },
                    "created_at": posted_at,
                    "is_retweet": is_retweet,
                }
                tweets.append(tweet_data)
        
        return tweets
    
    def run_test(self, max_pages: int = 1) -> bool:
        """Run a test fetch and parse."""
        print(f"\n=== PolitiTweet Scraper Test ===")
        print(f"Account ID: {self.account_id}")
        print(f"Max pages: {max_pages}\n")
        
        if not self.verify_connection():
            return False
        
        for page_num in range(1, max_pages + 1):
            html = self.fetch_page(page_num)
            if not html:
                return False
            
            tweets = self.extract_tweets_from_html(html)
            print(f"  Found {len(tweets)} tweets on page {page_num}")
            
            # Store tweets in DB if available
            if self.db and tweets:
                inserted = self.db.insert_tweets_batch(tweets)
                print(f"  Stored {inserted} tweets in database")
            
            if tweets:
                print(f"\n  Sample tweets (first 2):")
                for i, tweet in enumerate(tweets[:2], 1):
                    tweet_id = tweet.get("id") or tweet.get("id_str")
                    text = tweet.get("text", "")[:60]
                    created = tweet.get("created_at", "")
                    print(f"    {i}. ID={tweet_id} | {text}... | {created}")
                print()
            
            # Rate limiting: sleep between pages
            if page_num < max_pages:
                sleep_time = random.uniform(0.5, 1.5)
                time.sleep(sleep_time)
        
        return True
    
    def _load_checkpoint(self) -> dict[str, Any]:
        """Load resumption checkpoint from file."""
        if os.path.exists(self.CHECKPOINT_FILE):
            try:
                with open(self.CHECKPOINT_FILE, "r") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"account_id": self.account_id, "last_page_fetched": 0, "last_fetched_at": None}
    
    def _save_checkpoint(self) -> None:
        """Save resumption checkpoint to file."""
        self.checkpoint["last_fetched_at"] = datetime.now(timezone.utc).isoformat()
        with open(self.CHECKPOINT_FILE, "w") as f:
            json.dump(self.checkpoint, f, indent=2)


def main() -> int:
    db = TweetDB()
    try:
        db.create_tables()
    except Exception as exc:
        print(f"[FAIL] Could not create tables: {exc}", file=sys.stderr)
        return 1
    
    scraper = PolititweetScraper(db=db)
    try:
        success = scraper.run_test(max_pages=10)
        
        # Print summary
        if db:
            count = db.get_tweet_count(scraper.account_id)
            min_date, max_date = db.get_date_range(scraper.account_id)
            print(f"\n=== Summary ===")
            print(f"Total tweets stored: {count}")
            print(f"Date range: {min_date} to {max_date}")
        
        return 0 if success else 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
