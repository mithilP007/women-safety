import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_groq():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("❌ GROQ_API_KEY not found.")
        return

    print(f"Testing Groq with key: {api_key[:10]}...")
    try:
        response = requests.post(
            url="https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "user", "content": "Say 'Groq is working!'"}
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
    test_groq()
