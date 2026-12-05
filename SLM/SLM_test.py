import ollama

MODEL_NAME = "gemma3:1b"

def ask_slm(system_prompt, ocr_text):
    response = ollama.chat(model=MODEL_NAME, messages=[
        {
            "role": system_prompt,
            "content": system_prompt
        }, {
            "role": "user", 
            "content": ocr_text
        }])
    return response

if __name__ == "__main__":
    returnedResp = responseTest("List the best 5 cars of 2026. Write only the names");
    print(returnedResp.message.content)

