"""Gemini API client and safe generation."""

import time
from config import GEMINI_API_KEY
from google import genai
from google.genai.errors import ServerError

client = genai.Client(api_key=GEMINI_API_KEY)


def safe_generate(prompt, retries=3):
    """Generate content using Gemini API with retry logic."""
    for i in range(retries):
        try:
            r = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=prompt
            )
            return r.text

        except ServerError:
            print(f"[!] Gemini busy ({i+1}/{retries})")
            time.sleep(3)

    raise Exception("Gemini unavailable")
