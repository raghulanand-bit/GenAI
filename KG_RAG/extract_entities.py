import json
import os
import time
from typing import List

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


# ==========================================
# STEP 1: LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY is missing from .env")


# ==========================================
# STEP 2: DEFINE DYNAMIC ENTITY STRUCTURE
# ==========================================

class Entity(BaseModel):

    name: str = Field(
        description="Name of the entity extracted from the source text"
    )

    type: str = Field(
        description="Entity category dynamically identified by the LLM"
    )

    description: str = Field(
        description="Short factual description based only on the source text"
    )


# ==========================================
# STEP 3: DEFINE DYNAMIC RELATIONSHIPS
# ==========================================

class Relationship(BaseModel):

    source: str = Field(
        description="Name of the source entity"
    )

    target: str = Field(
        description="Name of the target entity"
    )

    type: str = Field(
        description="Relationship type dynamically identified by the LLM"
    )

    description: str = Field(
        description="Explanation of the relationship based on the source text"
    )


# ==========================================
# STEP 4: DEFINE KNOWLEDGE GRAPH STRUCTURE
# ==========================================

class KnowledgeGraph(BaseModel):

    entities: List[Entity] = Field(
        description="List of extracted entities"
    )

    relationships: List[Relationship] = Field(
        description="List of relationships between extracted entities"
    )


# ==========================================
# STEP 5: INITIALIZE LLM
# ==========================================

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)

structured_llm = llm.with_structured_output(KnowledgeGraph)


# ==========================================
# STEP 6: CREATE EXTRACTION PROMPT
# ==========================================

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert Knowledge Graph Engineer.

        Your task is to extract entities and relationships
        from agricultural scheme information.

        ENTITY EXTRACTION RULES:

        1. Identify meaningful entities in the provided text.

        2. Dynamically determine the most appropriate
           entity type for each entity.

        3. Do not restrict yourself to predefined entity types.

        4. Provide a short description for every entity.

        5. Use only information explicitly present in the text.

        RELATIONSHIP EXTRACTION RULES:

        6. Identify meaningful relationships between entities.

        7. Dynamically determine relationship types.

        8. Use uppercase relationship names with underscores.

           Examples:
           PROVIDES
           HAS_ELIGIBILITY
           IMPLEMENTED_IN
           MANAGED_BY
           APPLIES_TO_CROP
           OFFERS_SUBSIDY

        9. Provide a short factual description
           explaining every relationship.

        DATA QUALITY RULES:

        10. Do not invent entities or relationships.

        11. Use consistent entity names and entity types.

        12. Every relationship source and target must
            exactly match an entity name in the output.

        13. Ignore website navigation and irrelevant content.

        14. Do not create duplicate entities within a record.

        15. Preserve important numerical information
            such as subsidy percentages and amounts.

        16. Do not assume that an agricultural scheme
            is currently active.

        Return the extracted knowledge graph
        using the required structured output format.
        """
    ),
    (
        "human",
        """
        Extract a knowledge graph from the following
        agricultural scheme information.

        {text}
        """
    )
])


# ==========================================
# STEP 7: CREATE LANGCHAIN PIPELINE
# ==========================================

chain = prompt | structured_llm


# ==========================================
# STEP 8: LOAD STRUCTURED SCHEME RECORDS
# ==========================================

with open(
    "structured_schemes.json",
    "r",
    encoding="utf-8"
) as file:

    records = json.load(file)


# ==========================================
# STEP 9: EXTRACT ENTITIES AND RELATIONSHIPS
# ==========================================

all_graphs = []

for record in records:

    record_id = record["record_id"]

    section = record.get("section", "")

    content = record.get("content", "")

    source = record.get("source", "")

    if not content.strip():
        continue

    print(f"\nProcessing Record: {record_id}")

    text = f"""
    Section: {section}

    Content:
    {content}
    """

    try:

        # Invoke LLM
        result = chain.invoke({
            "text": text
        })

        # Convert Pydantic objects to dictionaries
        entities = [
            entity.model_dump()
            for entity in result.entities
        ]

        relationships = [
            relationship.model_dump()
            for relationship in result.relationships
        ]

        # Validate relationship endpoints
        entity_names = {
            entity["name"]
            for entity in entities
        }

        valid_relationships = [
            relationship
            for relationship in relationships
            if relationship["source"] in entity_names
            and relationship["target"] in entity_names
        ]

        # Store extracted graph
        graph_record = {
            "record_id": record_id,
            "section": section,
            "source": source,
            "entities": entities,
            "relationships": valid_relationships
        }

        all_graphs.append(graph_record)

        print("Entities Extracted:", len(entities))

        print(
            "Relationships Extracted:",
            len(valid_relationships)
        )

        # Save after every successful record
        with open(
            "knowledge_graph.json",
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                all_graphs,
                file,
                indent=4,
                ensure_ascii=False
            )

        # Small pause between requests
        time.sleep(1)

    except Exception as e:

        print(
            f"Error processing record {record_id}: {e}"
        )

        continue


# ==========================================
# STEP 10: DISPLAY FINAL SUMMARY
# ==========================================

total_entities = sum(
    len(graph["entities"])
    for graph in all_graphs
)

total_relationships = sum(
    len(graph["relationships"])
    for graph in all_graphs
)

print("\n=================================")
print("KNOWLEDGE GRAPH EXTRACTION SUMMARY")
print("=================================")

print("Records Processed:", len(all_graphs))

print("Total Entities:", total_entities)

print("Total Relationships:", total_relationships)

print("Output File: knowledge_graph.json")

print("=================================")