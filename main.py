import sys
import os
import asyncio
import json
import time
import requests

from config import GEMINI_API_KEY, PEXELS_API_KEY
from google import genai
from google.genai.errors import ServerError

import edge_tts
import whisper

from moviepy import (
    AudioFileClip,
    ImageClip,
    concatenate_videoclips,
    vfx
)


# ================= PATHS ================= #

SCRIPT_DIR = "output/scripts"
AUDIO_DIR = "output/audio"
IMAGE_DIR = "output/images"
VIDEO_DIR = "output/videos"
SUB_DIR = "output/subtitles"
SEO_DIR = "output/seo"
os.makedirs(SEO_DIR, exist_ok=True)

VOICE = "en-US-AriaNeural"

for d in [SCRIPT_DIR, AUDIO_DIR, IMAGE_DIR, VIDEO_DIR, SUB_DIR]:
    os.makedirs(d, exist_ok=True)


# ================= GEMINI ================= #

client = genai.Client(api_key=GEMINI_API_KEY)


def safe_generate(prompt, retries=3):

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


# ================= SCRIPT ================= #

def generate_script(topic):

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

    name = topic.replace(" ", "_").lower()

    path = f"{SCRIPT_DIR}/{name}.txt"

    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

    return path

# ================= SEO ================= #

def generate_seo(topic, script):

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

    safe = topic.replace(" ", "_").lower()

    with open(f"{SEO_DIR}/{safe}_title.txt", "w") as f:
        f.write(title)

    with open(f"{SEO_DIR}/{safe}_description.txt", "w") as f:
        f.write(desc)

    with open(f"{SEO_DIR}/{safe}_tags.txt", "w") as f:
        f.write(tags)



# ================= VOICE ================= #

async def generate_voice(text, topic, retries=3):

    name = topic.replace(" ", "_").lower()

    path = f"{AUDIO_DIR}/{name}.mp3"

    for i in range(retries):

        try:

            print(f"[+] TTS attempt {i+1}")

            tts = edge_tts.Communicate(text, VOICE)

            await tts.save(path)

            return path

        except Exception as e:

            print("[!] TTS error:", e)

            await asyncio.sleep(5)

    raise Exception("TTS failed")


# ================= LOCAL SECTIONING ================= #

def generate_sections(topic, script):

    print("[+] Local sectioning")

    sentences = script.replace("\n", " ").split(".")

    chunks = [
        sentences[:3],
        sentences[3:6],
        sentences[6:9],
        sentences[9:12],
        sentences[12:]
    ]

    sections = []

    base = topic.lower()

    for i, chunk in enumerate(chunks):

        text = " ".join(chunk).strip()

        if not text:
            continue

        keywords = extract_keywords(text, base)

        sections.append({
            "name": f"part{i+1}",
            "queries": keywords[:2]
        })

    return sections


def extract_keywords(text, base):

    words = [
        w.lower()
        for w in text.split()
        if len(w) > 4 and w.isalpha()
    ]

    freq = {}

    for w in words:
        freq[w] = freq.get(w, 0) + 1

    sorted_words = sorted(freq, key=freq.get, reverse=True)

    queries = []

    for w in sorted_words[:4]:
        queries.append(f"{base} {w}")

    if not queries:
        queries = [base, f"{base} concept"]

    return queries


# ================= IMAGES ================= #

def download_image(url, path):

    r = requests.get(url, timeout=30)

    if r.status_code == 200:

        with open(path, "wb") as f:
            f.write(r.content)

        return True

    return False


def fetch_images(query, topic, section, count=2):

    headers = {"Authorization": PEXELS_API_KEY}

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

    name = topic.replace(" ", "_").lower()

    paths = []

    for i, photo in enumerate(data["photos"]):

        url = photo["src"]["large"]

        fname = f"{name}_{section}_{i}.jpg"

        path = f"{IMAGE_DIR}/{fname}"

        if download_image(url, path):
            paths.append(fname)

    return paths


# ================= RANK ================= #

def rank_images(images):

    print("[+] Local ranking")

    return sorted(images)


# ================= SUBTITLES ================= #

def generate_srt(audio_path, topic):

    print("[+] Generating SRT")

    model = whisper.load_model("base")

    result = model.transcribe(audio_path)

    name = topic.replace(" ", "_").lower()

    path = f"{SUB_DIR}/{name}.srt"

    with open(path, "w", encoding="utf-8") as f:

        for i, seg in enumerate(result["segments"]):

            start = format_time(seg["start"])
            end = format_time(seg["end"])

            text = seg["text"].strip()

            f.write(f"{i+1}\n")
            f.write(f"{start} --> {end}\n")
            f.write(f"{text}\n\n")

    return path


def format_time(sec):

    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int((sec - int(sec)) * 1000)

    return f"{h:02}:{m:02}:{s:02},{ms:03}"


# ================= VIDEO ================= #

def build_video(topic, audio_path, images):

    print("[+] Building base video")

    audio = AudioFileClip(audio_path)

    duration = audio.duration

    clips = []

    clip_time = duration / len(images)

    for img in images:

        path = f"{IMAGE_DIR}/{img}"

        clip = (
            ImageClip(path)
            .with_duration(clip_time)
            .resized(height=720)
            .with_effects([vfx.CrossFadeIn(0.3)])
        )

        clips.append(clip)

    video = concatenate_videoclips(
        clips,
        method="compose"
    ).with_audio(audio)

    name = topic.replace(" ", "_").lower()

    out = f"{VIDEO_DIR}/{name}_base.mp4"

    video.write_videofile(
        out,
        fps=24,
        codec="libx264",
        audio_codec="aac"
    )

    return out


# ================= AUTO THUMBNAIL ================= #

