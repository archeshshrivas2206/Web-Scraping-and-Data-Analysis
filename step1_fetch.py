import requests
from bs4 import BeautifulSoup
import os 
from datetime import datetime
from urllib.parse import urljoin   # NEW: helps build full URLs



url = input("Enter the url of the webpage to scrape: ")

response = requests.get(url)
html = response.text

os.makedirs('data/raw', exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
safe_url = url.replace("https://", "").replace("http://", "").replace("/", "_")
filename = f"data/raw/{safe_url}_{timestamp}.html"

with open(filename, "w", encoding="utf-8") as f:
    f.write(html)
print("Saved HTML to:", filename)


soup = BeautifulSoup(html,'html.parser')

print("Page Title: ",soup.title.string)

links = []
for a in soup.find_all("a", href=True):   # find all <a href="...">
    href = a["href"]

    # Convert relative URLs → absolute
    full_url = urljoin(url, href)

    # Simple filter: keep only links that look like articles
    if "news" in full_url:   # (you can refine this later)
        links.append(full_url)

# Step 6: Print results
print(f"\nFound {len(links)} article-like links:")
for link in links[:20]:  # show first 20
    print(link)


    
os.makedirs("data/articles", exist_ok=True)

# Step 6: Loop through some links (not all, maybe first 5 for now)
for i, link in enumerate(links[:5], start=1):  # first 5 links
    try:
        print(f"\nFetching article {i}: {link}")
        resp = requests.get(link, timeout=10)
        article_html = resp.text

        article_soup = BeautifulSoup(article_html, "html.parser")

        # A naive way: collect all <p> tags as article body
        paragraphs = [p.get_text() for p in article_soup.find_all("p")]
        article_text = "\n".join(paragraphs)

        # Save to file
        article_filename = f"data/articles/article_{i}.txt"
        with open(article_filename, "w", encoding="utf-8") as f:
            f.write(article_text)

        print(f"Saved {article_filename}")

    except Exception as e:
        print(f"Failed to fetch {link}: {e}")
