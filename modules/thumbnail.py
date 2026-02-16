"""Thumbnail generation from video frames."""

import os
from PIL import Image, ImageDraw, ImageFont

THUMB_DIR = "output/thumbnails"
os.makedirs(THUMB_DIR, exist_ok=True)


def generate_thumbnail(video_path, topic):
    """Generate YouTube thumbnail from video frame."""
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
