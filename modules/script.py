"""Script generation and saving."""

import os
from modules.gemini_api import safe_generate

SCRIPT_DIR = "output/scripts"
os.makedirs(SCRIPT_DIR, exist_ok=True)


def generate_script(topic):
    """Generate a 2-minute YouTube script about the topic."""
    prompt = f"""
Write a 2-minute YouTube script about: {topic}

Rules:
- Strong hook in first 10 seconds
- Clear sections
- Simple language
- No emojis
- No bullet points
"""
    return safe_generate(prompt)


def save_script(topic, text):
    """Save the script to a file."""
    name = topic.replace(" ", "_").lower()
    path = f"{SCRIPT_DIR}/{name}.txt"

    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

    return path
