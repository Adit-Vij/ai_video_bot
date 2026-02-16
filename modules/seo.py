"""SEO metadata generation and saving."""

import os
from modules.gemini_api import safe_generate

SEO_DIR = "output/seo"
os.makedirs(SEO_DIR, exist_ok=True)


def generate_seo(topic, script):
    """Generate YouTube SEO metadata (title, description, tags)."""
    print("[+] Generating SEO metadata...")

    prompt = f"""
Create YouTube SEO metadata for this video.

Topic: {topic}

Script:
{script[:2000]}

Return in this exact format:

TITLE:
<one catchy title under 70 characters>

DESCRIPTION:
<150-200 words SEO friendly description>

TAGS:
<tag1, tag2, tag3, ...>
"""

    text = safe_generate(prompt)

    title = ""
    desc = ""
    tags = ""

    section = None

    for line in text.splitlines():
        line = line.strip()

        if line.startswith("TITLE:"):
            section = "title"
            continue

        if line.startswith("DESCRIPTION:"):
            section = "desc"
            continue

        if line.startswith("TAGS:"):
            section = "tags"
            continue

        if section == "title":
            title += line + " "

        elif section == "desc":
            desc += line + "\n"

        elif section == "tags":
            tags += line + " "

    return title.strip(), desc.strip(), tags.strip()


def save_seo(topic, title, desc, tags):
    """Save SEO metadata to files."""
    safe = topic.replace(" ", "_").lower()

    with open(f"{SEO_DIR}/{safe}_title.txt", "w") as f:
        f.write(title)

    with open(f"{SEO_DIR}/{safe}_description.txt", "w") as f:
        f.write(desc)

    with open(f"{SEO_DIR}/{safe}_tags.txt", "w") as f:
        f.write(tags)
