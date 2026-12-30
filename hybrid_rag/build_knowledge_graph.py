import os
import json
import certifi

from pathlib import Path
from dotenv import load_dotenv
from neo4j import GraphDatabase


# ----------------------------------
# Step 1: Configuration
# ----------------------------------

load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()

URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")
DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")

# Unique identifier for this project
PROJECT_ID = "hybrid_rag_v1"

if not all([URI, USERNAME, PASSWORD]):
    raise ValueError("Missing Neo4j credentials in .env")


# ----------------------------------
# Step 2: Load structured JSON
# ----------------------------------

json_file = Path("data/structured_schemes.json")

with open(json_file, "r", encoding="utf-8") as file:
    data = json.load(file)

schemes = data.get("schemes", [])

print(f"Total schemes found: {len(schemes)}")
print(f"Project ID: {PROJECT_ID}")


# ----------------------------------
# Step 3: Define Cypher queries
# ----------------------------------

CREATE_SCHEME = """
MERGE (s:Scheme {
    name: $name,
    project_id: $project_id
})
RETURN s
"""

CREATE_BENEFIT = """
MATCH (s:Scheme {
    name: $scheme_name,
    project_id: $project_id
})

MERGE (b:Benefit {
    description: $description,
    project_id: $project_id
})

MERGE (s)-[:PROVIDES_BENEFIT]->(b)
"""

CREATE_ELIGIBILITY = """
MATCH (s:Scheme {
    name: $scheme_name,
    project_id: $project_id
})

MERGE (e:Eligibility {
    description: $description,
    project_id: $project_id
})

MERGE (s)-[:HAS_ELIGIBILITY]->(e)
"""

CREATE_OFFICIAL = """
MATCH (s:Scheme {
    name: $scheme_name,
    project_id: $project_id
})

MERGE (o:Official {
    name: $official_name,
    project_id: $project_id
})

MERGE (s)-[:CONTACT_OFFICER]->(o)
"""


# ----------------------------------
# Step 4: Connect and import
# ----------------------------------

with GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
) as driver:

    driver.verify_connectivity()

    print("Connected to Neo4j!")

    for scheme in schemes:

        scheme_name = scheme.get("name", "").strip()

        if not scheme_name:
            continue

        # Create scheme node
        driver.execute_query(
            CREATE_SCHEME,
            name=scheme_name,
            project_id=PROJECT_ID,
            database_=DATABASE
        )

        # Create benefit nodes
        for benefit in scheme.get("benefits", []):

            if not isinstance(benefit, str) or not benefit.strip():
                continue

            driver.execute_query(
                CREATE_BENEFIT,
                scheme_name=scheme_name,
                description=benefit.strip(),
                project_id=PROJECT_ID,
                database_=DATABASE
            )

        # Create eligibility nodes
        for eligibility in scheme.get("eligibility", []):

            if not isinstance(eligibility, str) or not eligibility.strip():
                continue

            driver.execute_query(
                CREATE_ELIGIBILITY,
                scheme_name=scheme_name,
                description=eligibility.strip(),
                project_id=PROJECT_ID,
                database_=DATABASE
            )

        # Create official nodes
        for official in scheme.get("officials", []):

            if not isinstance(official, str) or not official.strip():
                continue

            driver.execute_query(
                CREATE_OFFICIAL,
                scheme_name=scheme_name,
                official_name=official.strip(),
                project_id=PROJECT_ID,
                database_=DATABASE
            )

        print(f"Imported: {scheme_name}")

print("\nHybrid RAG Knowledge Graph imported successfully!")