"""Report script to display statistics about tweets by author."""
import sys
from db import TweetDB


def generate_report() -> int:
    """Generate and display statistics report for all authors in the database."""
    db = TweetDB()
    try:
        db.connect()
        
        print(f"\n{'='*80}")
        print(f"POLITITWEET DATABASE REPORT")
        print(f"{'='*80}\n")
        
        # Query to get statistics grouped by author
        with db.conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    author_name,
                    author_screen_name,
                    COUNT(*) as total_tweets,
                    MIN(created_at) as oldest_tweet,
                    MAX(created_at) as newest_tweet,
                    SUM(text_len) as total_text_length
                FROM tweets
                GROUP BY author_name, author_screen_name
                ORDER BY total_tweets DESC
            """)
            
            results = cur.fetchall()
        
        if not results:
            print("No data found in the database.")
            return 0
        
        # Print header
        print(f"{'Author':<30} {'Handle':<20} {'Tweets':>8} {'Date Range':<40} {'Total Text Len':>15}")
        print(f"{'-'*30} {'-'*20} {'-'*8} {'-'*40} {'-'*15}")
        
        # Print each author's statistics
        for row in results:
            author_name = row[0] or "Unknown"
            screen_name = f"@{row[1]}" if row[1] else "N/A"
            total_tweets = row[2]
            oldest = row[3].strftime("%Y-%m-%d") if row[3] else "N/A"
            newest = row[4].strftime("%Y-%m-%d") if row[4] else "N/A"
            date_range = f"{oldest} to {newest}"
            total_text = row[5] or 0
            
            print(f"{author_name:<30} {screen_name:<20} {total_tweets:>8} {date_range:<40} {total_text:>15,}")
        
        # Print summary
        print(f"\n{'-'*80}")
        total_authors = len(results)
        total_all_tweets = sum(row[2] for row in results)
        total_all_text = sum(row[5] or 0 for row in results)
        
        print(f"Total Authors: {total_authors}")
        print(f"Total Tweets: {total_all_tweets:,}")
        print(f"Total Text Length: {total_all_text:,} characters")
        print(f"{'='*80}\n")
        
        return 0
    except Exception as exc:
        print(f"[FAIL] Report generation failed: {exc}", file=sys.stderr)
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(generate_report())
