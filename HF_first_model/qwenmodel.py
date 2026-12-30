
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_path = "./models/qwen"

print("Loading tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(model_path)

print("Loading Qwen model...")

model = AutoModelForCausalLM.from_pretrained(
    model_path,
    torch_dtype=torch.float32,
    low_cpu_mem_usage=True
)

print("Qwen loaded successfully!")

while True:
    question = input("\nYou: ")

    if question.lower() in ["exit", "quit"]:
        break

    messages = [
        {"role": "user", "content": question}
    ]

    # inputs = tokenizer.apply_chat_template(
    #     messages,
    #     add_generation_prompt=True,
    #     return_tensors="pt"
    # )

    inputs = tokenizer.apply_chat_template(
    messages,
    add_generation_prompt=True,
    tokenize=True,
    return_tensors="pt",
    return_dict=True
)

    # with torch.no_grad():
    #     outputs = model.generate(
    #         inputs,
    #         max_new_tokens=100,
    #         do_sample=True,
    #         temperature=0.7
    #     )

    with torch.no_grad():
         outputs = model.generate(
            **inputs,
            max_new_tokens=100,
            do_sample=True,
            temperature=0.7
    )

    answer = tokenizer.decode(
        #outputs[0][inputs.shape[-1]:],
        outputs[0][inputs["input_ids"].shape[-1]:],
        skip_special_tokens=True
    )

    print("\nQwen:", answer)