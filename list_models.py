from dotenv import load_dotenv
import os
import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("❌ GEMINI_API_KEY not found in .env file")

genai.configure(api_key=api_key)

print("\n🔍 Listing all models available for your Gemini API key:\n")

try:
    models = list(genai.list_models())
    for m in models:
        # Only show text generation–capable models
        if "generateContent" in m.supported_generation_methods:
            print(f"🧠 {m.name}")
except Exception as e:
    print("❌ Error listing models:")
    print(e)
