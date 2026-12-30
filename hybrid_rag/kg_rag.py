import os
import json
import certifi

from dotenv import load_dotenv
from neo4j import GraphDatabase
from openai import OpenAI


# ----------------------------------
# Step 1: Load configuration
# ----------------------------------

load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()

URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")
DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")

PROJECT_ID = "hybrid_rag_v1"

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


# ----------------------------------
# Step 2: Extract scheme names
# ----------------------------------

def extract_scheme_names(question):

    prompt = """
You extract agricultural scheme names
from user questions.

Return valid JSON only.

Format:
{
    "schemes": ["scheme name"]
}

If no specific scheme is mentioned,
return:
{
    "schemes": []
}

Do not invent scheme names.
"""

    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": question}
        ]
    )

    result = json.loads(
        response.choices[0].message.content
    )

    return result.get("schemes", [])


# ----------------------------------
# Step 3: Retrieve graph information
# ----------------------------------

def retrieve_graph(question):

    scheme_names = extract_scheme_names(question)

    if not scheme_names:
        print("No specific scheme identified.")
        return []

    query = """
    MATCH (s:Scheme {project_id: $project_id})
          -[r]->(n)

    WHERE any(
        name IN $scheme_names
        WHERE toLower(s.name) CONTAINS toLower(name)
    )

    RETURN
        s.name AS scheme,
        type(r) AS relationship,
        labels(n) AS entity_type,
        coalesce(n.description, n.name) AS entity

    LIMIT 50
    """

    with GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD)
    ) as driver:

        records, _, _ = driver.execute_query(
            query,
            project_id=PROJECT_ID,
            scheme_names=scheme_names,
            database_=DATABASE
        )

        results = [
            record.data()
            for record in records
        ]

    return results


# ----------------------------------
# Step 4: Test KG retrieval
# ----------------------------------

if __name__ == "__main__":

    question = input("Enter your question: ")

    results = retrieve_graph(question)

    print("\nKNOWLEDGE GRAPH RESULTS")
    print("-----------------------------")

    if not results:
        print("No graph relationships found.")

    for result in results:

        print(f"\nScheme: {result['scheme']}")
        print(f"Relationship: {result['relationship']}")
        print(f"Entity Type: {result['entity_type']}")
        print(f"Entity: {result['entity']}")