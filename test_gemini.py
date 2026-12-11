import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

env_path = Path(__file__).resolve().parent / ".env"

load_dotenv(dotenv_path=env_path, override=True)

api_key = os.getenv("GEMINI_API_KEY", "").strip()

print("ENV file found:", env_path.exists())
print("API key found:", bool(api_key))
print("API key length:", len(api_key))
print("Starts with AIza:", api_key.startswith("AIza"))

if not api_key:
    raise ValueError("API key not found")

client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Reply with: Gemini connection successful."
)

print("\nGEMINI API TEST")
print(response.text)