from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("gemini_api_key")

if api_key:
    print("Gemini API key loaded successfully.")
else:
    print("GEMINI_API_KEY is missing.")