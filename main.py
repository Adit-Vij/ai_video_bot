"""Main orchestration module - coordinates all steps of video generation."""

import sys
import asyncio

from modules.script import generate_script, save_script
from modules.seo import generate_seo, save_seo
from modules.voice import generate_voice
from modules.sections import generate_sections
from modules.images import fetch_images, rank_images
from modules.subtitles import generate_srt
from modules.video import build_video
from modules.thumbnail import generate_thumbnail
from modules.youtube import upload_video, upload_thumbnail, upload_captions
from modules.karaoke_pipeline import generate_karaoke_video


def main():
    """Main orchestration function."""
    if len(sys.argv) < 2:
        print('Usage: python main.py "Topic" [-upload]')
        print("Optional flags:")
        print("  -upload    Upload video to YouTube automatically")
        sys.exit(1)

    topic = sys.argv[1]

    # Aspect ratio flag (default 16:9)
    aspect = "16:9"

    if "--vertical" in sys.argv:
        aspect = "9:16"

    if "--horizontal" in sys.argv:
        aspect = "16:9"

    # Optional flag
    upload_flag = False

    if len(sys.argv) > 2 and "-upload" in sys.argv:
        upload_flag = True

    print(f"\n[+] Topic: {topic}\n")

    # ================= Script + SEO =================
    print("[1] Script and SEO Metadata")

    script = generate_script(topic)
    save_script(topic, script)

    title, desc, tags = generate_seo(topic, script)
    save_seo(topic, title, desc, tags)

    print("[✓] Script saved in output/scripts/")
    print("[✓] SEO files saved in output/seo/")

    # ================= Voice =================
    print("[2] Voice")

    audio = asyncio.run(generate_voice(script, topic))

    print("[✓] Audio generated and saved in output/audio/")

    # ================= Sections =================
    print("[3] Sections")

    sections = generate_sections(topic, script)

    # ================= Images =================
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

    # ================= Rank =================
    print("[5] Rank")

    ordered = rank_images(all_images)

    # ================= Subtitles =================
    print("[6] Subtitles")

    srt = generate_srt(audio, topic)

    print(f"[✓] Subtitles saved: {srt}")

    # ================= Video =================
    print("[7] Video")

    base_video = build_video(topic, audio, ordered, aspect)

    # ================= Karaoke Video =================
    print("[7.1] Karaoke Video")

    final = generate_karaoke_video(
        video_path=base_video,
        srt_path=srt,
        topic=topic
    )

    # ================= Thumbnail =================
    print("[8] Thumbnail")

    thumb = generate_thumbnail(final, topic)

    print(f"[✓] Thumbnail: {thumb}")

    print(f"\n[✓] FINAL VIDEO: {final}\n")

    # ================= YouTube Upload =================
    if upload_flag:

        print("[9] YouTube Upload")

        youtube, video_id = upload_video(final, title, desc, tags)

        upload_thumbnail(youtube, video_id, thumb)

        upload_captions(youtube, video_id, srt)

        print(f"[✓] Uploaded: https://youtu.be/{video_id}")

    else:

        print("[✓] Upload skipped (use -upload to enable)\n")


# ================= RUN =================

if __name__ == "__main__":
    main()
