
import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("HF_TOKEN")

if not token:
    raise ValueError("HF_TOKEN not found in .env")

url = "https://router.huggingface.co/v1/models"

headers = {
    "Authorization": f"Bearer {token}"
}

response = requests.get(url, headers=headers, timeout=30)
response.raise_for_status()

models = response.json().get("data", [])

selected = [
    "Qwen/Qwen3-30B-A3B-Instruct-2507",
    "nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16",
    "deepseek-ai/DeepSeek-V3.2-Exp"
]

print("\n========== MODEL DETAILS ==========\n")

for model in models:
    if model.get("id") in selected:
        print(json.dumps(model, indent=2))
        print("\n" + "=" * 50 + "\n")
