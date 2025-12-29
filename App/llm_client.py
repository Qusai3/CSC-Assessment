import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3:latest"

def llm_call(prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 800,
            "top_p": 0.9,
        },
    }

    r = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=(10, 600)  # connect timeout, read timeout
    )
    r.raise_for_status()
    return r.json().get("response", "").strip()
