import ollama

MODEL_NAME = "hf.co/unsloth/Qwen3.5-0.8B-GGUF:Q4_K_M"

def responseTest(msg):
    response = ollama.chat(model=MODEL_NAME, messages=[{"role": "user", "content": msg}])
    return response

if __name__ == "__main__":
    returnedResp = responseTest("List the best 5 cars of 2026");
    print(returnedResp.message.content)
