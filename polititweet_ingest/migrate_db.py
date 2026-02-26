"""Migration script to update database schema to the new simplified structure."""
import sys
from db import TweetDB


def main() -> int:
    """Drop and recreate the tweets table with the new simplified schema."""
    print(f"\n=== Database Migration Script ===")
    print(f"This will DROP the tweets table and recreate it with the new structure.")
    print(f"All existing data will be lost!")
    
    # Confirm before proceeding
    response = input("\nAre you sure you want to continue? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("Migration cancelled.")
        return 0
    
    db = TweetDB()
    try:
        db.connect()
        
        print(f"\nDropping old tweets table...")
        with db.conn.cursor() as cur:
            cur.execute("DROP TABLE IF EXISTS tweets CASCADE;")
        db.conn.commit()
        print("[OK] Old table dropped")
        
        print(f"\nCreating new tweets table with simplified schema...")
        db.create_tables()
        print("[OK] New table created")
        
        print(f"\n=== Migration Complete ===")
        print(f"The database schema has been updated.")
        print(f"\nYou can now run 'python scraper.py' to insert tweets with the new structure.")
        
        return 0
    except Exception as exc:
        print(f"[FAIL] Migration failed: {exc}", file=sys.stderr)
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
