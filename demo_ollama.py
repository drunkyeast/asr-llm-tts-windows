import requests
import json

class OllamaClinet:
    """每一个实例对应一轮对话"""


def ollama():
    url = "http://localhost:11434/api/chat"
    data = {
        # "model": "qwen3:4b-instruct",
        "model": "qwen3:0.6b",
        "messages": [
            {
                "role": "user", 
                "content": "你好，写一篇小说。 1000字"
                }
        ],
        "stream": True,
        "think": False,
        "options": {
            "temperature": 0.6,
            "num_ctx": 4096,
            }
        }
    with requests.post(url, json=data, stream=True) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if line:
                chunk = json.loads(line)
                if "message" in chunk:
                    print(chunk["message"]["content"], end="", flush=True)


if __name__ == "__main__":
    ollama()