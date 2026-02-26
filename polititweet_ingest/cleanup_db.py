"""Cleanup script to delete corrupted tweet data from the database."""
import sys
from db import TweetDB


def main() -> int:
    """Delete all tweets for the specified account."""
    # Account ID for Joe Biden on PolitiTweet
    ACCOUNT_ID = 1074480192
    
    print(f"\n=== Database Cleanup Script ===")
    print(f"This will delete ALL tweets for account {ACCOUNT_ID}")
    
    # Confirm before deleting
    response = input("\nAre you sure you want to continue? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("Cleanup cancelled.")
        return 0
    
    db = TweetDB()
    try:
        # Check current count
        count_before = db.get_tweet_count(ACCOUNT_ID)
        print(f"\nCurrent tweet count: {count_before}")
        
        if count_before == 0:
            print("No tweets to delete.")
            return 0
        
        # Delete tweets
        print(f"\nDeleting tweets for account {ACCOUNT_ID}...")
        deleted = db.delete_tweets_for_account(ACCOUNT_ID)
        
        # Verify deletion
        count_after = db.get_tweet_count(ACCOUNT_ID)
        print(f"Tweet count after deletion: {count_after}")
        
        print(f"\n=== Cleanup Complete ===")
        print(f"Deleted {deleted} tweets")
        print(f"\nYou can now run 'python scraper.py' to re-fetch tweets with correct dates.")
        
        return 0
    except Exception as exc:
        print(f"[FAIL] Cleanup failed: {exc}", file=sys.stderr)
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
