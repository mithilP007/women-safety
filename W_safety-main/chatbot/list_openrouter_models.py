import os
import requests
from dotenv import load_dotenv

load_dotenv()

def list_openrouter_models():
    api_key = os.getenv("OPENROUTER_API_KEY")
    response = requests.get(
        url="https://openrouter.ai/api/v1/models",
        headers={"Authorization": f"Bearer {api_key}"}
    )
    if response.status_code == 200:
        models = response.json()['data']
        print("Available models on OpenRouter:")
        for m in models[:20]:  # Limit to 20 to avoid overwhelm
            print(f"- {m['id']}")
    else:
        print(f"❌ Error {response.status_code}: {response.text}")

if __name__ == "__main__":
    list_openrouter_models()
