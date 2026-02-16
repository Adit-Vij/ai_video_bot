"""Video composition and building."""

import os
from moviepy import (
    AudioFileClip,
    ImageClip,
    concatenate_videoclips,
    vfx
)

VIDEO_DIR = "output/videos"
IMAGE_DIR = "output/images"
os.makedirs(VIDEO_DIR, exist_ok=True)


def build_video(topic, audio_path, images):
    """Build final video from audio and image sequence."""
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
