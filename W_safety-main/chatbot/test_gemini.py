import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

def test_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ GOOGLE_API_KEY not found in .env")
        return

    print(f"Testing Gemini API with key: {api_key[:10]}...")
    try:
        client = genai.Client(api_key=api_key)
        print("Available models:")
        for model in client.models.list():
            print(f"Model: {model.name}")
    except Exception as e:
        print(f"❌ Gemini API Error: {e}")

if __name__ == "__main__":
    test_gemini()
