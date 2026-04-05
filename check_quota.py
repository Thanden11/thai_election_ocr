import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

try:
    response = client.models.generate_content(
        model="gemini-3-pro-preview",
        contents="say hi",
    )
    print("OK — quota available")
    print(response.text)
except Exception as e:
    print(f"FAILED: {e}")
