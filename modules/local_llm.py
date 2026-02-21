import requests


LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"
MODEL_NAME = "gpt-oss-20b"   # or gemma-2-9b


def local_llm(prompt, temperature=0.2):

    data = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": temperature
    }

    r = requests.post(LM_STUDIO_URL, json=data, timeout=60)
    r.raise_for_status()

    return r.json()["choices"][0]["message"]["content"]