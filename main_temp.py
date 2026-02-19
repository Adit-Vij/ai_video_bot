"""CLI entrypoint for pipeline tasks."""

import argparse
from pathlib import Path

from modules.karaoke_pipeline import render_karaoke


def build_parser():
    parser = argparse.ArgumentParser(description="AI Video Bot CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    karaoke = subparsers.add_parser(
        "karaoke",
        help="Burn karaoke subtitles from an SRT file into a video"
    )
    karaoke.add_argument("--video", required=True, help="Input video path")
    karaoke.add_argument("--srt", required=True, help="Input SRT path")
    karaoke.add_argument("--output", default="final.mp4", help="Output video path")
    karaoke.add_argument("--ass", default="subs.ass", help="Intermediate ASS file path")

    return parser


def main():
    args = build_parser().parse_args()

    if args.command == "karaoke":
        video_path = Path(args.video)
        srt_path = Path(args.srt)

        if not video_path.exists():
            raise FileNotFoundError(
                f"Video file not found: {video_path}\n"
                "Tip: use a workspace-relative path like output/videos/1.mp4"
            )

        if srt_path.suffix.lower() != ".srt":
            raise ValueError(
                f"--srt must point to an .srt file, got: {srt_path}"
            )

        if not srt_path.exists():
            raise FileNotFoundError(
                f"SRT file not found: {srt_path}\n"
                "Tip: use a path like output/subtitles/1.srt"
            )

        output = render_karaoke(
            video_path=str(video_path),
            srt_path=str(srt_path),
            output_path=args.output,
            ass_path=args.ass
        )
        print(f"[✓] Karaoke video rendered: {output}")


if __name__ == "__main__":
    main()
