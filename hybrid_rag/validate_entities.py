import json
from pathlib import Path

# Load extracted entities
file_path = Path("data/structured_schemes.json")

with open(file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

schemes = data.get("schemes", [])

required_fields = [
    "name",
    "benefits",
    "eligibility",
    "officials",
    "other_details"
]

seen_names = set()
issues = []

for index, scheme in enumerate(schemes, start=1):

    name = scheme.get("name", "").strip()

    # Check scheme name
    if not name:
        issues.append(f"Scheme {index}: Missing name")

    # Check required fields
    for field in required_fields:

        if field not in scheme:
            issues.append(
                f"Scheme {index}: Missing field '{field}'"
            )

    # Check list fields
    for field in required_fields[1:]:

        if not isinstance(scheme.get(field), list):
            issues.append(
                f"Scheme {index}: '{field}' must be a list"
            )

    # Check duplicates
    if name:
        normalized_name = name.casefold()

        if normalized_name in seen_names:
            issues.append(
                f"Scheme {index}: Duplicate name '{name}'"
            )

        seen_names.add(normalized_name)

print("\nVALIDATION REPORT")
print("---------------------------")
print("Total schemes:", len(schemes))
print("Issues found:", len(issues))

if issues:

    for issue in issues:
        print("-", issue)

else:
    print("All entities passed structural validation!")