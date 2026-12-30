import requests
from bs4 import BeautifulSoup

# Step 1: Website URL
url = "https://www.bbc.com/news"

# Step 2: Send HTTP request
response = requests.get(url, timeout=10)

# Step 3: Check if request succeeded
response.raise_for_status()

# Step 4: Parse HTML using BeautifulSoup
soup = BeautifulSoup(response.text, "html.parser")

# Step 5: Find headline elements
headlines = soup.find_all("h2")

# Step 6: Print the first 5 headlines
print("\nBBC News - Top 5 Headlines\n")

count = 0

for headline in headlines:
    title = headline.get_text(strip=True)

    if title:
        count += 1
        print(f"{count}. {title}")

    if count == 5:
        break