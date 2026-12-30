import requests
from bs4 import BeautifulSoup
from pathlib import Path
import re


# Step 1: Website URL
url = "https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html"

# Step 2: Download the webpage
response = requests.get(url, timeout=30)

# Step 3: Check whether the request succeeded
response.raise_for_status()

print("Status Code:", response.status_code)

# Step 4: Parse HTML using lxml
soup = BeautifulSoup(response.content, "lxml")

# Step 4.1 Remove unwanted HTML elements
for tag in soup(["script", "style", "noscript"]):
    tag.decompose()

title = soup.title.get_text(strip=True) if soup.title else "TNAU Agricultural Schemes"

# Step 5: Extract webpage title
print("\nPage Title:")
print(soup.title.get_text(strip=True) if soup.title else "No title found")

# Step 6: Extract readable text
text = soup.get_text(separator="\n", strip=True)

# Step 7: Print first 2000 characters
print("\nExtracted Content:\n")
print(text[:2000])


# Extract clean text
text = soup.get_text(separator="\n", strip=True)

# Remove excessive blank lines
text = re.sub(r"\n{3,}", "\n\n", text)

# Create Markdown content
markdown_content = f"""# {title}

Source: {url}

## Agricultural Schemes

{text}
"""

# Create data folder if it doesn't exist
output_dir = Path("data")
output_dir.mkdir(exist_ok=True)

# Save Markdown file
output_file = output_dir / "schemes.md"
output_file.write_text(markdown_content, encoding="utf-8")

print(f"Markdown file created successfully: {output_file}")
print(f"Total characters: {len(markdown_content)}")