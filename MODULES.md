# AI Video Bot - Module Structure

## Overview
The AI Video Bot has been refactored into modular components for better maintainability and reusability.

## Module Organization

### Core Modules

| Module | Purpose |
|--------|---------|
| `gemini_api.py` | Gemini API client and safe content generation |
| `script.py` | YouTube script generation and file saving |
| `seo.py` | SEO metadata generation (title, description, tags) |
| `voice.py` | Text-to-speech audio generation using Edge TTS |
| `sections.py` | Script sectioning and keyword extraction |
| `images.py` | Image fetching from Pexels API and ranking |
| `subtitles.py` | SRT subtitle generation using Whisper |
| `video.py` | Video composition from images and audio |
| `thumbnail.py` | YouTube thumbnail generation from video frames |
| `youtube.py` | YouTube authentication and video/thumbnail/caption upload |
| `utils.py` | Shared utility functions |

### Main Entry Point
- `main.py` - Orchestrates all modules through the video generation pipeline

## Pipeline Flow

```
main.py
├── [1] Script & SEO
│   ├── script.py (generate_script, save_script)
│   └── seo.py (generate_seo, save_seo)
├── [2] Voice
│   └── voice.py (generate_voice)
├── [3] Sections
│   └── sections.py (generate_sections)
├── [4] Images
│   └── images.py (fetch_images)
├── [5] Ranking
│   └── images.py (rank_images)
├── [6] Subtitles
│   └── subtitles.py (generate_srt)
├── [7] Video Building
│   └── video.py (build_video)
├── [8] Thumbnail
│   └── thumbnail.py (generate_thumbnail)
└── [9] YouTube Upload (optional -upload flag)
    └── youtube.py (upload_video, upload_thumbnail, upload_captions)
```

## Usage

```bash
# Basic usage (without upload)
python main.py "Your Topic Here"

# Auto-upload to YouTube
python main.py "Your Topic Here" -upload
```

## Dependencies

All dependencies remain in `requirements.txt`:
- google-genai
- edge-tts
- whisper
- moviepy
- requests
- pillow
- google-auth-oauthlib
- google-auth-httplib2
- google-api-python-client

## Advantages of Modular Structure

✓ **Easier Testing** - Test individual modules in isolation
✓ **Better Reusability** - Import and use specific modules in other projects
✓ **Cleaner Codebase** - Each module has a single responsibility
✓ **Easier Maintenance** - Bugs are easier to locate and fix
✓ **Clear Dependencies** - Easy to see what each module depends on
✓ **Scalability** - Easy to add new features without cluttering main.py
