import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")

if not GEMINI_API_KEY:
    raise Exception("Missing Gemini API Key")

if not PEXELS_API_KEY:
    raise Exception("Missing Pexels API Key")