import requests
from bs4 import BeautifulSoup

# Try different URL patterns
urls_to_test = [
    "https://polititweet.org",
    "https://polititweet.org/",
    "https://polititweet.org/tweets",
    "https://polititweet.org/tweets?account=30354991",
    "https://polititweet.org/tweets/30354991",
]

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
})

for url in urls_to_test:
    try:
        resp = session.get(url, timeout=10, allow_redirects=True)
        print(f"\n{url}")
        print(f"  Status: {resp.status_code}")
        print(f"  Final URL: {resp.url}")
        print(f"  Content length: {len(resp.content)} bytes")
        
        # Try to find tweet-related content
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.content, "html.parser")
            scripts = soup.find_all("script")
            print(f"  Script tags: {len(scripts)}")
            
            # Show first 500 chars
            text_preview = resp.text[:500]
            print(f"  Preview: {text_preview[:100]}...")
    except Exception as exc:
        print(f"\n{url}")
        print(f"  Error: {exc}")
