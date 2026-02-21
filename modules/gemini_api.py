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

"""
Gemini API client with key rotation and safe generation.
"""

import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai.errors import ServerError


# Load environment variables from .env
load_dotenv()


# Load Gemini keys from environment
GEMINI_KEYS = [
    os.getenv("GEMINI_API_KEY"),
    os.getenv("GEMINI_API_KEY_2"),
    os.getenv("GEMINI_API_KEY_3"),
]

# Remove empty values
GEMINI_KEYS = [k for k in GEMINI_KEYS if k]

if not GEMINI_KEYS:
    raise Exception("No Gemini API keys found in .env")


class GeminiPool:
    """
    Manages multiple Gemini API keys and rotates on quota exhaustion.
    """

    def __init__(self, keys):

        self.keys = keys
        self.index = 0
        self.client = self._make_client()

        print(f"[+] Loaded {len(keys)} Gemini keys")

    def _make_client(self):

        return genai.Client(api_key=self.keys[self.index])

    def rotate(self):

        self.index = (self.index + 1) % len(self.keys)
        self.client = self._make_client()

        print(f"[!] Switched to Gemini key #{self.index + 1}")

    def generate(self, prompt, retries=3):

        last_error = None

        for _ in range(len(self.keys)):

            for i in range(retries):

                try:

                    r = self.client.models.generate_content(
                        model="gemini-3-flash-preview",
                        contents=prompt
                    )

                    return r.text

                except ServerError:

                    print(f"[!] Gemini busy ({i+1}/{retries})")
                    time.sleep(3)

                except Exception as e:

                    msg = str(e)

                    if "429" in msg or "RESOURCE_EXHAUSTED" in msg:

                        print("[!] Gemini quota hit → rotating key")
                        self.rotate()
                        last_error = e
                        break

                    raise e

        raise Exception("All Gemini keys exhausted") from last_error


# Initialize pool once
_pool = GeminiPool(GEMINI_KEYS)


def safe_generate(prompt, retries=3):
    """
    Generate content using Gemini with automatic key rotation.
    """
    return _pool.generate(prompt, retries)