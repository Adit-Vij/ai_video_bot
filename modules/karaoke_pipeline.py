"""Karaoke subtitle pipeline: convert SRT to ASS and burn into video."""

import json
import subprocess
from datetime import timedelta
from pathlib import Path

VIDEO_DIR = Path("output/videos")
ASS_DIR = Path("output/subtitles")
VIDEO_DIR.mkdir(parents=True, exist_ok=True)
ASS_DIR.mkdir(parents=True, exist_ok=True)


def sec_to_ass(seconds):
    """Convert seconds to ASS timestamp (H:MM:SS.CC)."""
    td = timedelta(seconds=seconds)
    total = td.total_seconds()

    hours = int(total // 3600)
    minutes = int((total % 3600) // 60)
    secs = total % 60

    return f"{hours}:{minutes:02d}:{secs:05.2f}"


def srt_to_seconds(value):
    """Convert SRT timestamp (HH:MM:SS,mmm) to seconds."""
    hhmmss, ms = value.split(",")
    hours, minutes, seconds = hhmmss.split(":")
    return (
        int(hours) * 3600
        + int(minutes) * 60
        + int(seconds)
        + int(ms) / 1000
    )


def get_video_dimensions(video_path):
    """Read source video width/height using ffprobe."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height",
        "-of", "json",
        str(video_path)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(result.stdout)
    stream = data["streams"][0]
    return int(stream["width"]), int(stream["height"])


def clamp(value, lower, upper):
    return max(lower, min(value, upper))


def wrap_text(words, max_chars):
    """Wrap words into multiple lines based on max character count."""
    lines = []
    current = []

    length = 0
    for w in words:
        if length + len(w) + 1 > max_chars:
            lines.append(" ".join(current))
            current = [w]
            length = len(w)
        else:
            current.append(w)
            length += len(w) + 1

    if current:
        lines.append(" ".join(current))

    return lines


def parse_srt(srt_path):
    """Parse SRT blocks into a list of subtitle segments."""
    raw = Path(srt_path).read_text(encoding="utf-8").strip()
    if not raw: 
        return []

    blocks = raw.split("\n\n")
    segments = []

    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(lines) < 3:
            continue

        # Supports both canonical and imperfect files:
        # 1) index
        # 2) time range
        # 3+) text
        time_line = lines[1] if "-->" in lines[1] else lines[0]
        if "-->" not in time_line:
            continue

        start_text, end_text = [part.strip() for part in time_line.split("-->")]
        start = srt_to_seconds(start_text)
        end = srt_to_seconds(end_text)
        text_parts = lines[2:] if "-->" in lines[1] else lines[1:]
        text = " ".join(text_parts).strip()

        if text and end > start:
            segments.append({
                "start": start,
                "end": end,
                "text": text
            })

    return segments


def build_ass_from_srt(srt_path, ass_path, width, height):
    """Generate ASS karaoke subtitles from an SRT file."""
    segments = parse_srt(srt_path)
    if not segments:
        raise ValueError(f"No subtitle segments found in SRT: {srt_path}")

    margin_x = int(width * 0.06)
    margin_y = int(height * 0.12)
    font_size = clamp(int(width * 0.067), 36, 96)
    outline = clamp(int(font_size * 0.04), 2, 5)
    shadow = clamp(int(font_size * 0.02), 1, 3)
    safe_width = width - (margin_x * 2)
    avg_char_px = font_size * 0.6
    max_chars = max(int(safe_width / avg_char_px), 10)

    header = f"""
[Script Info]
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding

Style: Default,Montserrat,{font_size},&H00FFFFFF,&H0000FFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,{outline},{shadow},2,{margin_x},{margin_x},{margin_y},1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""

    events = ""
    for segment in segments:
        start = sec_to_ass(segment["start"])
        end = sec_to_ass(segment["end"])
        words = [w for w in segment["text"].split() if w]

        if not words:
            continue

        # Split into sequential chunks of 5 words (each chunk renders separately)
        chunks = []
        for i in range(0, len(words), 5):
            chunks.append(words[i:i+5])

        total_words = sum(len(chunk) for chunk in chunks)

        seg_duration_cs = max(
            int((segment["end"] - segment["start"]) * 100),
            total_words
        )

        base = max(seg_duration_cs // total_words, 1)
        rem = seg_duration_cs % total_words

        # Calculate timing progressively per chunk
        current_time_cs = int(segment["start"] * 100)
        word_index = 0

        for chunk in chunks:
            chunk_word_count = len(chunk)
            chunk_duration_cs = 0

            for _ in chunk:
                chunk_duration_cs += base + (1 if word_index < rem else 0)
                word_index += 1

            chunk_start = sec_to_ass(current_time_cs / 100)
            chunk_end = sec_to_ass((current_time_cs + chunk_duration_cs) / 100)

            line = "{\\an5\\q2\\fsp0}"
            for word in chunk:
                dur = base
                line += f"{{\\k{dur}}}{word} "

            events += f"Dialogue: 0,{chunk_start},{chunk_end},Default,,0,0,0,,{line}\n"

            current_time_cs += chunk_duration_cs

    Path(ass_path).write_text(header + events, encoding="utf-8")


def burn_ass_subtitles(video_path, ass_path, output_path):
    """Burn ASS subtitles into the target video."""
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i", str(video_path),
            "-vf", f"ass={ass_path}",
            "-c:a", "copy",
            str(output_path)
        ],
        check=True
    )


def render_karaoke(video_path, srt_path, output_path, ass_path="subs.ass"):
    """End-to-end render: SRT -> ASS -> burned-in karaoke video."""
    width, height = get_video_dimensions(video_path)
    build_ass_from_srt(srt_path, ass_path, width, height)
    burn_ass_subtitles(video_path, ass_path, output_path)
    return output_path


def _derive_karaoke_video_name(video_path):
    """Create final karaoke filename from source video name."""
    stem = Path(video_path).stem
    if stem.endswith("_base"):
        stem = stem[:-5]
    return f"{stem}.mp4"


def generate_karaoke_video(video_path, srt_path, topic=None):
    """Render karaoke subtitles into a final video under output/videos/."""
    output_name = _derive_karaoke_video_name(video_path)
    output_path = VIDEO_DIR / output_name

    ass_name = Path(srt_path).with_suffix(".ass").name
    ass_path = ASS_DIR / ass_name

    return str(
        render_karaoke(
            video_path=str(video_path),
            srt_path=str(srt_path),
            output_path=str(output_path),
            ass_path=str(ass_path),
        )
    )
