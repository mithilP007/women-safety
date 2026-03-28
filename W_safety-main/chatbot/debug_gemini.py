import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def debug_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ GOOGLE_API_KEY not found.")
        return

    print(f"Testing with google-generativeai and key: {api_key[:10]}...")
    genai.configure(api_key=api_key)
    
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content("Say 'Hello, Gemini is working!'")
        print(f"✅ Response: {response.text}")
    except Exception as e:
        print(f"❌ Gemini Error: {e}")

if __name__ == "__main__":
    debug_gemini()
