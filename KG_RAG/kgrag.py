import os
import certifi

from dotenv import load_dotenv
from neo4j import GraphDatabase

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


# ==========================================
# STEP 1: LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not all([
    NEO4J_URI,
    NEO4J_USERNAME,
    NEO4J_PASSWORD,
    OPENAI_API_KEY
]):
    raise ValueError("Missing required environment variables")


# ==========================================
# STEP 2: CONNECT TO NEO4J
# ==========================================

driver = GraphDatabase.driver(
    NEO4J_URI,
    auth=(NEO4J_USERNAME, NEO4J_PASSWORD)
)

driver.verify_connectivity()

print("Connected to Neo4j successfully!")


# ==========================================
# STEP 3: INITIALIZE LLM
# ==========================================

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


# ==========================================
# STEP 4: CREATE RAG PROMPT
# ==========================================

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an agricultural knowledge assistant.

        Answer questions using ONLY the retrieved
        knowledge graph information.

        Rules:

        1. Use only the provided graph context.

        2. Do not invent agricultural schemes,
           subsidies, eligibility conditions,
           or government benefits.

        3. If the information is unavailable,
           clearly say that it was not found
           in the knowledge graph.

        4. Provide clear and concise answers.

        5. Mention relevant scheme names.

        6. Do not assume schemes are currently active.

        7. Include source information when available.
        """
    ),
    (
        "human",
        """
        Question:
        {question}

        Knowledge Graph Context:
        {context}

        Provide the answer based on the context.
        """
    )
])


# ==========================================
# STEP 5: CREATE LANGCHAIN CHAIN
# ==========================================

chain = prompt | llm


# ==========================================
# STEP 6: RETRIEVE GRAPH INFORMATION
# ==========================================

def retrieve_graph_context(question):

    query = """
    MATCH (n)-[r]-(m)

    WHERE
        toLower(n.name) CONTAINS toLower($question)
        OR
        toLower($question) CONTAINS toLower(n.name)

    RETURN
        n.name AS entity,
        labels(n) AS entity_type,
        type(r) AS relationship,
        m.name AS connected_entity,
        labels(m) AS connected_type,
        n.description AS description,
        n.source AS source

    LIMIT 20
    """

    with driver.session(database="neo4j") as session:

        result = session.run(
            query,
            question=question
        )

        records = [
            record.data()
            for record in result
        ]

    return records


# ==========================================
# STEP 7: GENERATE ANSWER
# ==========================================

def ask_kg_rag(question):

    graph_data = retrieve_graph_context(question)

    if not graph_data:
        return {
            "answer": "No relevant information found in the knowledge graph.",
            "sources": []
        }

    context = "\n".join([
        str(record)
        for record in graph_data
    ])

    response = chain.invoke({
        "question": question,
        "context": context
    })

    sources = sorted({
        record["source"]
        for record in graph_data
        if record.get("source")
    })

    return {
        "answer": response.content,
        "sources": sources
    }


# ==========================================
# STEP 8: USER INTERACTION
# ==========================================

try:

    while True:

        question = input(
            "\nAsk an agricultural question (or type exit): "
        ).strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        result = ask_kg_rag(question)

        print("\nQuestion:", question)

        print("\nAnswer:")
        print(result["answer"])

        print("\nSources:")

        for source in result["sources"]:
            print("-", source)

finally:

    driver.close()