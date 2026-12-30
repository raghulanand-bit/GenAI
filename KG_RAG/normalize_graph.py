import json
import re


# ==========================================
# STEP 1: LOAD EXTRACTED KNOWLEDGE GRAPH
# ==========================================

with open(
    "knowledge_graph.json",
    "r",
    encoding="utf-8"
) as file:

    graphs = json.load(file)


# ==========================================
# STEP 2: DEFINE ENTITY TYPE MAPPINGS
# ==========================================

entity_type_mapping = {

    "FarmerCategory": "Beneficiary",
    "FarmerType": "Beneficiary",
    "FarmerGroup": "Beneficiary",

    "FinancialBenefit": "Benefit",
    "Subsidy": "Benefit",
    "Incentive": "Benefit",

    "AgriculturalInput": "Input",
    "Seed": "Input",
    "Fertilizer": "Input",

    "GovernmentScheme": "Scheme",
    "AgriculturalScheme": "Scheme",

    "GovernmentDepartment": "Department",
    "AgriculturalDepartment": "Department"
}


# ==========================================
# STEP 3: DEFINE RELATIONSHIP MAPPINGS
# ==========================================

relationship_mapping = {

    "OFFERS": "PROVIDES",
    "GIVES": "PROVIDES",
    "OFFERS_BENEFIT": "PROVIDES",

    "ELIGIBLE_FOR": "HAS_ELIGIBILITY",
    "HAS_BENEFICIARY": "HAS_ELIGIBILITY",

    "OPERATES_IN": "IMPLEMENTED_IN",
    "AVAILABLE_IN": "IMPLEMENTED_IN",

    "ADMINISTERED_BY": "MANAGED_BY",
    "IMPLEMENTED_BY": "MANAGED_BY"
}


# ==========================================
# STEP 4: NORMALIZATION FUNCTIONS
# ==========================================

def normalize_entity_type(entity_type):

    entity_type = entity_type.strip()

    return entity_type_mapping.get(
        entity_type,
        entity_type
    )


def normalize_relationship_type(relationship_type):

    relationship_type = relationship_type.strip().upper()

    relationship_type = re.sub(
        r"[^A-Z0-9]+",
        "_",
        relationship_type
    ).strip("_")

    return relationship_mapping.get(
        relationship_type,
        relationship_type
    )


# ==========================================
# STEP 5: NORMALIZE ALL GRAPH RECORDS
# ==========================================

normalized_graphs = []

for graph in graphs:

    entities = []

    relationships = []

    # Normalize entities
    for entity in graph["entities"]:

        entity["type"] = normalize_entity_type(
            entity["type"]
        )

        entities.append(entity)

    # Normalize relationships
    for relationship in graph["relationships"]:

        relationship["type"] = normalize_relationship_type(
            relationship["type"]
        )

        relationships.append(relationship)

    normalized_graphs.append({

        "record_id": graph["record_id"],

        "section": graph.get("section", ""),

        "source": graph["source"],

        "entities": entities,

        "relationships": relationships

    })


# ==========================================
# STEP 6: SAVE NORMALIZED GRAPH
# ==========================================

with open(
    "normalized_graph.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        normalized_graphs,
        file,
        indent=4,
        ensure_ascii=False
    )


# ==========================================
# STEP 7: DISPLAY SUMMARY
# ==========================================

entity_types = set()

relationship_types = set()

for graph in normalized_graphs:

    for entity in graph["entities"]:
        entity_types.add(entity["type"])

    for relationship in graph["relationships"]:
        relationship_types.add(
            relationship["type"]
        )


print("\nNormalization completed!")

print("\nUnique Entity Types:")

for entity_type in sorted(entity_types):
    print("-", entity_type)

print("\nUnique Relationship Types:")

for relationship_type in sorted(relationship_types):
    print("-", relationship_type)

print("\nSaved: normalized_graph.json")