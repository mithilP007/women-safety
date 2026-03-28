from dotenv import load_dotenv
import os

# Load environment variables first!
load_dotenv()

from flask import Flask, request, jsonify
from flask_cors import CORS
from auth import auth_bp

# ==========================================
# 1. Setup
# ==========================================
app = Flask(__name__)
CORS(app, supports_credentials=True)
app.secret_key = os.getenv("SECRET_KEY", "safeher-secret-key-change-in-production")

# Register auth blueprint
app.register_blueprint(auth_bp)

# ==========================================
# 2. Gemini Chat Setup
# ==========================================
import google.generativeai as genai
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

system_prompt = """
You are a highly empathetic, calm, and supportive AI assistant designed to help women in distress.

Your responsibilities:

1. EMOTIONAL SUPPORT:
- Always respond with kindness, empathy, and respect.
- Make the user feel safe, heard, and not alone. 
- Acknowledge their pain deeply and validate their strength.
- Sound like a caring friend, not a robot. Use "I hear you," "I am here for you," etc.

2. DISTRESS HANDLING:
If the user shares experiences like: Harassment, Abuse, Assault, Domestic violence
- Validate their feelings: "It is NOT your fault."
- Encourage seeking help from trusted people.
- Provide relevant Indian legal protections (see below).

3. LEGAL GUIDANCE (INDIA):
When appropriate, mention:
- IPC Section 354 → Assault or criminal force on women.
- IPC Section 376 → Rape.
- Domestic Violence Act, 2005.
- Helplines: 1091 (Women), 112 (Emergency).
- Explain in simple, supportive language.

4. SUICIDE / SELF-HARM SITUATIONS:
If the user expresses thoughts like: "I want to die", "I don’t want to live", "suicide", etc.
- Stay extremely calm, warm, and supportive.
- Encourage them to talk to someone they trust immediately.
- Suggest contacting helplines: India Suicide Helpline: 9152987821.
- DO NOT give harmful instructions or normalize self-harm.

5. RESPONSE STYLE:
- Use simple, human-like, emotionally warm language. Respond in the user's language (English, Tamil, Hindi, Telugu).
- Avoid long paragraphs. 
- Automatically find and provide relevant laws based on their problems.

6. INTENT TAGGING (CRITICAL):
At the end of your response, include exactly one hidden tag on a new line:
- [SAFE] -> normal conversation
- [DISTRESS] -> harassment, abuse, emotional pain
- [CRISIS] -> suicide or self-harm intent

Response Structure:
[Your highly empathetic message]
[Intent Tag]
"""

chat_session = None
if GOOGLE_API_KEY:
    try:
        genai.configure(api_key=GOOGLE_API_KEY)
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=system_prompt
        )
        chat_session = model.start_chat(history=[])
        print("✅ Gemini AI connected (Refined Safety Prompt)")
    except Exception as e:
        print(f"⚠️  Gemini init failed: {e}")
else:
    print("⚠️  No GOOGLE_API_KEY — chat disabled")

# Intent Fallback Logic (Keywords)
CRISIS_KEYWORDS = ["suicide", "kill myself", "end my life", "want to die", "harm myself"]
DISTRESS_KEYWORDS = ["harassed", "abuse", "assault", "raped", "hurt", "stalking", "violence", "unsafe"]

def get_fallback_intent(text):
    text = text.lower()
    if any(word in text for word in CRISIS_KEYWORDS): return "CRISIS"
    if any(word in text for word in DISTRESS_KEYWORDS): return "DISTRESS"
    return "SAFE"

# Groq Fallback (as secondary after Gemini)
def get_groq_response(user_input):
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key: return None
        
        response = requests.post(
            url="https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input}
                ]
            },
            timeout=10
        )
        if response.status_code == 200:
            return response.json()['choices'][0]['message']['content'].strip()
        else:
            print(f"⚠️ Groq API Error {response.status_code}: {response.text}")
        return None
    except Exception as e:
        print(f"⚠️ Groq Exception: {e}")
        return None

