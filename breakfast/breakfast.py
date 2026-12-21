import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load environment variables
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OPENAI_API_KEY not found")

# Initialize ChatOpenAI
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7
)

# Create a specific prompt
# prompt = """
# Suggest exactly 5 healthy breakfast ideas.

# Requirements:
# 1. Number the ideas from 1 to 5.
# 2. Write one breakfast idea per line.
# 3. Do not include any introduction.
# 4. Do not include explanations or conclusions.
# 5. Ensure the ideas are diverse and nutritious.
# 6. Give calories estimate for each idea in parentheses at the end of the line.
# 7. Keep only Indian cuisine breakfast ideas.
# """

## Prompt template for breakfast ideas
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a nutrition assistant.

        Suggest exactly 5 healthy breakfast ideas.

        Format:
        1. Number the ideas from 1 to 5.
        2. Write one breakfast idea per line.
        3. Do not include any introduction.
        4. Do not include explanations or conclusions.
        5. Ensure the ideas are diverse and nutritious.
        6. Give calories estimate for each idea in parentheses at the end of the line.
        7. Keep only Indian cuisine breakfast ideas.
        """
    ),
    (
        "human",
        "Suggest healthy breakfast ideas."
    )
])



#  Initialize output parser
output_parser = StrOutputParser()


# Create Chain
chain = prompt | llm | output_parser


#  Invoke Chain
response = chain.invoke({})


# Step 7: Print response
print(response)

# # Invoke the model
# response = llm.invoke(prompt)

# # Print only the response text
# print(response.content)