import streamlit as st
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

# Page configuration
st.set_page_config(
    page_title="Qwen Chatbot",
    page_icon="🤖",
    layout="wide"
)

# Load model once
@st.cache_resource
def load_model():

    model_path = "./models/qwen"

    tokenizer = AutoTokenizer.from_pretrained(model_path)

    model = AutoModelForCausalLM.from_pretrained(
        model_path,
        torch_dtype=torch.float32,
        low_cpu_mem_usage=True
    )

    device = "cuda" if torch.cuda.is_available() else "cpu"

    model = model.to(device)

    return tokenizer, model, device


tokenizer, model, device = load_model()

st.title("🤖 Qwen Chatbot")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User input
if prompt := st.chat_input("Ask a question..."):

    # Display user question
    st.chat_message("user").markdown(prompt)

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    # Build conversation history
    messages = []

    for msg in st.session_state.messages:
        messages.append(
            {
                "role": msg["role"],
                "content": msg["content"]
            }
        )

    inputs = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        tokenize=True,
        return_tensors="pt",
        return_dict=True
    )

    inputs = {
        k: v.to(device)
        for k, v in inputs.items()
    }

    with st.spinner("Thinking..."):

        with torch.no_grad():

            outputs = model.generate(
                **inputs,
                max_new_tokens=200,
                temperature=0.7,
                do_sample=True
            )

        answer = tokenizer.decode(
            outputs[0][inputs["input_ids"].shape[-1]:],
            skip_special_tokens=True
        )

    # Display assistant response
    with st.chat_message("assistant"):
        st.markdown(answer)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    ) 