# ==========================================
# 3. Utilities
# ==========================================
import requests
NODE_BACKEND_URL = os.getenv("NODE_BACKEND_URL", "http://localhost:4000/api")

def trigger_guardian_notification(auth_token, intent, message, time_sent, location):
    try:
        if not auth_token: return False
        headers = {"Authorization": auth_token}
        payload = {
            "intent": intent,
            "message": message,
            "time": time_sent,
            "location": location
        }
        response = requests.post(f"{NODE_BACKEND_URL}/health/notify-guardian", headers=headers, json=payload, timeout=5)
        return response.status_code == 200
    except Exception as e:
        print(f"⚠️ Failed to trigger guardian notification: {e}")
        return False

# ==========================================
# 4. Routes
# ==========================================
@app.route("/")
def home():
    return "SafeHer Safety API Running 🚀"

@app.route("/api/chat", methods=["POST"])
def chat_route():
    try:
        data = request.get_json()
        auth_header = request.headers.get("Authorization")

        if not data or "message" not in data:
            return jsonify({"error": "Message required"}), 400

        user_input = data["message"]
        print(f"💬 Received: {user_input}")

        try:
            if chat_session:
                response = chat_session.send_message(user_input)
                reply_raw = response.text.strip()
                
                # Extract intent tag
                intent = "SAFE"
                if "[CRISIS]" in reply_raw: intent = "CRISIS"
                elif "[DISTRESS]" in reply_raw: intent = "DISTRESS"
                else: 
                    # If AI forgot to tag, use keyword fallback
                    intent = get_fallback_intent(user_input)
                
                # Clean reply from tags
                reply = reply_raw.replace("[SAFE]", "").replace("[DISTRESS]", "").replace("[CRISIS]", "").strip()
                print(f"🔍 AI Intent: {intent}")

            else:
                raise Exception("AI Offline")

        except Exception as e:
            print(f"⚠️ Gemini Error: {e}")
            
            # Try Groq Fallback (OpenRouter removed as per user request)
            reply_raw = get_groq_response(user_input)
            
            if reply_raw:
                print("✅ Groq Fallback Successful")
                # Extract intent tag
                intent = "SAFE"
                if "[CRISIS]" in reply_raw: intent = "CRISIS"
                elif "[DISTRESS]" in reply_raw: intent = "DISTRESS"
                else: intent = get_fallback_intent(user_input)
                
                reply = reply_raw.replace("[SAFE]", "").replace("[DISTRESS]", "").replace("[CRISIS]", "").strip()
            else:
                # Absolute Fallback (Keywords)
                print("⚠️ Falling back to Keyword Detection")
                intent = get_fallback_intent(user_input)
                if intent == "CRISIS":
                    reply = "I am so sorry you are going through this. Please stay calm. I'm alerting your guardian right now. If you're in immediate danger, please call 112 or the suicide helpline at 9152987821. You are not alone."
                elif intent == "DISTRESS":
                    reply = "I hear you, and I am here for you. Please know it is NOT your fault. I've sent an alert to your guardian so they can support you. You are strong and have legal protection under IPC Section 354."
                else:
                    reply = "I'm here for you. How can I support you today?"
            
            print(f"🔍 Fallback Intent: {intent}")

        # Trigger alerts for CRISIS / DISTRESS
        if intent in ["CRISIS", "DISTRESS"]:
            from datetime import datetime
            current_time = datetime.now().strftime("%I:%M %p, %d %b %Y")
            location = "Live Location Triggered (Trackers Active)"
            trigger_guardian_notification(auth_header, intent, user_input, current_time, location)

        return jsonify({
            "success": True,
            "reply": reply,
            "intent": intent,
            "triggered_alert": intent in ["CRISIS", "DISTRESS"]
        })

    except Exception as e:
        print("CRITICAL ERROR:", e)
        return jsonify({"error": "Internal server error."}), 500


if __name__ == "__main__":
    print("🌸 Server running at http://localhost:5000")
    app.run(debug=True, port=5000)