import os
import certifi
from dotenv import load_dotenv
from neo4j import GraphDatabase


# Step 1: Load environment variables
load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()

# Step 2: Read Neo4j credentials
URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")


# Step 3: Validate configuration
if not all([URI, USERNAME, PASSWORD]):
    raise ValueError(
        "Missing Neo4j credentials in .env file"
    )

# Step 4: Connect to Neo4j
try:
    with GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD)
    ) as driver:

        # Verify database connectivity
        driver.verify_connectivity()

        print("Successfully connected to Neo4j!")

        # Execute a simple Cypher query
        records, summary, keys = driver.execute_query(
            "RETURN 'Hello from Neo4j!' AS message",
            database_="neo4j"
        )

        for record in records:
            print(record["message"])

except Exception as error:
    print("Neo4j connection failed!")
    print("Error:", error)