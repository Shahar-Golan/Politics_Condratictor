"""Smart date fix script - fetches individual tweets and updates dates in DB."""
import sys
import time
import random
from datetime import datetime, timezone
from typing import Optional

import requests
from bs4 import BeautifulSoup
from db import TweetDB


def fetch_tweet_page(account_id: int, tweet_id: int, session: requests.Session) -> Optional[str]:
    """Fetch individual tweet page."""
    url = f"https://polititweet.org/tweet"
    params = {"account": account_id, "tweet": tweet_id}
    
    try:
        resp = session.get(url, params=params, timeout=10)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as exc:
        print(f"[FAIL] Failed to fetch tweet {tweet_id}: {exc}")
        return None


def parse_date_from_tweet_page(html: str) -> Optional[str]:
    """Extract the date from individual tweet page."""
    soup = BeautifulSoup(html, "html.parser")
    
    # Look for the date tag (similar to scraper)
    date_tag = soup.find("span", class_=["tag", "is-white"])
    if date_tag:
        date_text = date_tag.get_text(strip=True)
        return date_text
    
    return None


def parse_date_string(date_str: str) -> Optional[datetime]:
    """Parse date string to datetime object."""
    if not date_str or not date_str.startswith("Posted "):
        return None
    
    try:
        date_part = date_str.replace("Posted ", "")
        
        # Check if year is present
        if "," in date_part and len(date_part.split(",")[-1].strip()) == 4:
            created_at = datetime.strptime(date_part, "%B %d, %Y").replace(tzinfo=timezone.utc)
            return created_at
        else:
            # No year, assume current year
            created_at = datetime.strptime(date_part + f", {datetime.now(timezone.utc).year}", "%B %d, %Y").replace(tzinfo=timezone.utc)
            return created_at
    except Exception as e:
        print(f"[WARN] Failed to parse date '{date_str}': {e}")
        return None


def fix_dates() -> int:
    """Fix dates for all tweets in the database."""
    print(f"\n{'='*80}")
    print(f"SMART DATE FIX SCRIPT")
    print(f"{'='*80}\n")
    
    db = TweetDB()
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    })
    
    try:
        db.connect()
        
        # Get all tweets with their IDs
        print("Fetching tweets from database...")
        with db.conn.cursor() as cur:
            cur.execute("""
                SELECT tweet_id, account_id, created_at
                FROM tweets
                ORDER BY account_id, tweet_id
            """)
            tweets = cur.fetchall()
        
        total_tweets = len(tweets)
        print(f"Found {total_tweets} tweets to check\n")
        
        if total_tweets == 0:
            print("No tweets to fix.")
            return 0
        
        # Confirm before proceeding
        response = input(f"Fetch and update dates for {total_tweets} tweets? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("Operation cancelled.")
            return 0
        
        updated_count = 0
        failed_count = 0
        skipped_count = 0
        
        print(f"\nStarting date fix process...\n")
        
        for idx, (tweet_id, account_id, current_date) in enumerate(tweets, 1):
            if idx % 100 == 0:
                print(f"Progress: {idx}/{total_tweets} tweets processed "
                      f"(Updated: {updated_count}, Failed: {failed_count}, Skipped: {skipped_count})")
            
            # Fetch individual tweet page
            html = fetch_tweet_page(account_id, tweet_id, session)
            if not html:
                failed_count += 1
                continue
            
            # Parse date from page
            date_str = parse_date_from_tweet_page(html)
            if not date_str:
                print(f"[WARN] No date found for tweet {tweet_id}")
                skipped_count += 1
                continue
            
            # Convert to datetime
            parsed_date = parse_date_string(date_str)
            if not parsed_date:
                failed_count += 1
                continue
            
            # Update database
            try:
                with db.conn.cursor() as cur:
                    cur.execute("""
                        UPDATE tweets
                        SET created_at = %s
                        WHERE tweet_id = %s
                    """, (parsed_date, tweet_id))
                db.conn.commit()
                updated_count += 1
            except Exception as exc:
                print(f"[FAIL] Failed to update tweet {tweet_id}: {exc}")
                db.conn.rollback()
                failed_count += 1
            
            # Rate limiting - be nice to the server
            if idx % 10 == 0:
                time.sleep(random.uniform(0.2, 0.5))
        
        # Final summary
        print(f"\n{'='*80}")
        print(f"DATE FIX COMPLETE")
        print(f"{'='*80}")
        print(f"Total tweets processed: {total_tweets}")
        print(f"Successfully updated: {updated_count}")
        print(f"Failed: {failed_count}")
        print(f"Skipped: {skipped_count}")
        print(f"{'='*80}\n")
        
        return 0 if failed_count == 0 else 1
        
    except Exception as exc:
        print(f"[FAIL] Date fix failed: {exc}", file=sys.stderr)
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(fix_dates())
