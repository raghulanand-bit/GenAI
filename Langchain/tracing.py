import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load variables from .env file
load_dotenv()

# Read environment variables
tracing = os.getenv("LANGSMITH_TRACING")
langsmith_key = os.getenv("LANGSMITH_API_KEY")
openai_key = os.getenv("OPENAI_API_KEY")
project_name = os.getenv("LANGSMITH_PROJECT")

# Check whether keys are available
print("LangSmith API Key:", "Found" if langsmith_key else "Missing")
print("OpenAI API Key:", "Found" if openai_key else "Missing")
print("Project Name:", project_name)
print("Tracing Enabled:", tracing)

# Langchain app code

prompt = ChatPromptTemplate.from_template("Explain {topic} in one simple sentence.")
model = ChatOpenAI(model="gpt-4o-mini")
chain = prompt | model | StrOutputParser()

# This run is automatically recorded in LangSmith.
print(chain.invoke({"topic": "Pythiagorean theorem"}))