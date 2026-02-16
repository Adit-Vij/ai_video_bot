"""Subtitle generation and formatting using Whisper."""

import os
import whisper

SUB_DIR = "output/subtitles"
os.makedirs(SUB_DIR, exist_ok=True)


def generate_srt(audio_path, topic):
    """Generate SRT subtitle file from audio using Whisper."""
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
    """Convert seconds to SRT time format (HH:MM:SS,mmm)."""
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int((sec - int(sec)) * 1000)

    return f"{h:02}:{m:02}:{s:02},{ms:03}"
