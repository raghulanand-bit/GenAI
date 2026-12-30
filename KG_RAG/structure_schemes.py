import json
import re

# Step 1: Load cleaned data
with open("cleaned_schemes.json", "r", encoding="utf-8") as file:
    data = json.load(file)

text = data["content"]

# Step 2: Split text into lines
lines = text.splitlines()

# Step 3: Define possible section patterns
section_pattern = re.compile(
    r"^(?:\d+[\.\)]\s+|[IVX]+[\.\)]\s+)",
    re.IGNORECASE
)

records = []

current_section = "General Information"
current_content = []

record_id = 1

# Step 4: Function to save a record
def save_record():
    global record_id

    if not current_content:
        return

    records.append({
        "record_id": record_id,
        "section": current_section,
        "content": "\n".join(current_content),
        "source": data["source"]
    })

    record_id += 1


# Step 5: Process each line
for line in lines:

    line = line.strip()

    if not line:
        continue

    # Detect numbered headings
    if section_pattern.match(line):

        save_record()

        current_section = line
        current_content = []

    else:
        current_content.append(line)

# Save final record
save_record()

# Step 6: Write structured JSON
with open("structured_schemes.json", "w", encoding="utf-8") as file:
    json.dump(records, file, indent=4, ensure_ascii=False)

print("Structuring completed!")
print("Total records created:", len(records))
print("Saved: structured_schemes.json")