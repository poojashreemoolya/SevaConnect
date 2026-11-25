
import os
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

response = requests.get(
    url,
    headers=headers,
    timeout=30
)

response.raise_for_status()

models = response.json().get("data", [])

keywords = ["deepseek", "nemotron", "nvidia", "qwen"]

print("\nAvailable model candidates:\n")

for model in models:
    model_id = model.get("id", "")

    if any(word in model_id.lower() for word in keywords):
        print(model_id)

print("\nModel listing completed!")
