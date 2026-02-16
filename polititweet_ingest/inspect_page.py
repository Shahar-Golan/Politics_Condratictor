import requests
import json
from bs4 import BeautifulSoup

url = "https://polititweet.org/tweets"
params = {"account": 30354991}

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
})

resp = session.get(url, params=params, timeout=15)
html = resp.text

# Save for inspection
with open("page_sample.html", "w", encoding="utf-8") as f:
    f.write(html)

print(f"HTML saved to page_sample.html ({len(html)} bytes)")

# Analyze structure
soup = BeautifulSoup(html, "html.parser")

# Look for various tweet containers
print("\nSearching for tweet data...")

# Check for script tags with JSON
for i, script in enumerate(soup.find_all("script")):
    if script.string:
        if "tweet" in script.string.lower() or "status" in script.string.lower():
            print(f"  Script {i}: {script.string[:100]}...")
            if len(script.string) < 1000:
                print(f"    Full: {script.string}")

# Check for data attributes
divs_with_data = soup.find_all("div", attrs={"data-tweet": True})
print(f"\nDivs with data-tweet: {len(divs_with_data)}")

# Look for tweet class
tweets_by_class = soup.find_all(class_="tweet")
print(f"Elements with class 'tweet': {len(tweets_by_class)}")

# Look for status class
statuses_by_class = soup.find_all(class_="status")
print(f"Elements with class 'status': {len(statuses_by_class)}")

# Try to find any class names that might contain tweets
all_divs = soup.find_all("div", limit=100)
class_names = set()
for div in all_divs:
    if div.get("class"):
        class_names.update(div.get("class"))

print(f"\nCommon class names (first 20): {sorted(list(class_names))[:20]}")

# Look for main content area
main_content = soup.find("main") or soup.find("div", class_="main") or soup.find("div", class_="container")
if main_content:
    print(f"\nFound main content area: {main_content.name} {main_content.get('class')}")
    # Find all article/item level elements
    articles = main_content.find_all("article")
    print(f"  Articles: {len(articles)}")
    
    if articles:
        print(f"\n  First article preview: {str(articles[0])[:200]}...")
