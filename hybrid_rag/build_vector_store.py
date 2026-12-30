import os
from pathlib import Path

from dotenv import load_dotenv

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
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
# Step 2: Read structured Markdown
# ----------------------------------

markdown_file = Path("data/structured_schemes.md")

content = markdown_file.read_text(
    encoding="utf-8"
)

print("Markdown loaded successfully!")


# ----------------------------------
# Step 3: Create LangChain Document
# ----------------------------------

document = Document(
    page_content=content,
    metadata={
        "source": str(markdown_file),
        "project_id": "hybrid_rag_v1"
    }
)


# ----------------------------------
# Step 4: Split into chunks
# ----------------------------------

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)

chunks = text_splitter.split_documents(
    [document]
)

print(f"Total chunks created: {len(chunks)}")


# ----------------------------------
# Step 5: Generate OpenAI embeddings
# ----------------------------------

embeddings = OpenAIEmbeddings(
    model=MODEL
)

print(f"Using embedding model: {MODEL}")


# ----------------------------------
# Step 6: Create FAISS vector store
# ----------------------------------

vector_store = FAISS.from_documents(
    documents=chunks,
    embedding=embeddings
)

print("Embeddings generated successfully!")


# ----------------------------------
# Step 7: Save vector database
# ----------------------------------

output_dir = "vector_store_openai"

vector_store.save_local(output_dir)

print("Vector database created successfully!")
print(f"Saved to: {output_dir}")