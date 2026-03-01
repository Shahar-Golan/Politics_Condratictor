"""Cleanup script to delete corrupted tweet data from the database."""
import sys
from db import TweetDB


def main() -> int:
    """Delete all tweets from the database."""
    print(f"\n=== Database Cleanup Script ===")
    print(f"This will delete ALL tweets from the database")
    
    # Confirm before deleting
    response = input("\nAre you sure you want to continue? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("Cleanup cancelled.")
        return 0
    
    db = TweetDB()
    try:
        db.connect()
        
        # Check current count
        with db.conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM tweets")
            count_before = cur.fetchone()[0]
        
        print(f"\nCurrent tweet count: {count_before}")
        
        if count_before == 0:
            print("No tweets to delete.")
            return 0
        
        # Delete all tweets
        print(f"\nDeleting all tweets...")
        with db.conn.cursor() as cur:
            cur.execute("DELETE FROM tweets")
            deleted = cur.rowcount
        db.conn.commit()
        print(f"[OK] Deleted {deleted} tweets")
        
        # Verify deletion
        with db.conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM tweets")
            count_after = cur.fetchone()[0]
        print(f"Tweet count after deletion: {count_after}")
        
        print(f"\n=== Cleanup Complete ===")
        print(f"You can now run 'python fetch_all_accounts.py' to re-fetch all tweets.")
        
        return 0
    except Exception as exc:
        print(f"[FAIL] Cleanup failed: {exc}", file=sys.stderr)
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
