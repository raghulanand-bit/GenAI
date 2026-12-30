import json
import re

# Step 1: Read scraped JSON
with open("schemes.json", "r", encoding="utf-8") as file:
    data = json.load(file)

# Step 2: Get raw text
raw_text = data["content"]

# Step 3: Split into lines
lines = raw_text.splitlines()

cleaned_lines = []

previous_line = None

# Step 4: Clean each line
for line in lines:

    # Remove extra spaces
    line = re.sub(r"\s+", " ", line).strip()

    # Skip empty lines
    if not line:
        continue

    # Skip consecutive duplicate lines
    if line == previous_line:
        continue

    cleaned_lines.append(line)

    previous_line = line

# Step 5: Join cleaned lines
cleaned_text = "\n".join(cleaned_lines)

# Step 6: Create cleaned JSON
cleaned_data = {
    "title": data["title"],
    "source": data["source"],
    "content": cleaned_text
}

# Step 7: Save cleaned JSON
with open("cleaned_schemes.json", "w", encoding="utf-8") as file:
    json.dump(cleaned_data, file, indent=4, ensure_ascii=False)

print("Data cleaning completed!")
print("Original characters:", len(raw_text))
print("Cleaned characters:", len(cleaned_text))
print("Saved: cleaned_schemes.json")