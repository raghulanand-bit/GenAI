import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS


# ----------------------------------
# Step 1: Load environment variables
# ----------------------------------

load_dotenv()

MODEL = os.getenv(
    "OPENAI_EMBEDDING_MODEL",
    "text-embedding-3-small"
)


# ----------------------------------
# Step 2: Initialize embeddings
# ----------------------------------

embeddings = OpenAIEmbeddings(
    model=MODEL
)


# ----------------------------------
# Step 3: Load FAISS vector database
# ----------------------------------

vector_store_path = Path("vector_store_openai")

if not vector_store_path.exists():
    raise FileNotFoundError(
        "Vector database not found. "
        "Run build_vector_store.py first."
    )

vector_store = FAISS.load_local(
    str(vector_store_path),
    embeddings,
    allow_dangerous_deserialization=True
)


# ----------------------------------
# Step 4: Define retrieval function
# ----------------------------------

def retrieve_documents(question, top_k=5):

    results = vector_store.similarity_search_with_score(
        question,
        k=top_k,
        filter={"project_id": "hybrid_rag_v1"}
    )

    retrieved_documents = []

    for document, score in results:

        retrieved_documents.append({
            "content": document.page_content,
            "source": document.metadata.get(
                "source", "Unknown"
            ),
            "project_id": document.metadata.get(
                "project_id", "Unknown"
            ),
            "score": float(score)
        })

    return retrieved_documents


# ----------------------------------
# Step 5: Test retrieval
# ----------------------------------

if __name__ == "__main__":

    question = input("Enter your question: ")

    results = retrieve_documents(
        question,
        top_k=5
    )

    print("\nRETRIEVED DOCUMENTS")
    print("----------------------------")

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")
        print(f"Score: {result['score']}")
        print(f"Source: {result['source']}")
        print(f"Project: {result['project_id']}")
        print(f"Content:\n{result['content']}")