"""Video composition and building."""

import os
from moviepy import (
    AudioFileClip,
    ImageClip,
    concatenate_videoclips,
    vfx
)

from PIL import Image, ImageFilter, ImageDraw
from tempfile import NamedTemporaryFile
def center_crop(img, w, h):

    iw, ih = img.size

    x = max(0, (iw - w) // 2)
    y = max(0, (ih - h) // 2)

    return img.crop((x, y, x + w, y + h))


def frame_image(img_path, frame_w, frame_h):

    img = Image.open(img_path).convert("RGB")

    iw, ih = img.size
    frame_ratio = frame_w / frame_h
    img_ratio = iw / ih

    # ---------- Background (Fill + Blur, Preserve Ratio) ----------

    if img_ratio > frame_ratio:
        scale_bg = frame_h / ih
    else:
        scale_bg = frame_w / iw

    bg_w = int(iw * scale_bg)
    bg_h = int(ih * scale_bg)

    bg = img.resize((bg_w, bg_h), Image.LANCZOS)

    bg = center_crop(bg, frame_w, frame_h)

    bg = bg.filter(ImageFilter.GaussianBlur(45))

    # ---------- Foreground (Fit Inside, Preserve Ratio) ----------

    scale_fg = min(frame_w / iw, frame_h / ih)

    fg_w = int(iw * scale_fg)
    fg_h = int(ih * scale_fg)

    fg = img.resize((fg_w, fg_h), Image.LANCZOS)

    canvas = bg.copy().convert("RGBA")

    x = (frame_w - fg_w) // 2
    y = (frame_h - fg_h) // 2

    # ---------- Shadow ----------

    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(shadow)

    offset = 10

    d.rectangle(
        [
            x + offset,
            y + offset,
            x + fg_w + offset,
            y + fg_h + offset
        ],
        fill=(0, 0, 0, 150)
    )

    shadow = shadow.filter(ImageFilter.GaussianBlur(18))

    canvas = Image.alpha_composite(canvas, shadow)

    # ---------- Paste Foreground ----------

    canvas.paste(fg, (x, y))

    return canvas.convert("RGB")

VIDEO_DIR = "output/videos"
IMAGE_DIR = "output/images"
os.makedirs(VIDEO_DIR, exist_ok=True)


def build_video(topic, audio_path, images, aspect="16:9"):
    """Build final video from audio and image sequence."""
    print("[+] Building base video")

    audio = AudioFileClip(audio_path)

    duration = audio.duration

    clips = []

    if not images:
        raise ValueError("No images were provided to build_video().")

    if aspect == "9:16":
        target_size = (720, 1280)
    else:
        target_size = (1280, 720)

    frame_w, frame_h = target_size

    clip_time = duration / len(images)

    for img in images:

        path = f"{IMAGE_DIR}/{img}"

        framed = frame_image(path, frame_w, frame_h)

        tmp = NamedTemporaryFile(
            suffix=".jpg",
            delete=False
        )

        framed.save(tmp.name, "JPEG", quality=95)

        clip = (
            ImageClip(tmp.name)
            .with_duration(clip_time)
            .with_effects([vfx.CrossFadeIn(0.3)])
        )

        clips.append(clip)

    video = concatenate_videoclips(
        clips,
        method="compose"
    ).resized(new_size=target_size).with_audio(audio)

    name = topic.replace(" ", "_").lower()

    out = f"{VIDEO_DIR}/{name}_base.mp4"

    video.write_videofile(
        out,
        fps=24,
        codec="libx264",
        audio_codec="aac"
    )

    return out
