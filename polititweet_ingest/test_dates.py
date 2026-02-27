"""Quick test to debug date parsing."""
from scraper import PolititweetScraper
from db import TweetDB

db = TweetDB()
db.create_tables()

scraper = PolititweetScraper(account_id=939091, db=db)
html = scraper.fetch_page(1)
if html:
    tweets = scraper.extract_tweets_from_html(html, limit=2)
    print(f"\n=== Extracted {len(tweets)} tweets ===")
    for tweet in tweets:
        print(f"\nTweet ID: {tweet['id']}")
        print(f"Created at: '{tweet['created_at']}'")
        print(f"Text: {tweet['text'][:50]}...")
    
    print(f"\n=== Inserting into DB ===")
    db.insert_tweets_batch(tweets)

db.close()