from PIL import Image, ImageDraw, ImageFont


THUMB_DIR = "output/thumbnails"
os.makedirs(THUMB_DIR, exist_ok=True)


def generate_thumbnail(video_path, topic):

    print("[+] Generating thumbnail...")

    safe = topic.replace(" ", "_").lower()

    frame_path = f"{THUMB_DIR}/{safe}_frame.jpg"
    out_path = f"{THUMB_DIR}/{safe}.jpg"

    # Extract frame at 25% duration
    cmd = f'''
ffmpeg -y -i "{video_path}" -vf "select=gte(n\\,50)" -vframes 1 "{frame_path}"
'''
    os.system(cmd)

    # Open frame
    img = Image.open(frame_path).convert("RGB")
    img = img.resize((1280, 720))

    draw = ImageDraw.Draw(img)

    # Load font (macOS/Linux/Windows safe fallback)
    try:
        font = ImageFont.truetype("Arial.ttf", 72)
    except:
        font = ImageFont.load_default()

    # Title text (shortened)
    title = topic.upper()

    # Text box
    margin = 40
    box_h = 180

    draw.rectangle(
        [(0, 720 - box_h), (1280, 720)],
        fill=(0, 0, 0, 180)
    )

    # Center text
    w, h = draw.textbbox((0, 0), title, font=font)[2:]

    x = (1280 - w) // 2
    y = 720 - box_h + (box_h - h) // 2

    # Shadow
    draw.text((x+3, y+3), title, font=font, fill="black")

    # Main text
    draw.text((x, y), title, font=font, fill="white")

    img.save(out_path, "JPEG", quality=95)

    os.remove(frame_path)

    return out_path

# ================= YOUTUBE UPLOAD ================= #

from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import google.auth.transport.requests
import pickle


SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl"
]


def authenticate_youtube():

    creds = None

    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:

        flow = InstalledAppFlow.from_client_secrets_file(
            "client_secret.json",
            SCOPES
        )

        creds = flow.run_local_server(port=0)

        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)

    return build("youtube", "v3", credentials=creds)


def upload_video(video_path, title, description, tags):

    print("[+] Uploading to YouTube...")

    youtube = authenticate_youtube()

    request_body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": [t.strip() for t in tags.split(",")],
            "categoryId": "28"  # Science & Tech
        },
        "status": {
            "privacyStatus": "unlisted"
        }
    }

    media = MediaFileUpload(
        video_path,
        chunksize=-1,
        resumable=True
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=request_body,
        media_body=media
    )

    response = None

    while response is None:

        status, response = request.next_chunk()

        if status:
            print(f"[+] Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]

    print(f"[✓] Video uploaded: https://youtu.be/{video_id}")

    return youtube, video_id

def upload_thumbnail(youtube, video_id, thumbnail_path):

    print("[+] Uploading thumbnail...")

    youtube.thumbnails().set(
        videoId=video_id,
        media_body=thumbnail_path
    ).execute()

    print("[✓] Thumbnail uploaded")

def upload_captions(youtube, video_id, srt_path):

    print("[+] Uploading subtitles...")

    body = {
        "snippet": {
            "videoId": video_id,
            "language": "en",
            "name": "English",
            "isDraft": False
        }
    }

    media = MediaFileUpload(
        srt_path,
        mimetype="application/x-subrip",
        resumable=True
    )

    youtube.captions().insert(
        part="snippet",
        body=body,
        media_body=media
    ).execute()

    print("[✓] Subtitles uploaded")

# ================= MAIN ================= #

def main():

    if len(sys.argv) < 2:

        print('Usage: python main.py "Topic" [-upload]')
        print("Optional flags:")
        print("  -upload    Upload video to YouTube automatically")
        sys.exit(1)

    topic = sys.argv[1]

    # Optional flag
    upload_flag = False

    if len(sys.argv) > 2 and "-upload" in sys.argv:
        upload_flag = True

    print(f"\n[+] Topic: {topic}\n")

    # Script + SEO
    print("[1] Script and SEO Metadata")

    script = generate_script(topic)

    save_script(topic, script)

    # SEO
    title, desc, tags = generate_seo(topic, script)
    save_seo(topic, title, desc, tags)

    print("[✓] Script saved in output/scripts/")
    print("[✓] SEO files saved in output/seo/")


    # Voice
    print("[2] Voice")

    audio = asyncio.run(generate_voice(script, topic))

    print("[✓] Audio generated and saved in output/audio/")


    # Sections
    print("[3] Sections")

    sections = generate_sections(topic, script)


    # Images
    print("[4] Images")

    all_images = []

    for sec in sections:

        for q in sec["queries"]:

            imgs = fetch_images(
                q,
                topic,
                sec["name"]
            )

            all_images.extend(imgs)

    print(f"[✓] {len(all_images)} images")


    # Rank
    print("[5] Rank")

    ordered = rank_images(all_images)


    # Subtitles
    print("[6] Subtitles")

    srt = generate_srt(audio, topic)

    print(f"[✓] Subtitles saved: {srt}")


    # Video
    final = build_video(topic, audio, ordered)


    # Thumbnail
    thumb = generate_thumbnail(final, topic)

    print(f"[✓] Thumbnail: {thumb}")

    print(f"\n[✓] FINAL VIDEO: {final}\n")


    # Optional Upload
    if upload_flag:

        print("[7] YouTube Upload")

        youtube, video_id = upload_video(final, title, desc, tags)

        upload_thumbnail(youtube, video_id, thumb)

        upload_captions(youtube, video_id, srt)

        print(f"[✓] Uploaded: https://youtu.be/{video_id}")

    else:

        print("[✓] Upload skipped (use -upload to enable)\n")

# ================= RUN ================= #

if __name__ == "__main__":
    main()
