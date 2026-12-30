import json
import os
import re
import certifi

from dotenv import load_dotenv
from neo4j import GraphDatabase


# ==========================================
# STEP 1: LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()

URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")

if not all([URI, USERNAME, PASSWORD]):
    raise ValueError("Missing Neo4j credentials in .env")


# ==========================================
# STEP 2: LOAD NORMALIZED GRAPH JSON
# ==========================================

with open(
    "normalized_graph.json",
    "r",
    encoding="utf-8"
) as file:
    graphs = json.load(file)


# ==========================================
# STEP 3: NORMALIZE NEO4J LABELS
# ==========================================

def safe_identifier(value):
    value = re.sub(r"[^A-Za-z0-9_]", "_", value)
    value = re.sub(r"_+", "_", value).strip("_")

    if not value:
        return "Unknown"

    if value[0].isdigit():
        value = "_" + value

    return value


# ==========================================
# STEP 4: CREATE ENTITY NODE
# ==========================================

def create_entity(tx, entity, source):

    label = safe_identifier(entity["type"])

    query = f"""
    MERGE (n:`{label}` {{name: $name}})
    SET n.description = $description,
        n.source = $source
    """

    tx.run(
        query,
        name=entity["name"],
        description=entity.get("description", ""),
        source=source
    ).consume()


# ==========================================
# STEP 5: CREATE RELATIONSHIP
# ==========================================

def create_relationship(tx, relationship):

    rel_type = safe_identifier(
        relationship["type"]
    )

    query = f"""
    MATCH (a {{name: $source}})
    MATCH (b {{name: $target}})
    MERGE (a)-[r:`{rel_type}`]->(b)
    SET r.description = $description
    """

    tx.run(
        query,
        source=relationship["source"],
        target=relationship["target"],
        description=relationship.get("description", "")
    ).consume()


# ==========================================
# STEP 6: CONNECT TO NEO4J
# ==========================================

with GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
) as driver:

    driver.verify_connectivity()

    print("Connected to Neo4j!")

    # ======================================
    # STEP 7: LOAD GRAPH RECORDS
    # ======================================

    with driver.session(database="neo4j") as session:

        for graph in graphs:

            print(
                f"Processing Record: {graph['record_id']}"
            )

            source = graph["source"]

            # Create entities
            for entity in graph["entities"]:

                session.execute_write(
                    create_entity,
                    entity,
                    source
                )

            # Create relationships
            for relationship in graph["relationships"]:

                session.execute_write(
                    create_relationship,
                    relationship
                )


print("\nKnowledge Graph Loaded Successfully!")