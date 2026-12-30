import requests
import json
from bs4 import BeautifulSoup

# Step 1: Website URL
url = "https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html"

# Step 2: Download webpage
response = requests.get(url, timeout=30)
response.raise_for_status()

print("Website connected successfully!")

# Step 3: Parse HTML
soup = BeautifulSoup(response.content, "lxml")

# Step 4: Remove unwanted elements
for element in soup(["script", "style", "noscript"]):
    element.decompose()

# Step 5: Extract all visible text
text = soup.get_text(separator="\n", strip=True)

# Step 6: Create structured JSON
data = {
    "title": soup.title.get_text(strip=True) if soup.title else "Agricultural Schemes",
    "source": url,
    "content": text
}

# Step 7: Save JSON
with open("schemes.json", "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4, ensure_ascii=False)

# Step 8: Save TXT
with open("schemes.txt", "w", encoding="utf-8") as file:
    file.write(text)

print("Extraction completed successfully!")
print("Total characters extracted:", len(text))
print("Files created: schemes.json, schemes.txt")