import sys
import os
import asyncio
import json
import requests

from config import GEMINI_API_KEY, PEXELS_API_KEY
from google import genai
import edge_tts

from moviepy import (
    AudioFileClip,
    ImageClip,
    concatenate_videoclips,
    vfx
)


# ================= CONFIG ================= #

SCRIPT_DIR = "output/scripts"
AUDIO_DIR = "output/audio"
IMAGE_DIR = "output/images"
VIDEO_DIR = "output/videos"

VOICE = "en-US-AriaNeural"

os.makedirs(SCRIPT_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(IMAGE_DIR, exist_ok=True)
os.makedirs(VIDEO_DIR, exist_ok=True)

client = genai.Client(api_key=GEMINI_API_KEY)

IMAGE_META = []


# ================= SCRIPT ================= #

def generate_script(topic):

    prompt = f"""
Write a 2-minute YouTube script about: {topic}

Rules:
- Strong hook in first 10 seconds
- Clear sections
- Simple language
- No stage directions
- No emojis
- No bullet points
- Conversational tone
"""

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt
    )

    return response.text


def save_script(topic, text):

    safe = topic.replace(" ", "_").lower()
    path = os.path.join(SCRIPT_DIR, f"{safe}.txt")

    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

    return path


# ================= VOICE ================= #

async def generate_voice(text, topic):

    safe = topic.replace(" ", "_").lower()
    path = os.path.join(AUDIO_DIR, f"{safe}.mp3")

    communicate = edge_tts.Communicate(
        text=text,
        voice=VOICE
    )

    await communicate.save(path)

    return path


# ================= SECTIONS ================= #

def generate_section_queries(topic, script):

    prompt = f"""
Analyze this YouTube script.

Topic: {topic}

Script:
{script[:3000]}

Divide into 5 sections.
For each section give 2 visual queries.

Return ONLY JSON:

[
  {{
    "section": "name",
    "queries": ["q1", "q2"]
  }}
]
"""

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt
    )

    return json.loads(response.text)


# ================= IMAGES ================= #

def download_image(url, path):

    r = requests.get(url, timeout=30)

    if r.status_code == 200:
        with open(path, "wb") as f:
            f.write(r.content)
        return True

    return False


def fetch_images(query, topic, section, count=2):

    headers = {
        "Authorization": PEXELS_API_KEY
    }

    params = {
        "query": query,
        "per_page": count,
        "orientation": "landscape"
    }

    r = requests.get(
        "https://api.pexels.com/v1/search",
        headers=headers,
        params=params
    )

    if r.status_code != 200:
        return []

    data = r.json()

    safe = topic.replace(" ", "_").lower()

    paths = []

    for photo in data.get("photos", []):

        url = photo["src"]["large"]
        alt = photo.get("alt", "")

        name = f"{safe}_{section}_{len(IMAGE_META)}.jpg"
        path = os.path.join(IMAGE_DIR, name)

        if download_image(url, path):

            IMAGE_META.append({
                "file": name,
                "query": query,
                "alt": alt,
                "section": section
            })

            paths.append(path)

    return paths


# ================= RANK ================= #

def rank_images(script, metadata):

    prompt = f"""
Sort these images for best storytelling.

Script:
{script[:2000]}

Images:
{json.dumps(metadata)}

Return ONLY JSON array of filenames.
"""

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt
    )

    return json.loads(response.text)


# ================= VIDEO ================= #

def build_video(topic, audio_path, image_order):

    print("[+] Building video...")

    audio = AudioFileClip(audio_path)
    duration = audio.duration

    images = []

    for name in image_order:

        path = os.path.join(IMAGE_DIR, name)

        if os.path.exists(path):
            images.append(path)

    if not images:
        raise Exception("No images for video")

    clip_time = duration / len(images)

    clips = []

    for img in images:

        clip = (
            ImageClip(img)
            .with_duration(clip_time)
            .resized(height=720)
            .with_effects([vfx.CrossFadeIn(0.5)])
        )

        clips.append(clip)

    video = concatenate_videoclips(
        clips,
        method="compose"
    )

    video = video.with_audio(audio)

    safe = topic.replace(" ", "_").lower()

    output = os.path.join(
        VIDEO_DIR,
        f"{safe}.mp4"
    )

    video.write_videofile(
        output,
        fps=24,
        codec="libx264",
        audio_codec="aac"
    )

    return output

# ================= SUBTITLES ================= #

import whisper


def generate_subtitles(audio_path, topic):

    print("[+] Generating subtitles...")

    model = whisper.load_model("base")

    result = model.transcribe(audio_path)

    safe = topic.replace(" ", "_").lower()

    srt_path = os.path.join(
        "output/subtitles",
        f"{safe}.srt"
    )

    with open(srt_path, "w", encoding="utf-8") as f:

        for i, seg in enumerate(result["segments"]):

            start = format_time(seg["start"])
            end = format_time(seg["end"])
            text = seg["text"].strip()

            f.write(f"{i+1}\n")
            f.write(f"{start} --> {end}\n")
            f.write(f"{text}\n\n")

    return srt_path


def format_time(seconds):

    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)

    return f"{hrs:02}:{mins:02}:{secs:02},{ms:03}"

# ================= MAIN ================= #

def main():

    if len(sys.argv) < 2:
        print("Usage: python main.py \"Topic\"")
        sys.exit(1)

    topic = sys.argv[1]

    print(f"\n[+] Topic: {topic}\n")

    # Script
    print("[1] Script...")
    script = generate_script(topic)
    save_script(topic, script)

    # Voice
    print("[2] Voice...")
    audio = asyncio.run(
        generate_voice(script, topic)
    )

    # Sections
    print("[3] Sections...")
    sections = generate_section_queries(topic, script)

    # Images
    print("[4] Images...")

    for sec in sections:

        for q in sec["queries"]:
            fetch_images(q, topic, sec["section"])

    print(f"[✓] {len(IMAGE_META)} images downloaded")

    # Rank
    print("[5] Ranking...")
    order = rank_images(script, IMAGE_META)

    with open("output/image_order.json", "w") as f:
        json.dump(order, f, indent=2)

    # Video
    print("[6] Video...")
    video = build_video(topic, audio, order)

    print(f"\n[✓] FINAL VIDEO: {video}\n")


# ================= ENTRY ================= #

if __name__ == "__main__":
    main()