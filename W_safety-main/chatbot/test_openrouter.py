import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_openrouter():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("❌ OPENROUTER_API_KEY not found.")
        return

    print(f"Testing OpenRouter with key: {api_key[:10]}...")
    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
            },
            json={
                "model": "google/gemini-2.0-flash-lite-preview:free",
                "messages": [
                    {"role": "user", "content": "Say 'OpenRouter is working!'"}
                ]
            },
            timeout=10
        )
        if response.status_code == 200:
            print(f"✅ Response: {response.json()['choices'][0]['message']['content']}")
        else:
            print(f"❌ Error {response.status_code}: {response.json()}")
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_openrouter()
