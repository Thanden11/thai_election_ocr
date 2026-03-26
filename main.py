import os
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field
from typing import List, Optional

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


# TODO: replace with real schema
class ElectionResult(BaseModel):
    placeholder: str = Field(description="Placeholder field — replace with real schema.")


# TODO: replace with real prompt
PROMPT = """
Replace this with your actual election prompt.
"""


def call_gemini(prompt: str) -> ElectionResult:
    response = client.models.generate_content(
        model="gemini-2.5-pro-preview-03-25",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_json_schema": ElectionResult.model_json_schema(),
        },
    )
    return ElectionResult.model_validate_json(response.text)


if __name__ == "__main__":
    result = call_gemini(PROMPT)
    print(result)
