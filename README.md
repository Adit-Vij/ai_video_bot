# AI Video Generation Pipeline

An end-to-end automated system that converts a single topic into a YouTube-ready video with narration, visuals, subtitles, thumbnail, SEO metadata, and optional auto-upload.

---

## 📌 Features

* AI-generated script and SEO metadata (Gemini API)
* Text-to-speech voiceover (Edge TTS)
* Automatic image fetching (Pexels API)
* Video generation using MoviePy
* Automatic subtitle generation (Whisper)
* Thumbnail generation (Pillow)
* Optional YouTube auto-upload (YouTube Data API v3)
* Command-line interface with upload flag
* Cross-platform compatible (macOS / Linux / Windows)

---

## 📁 Project Structure

```
ai_video_bot/
│
├── main.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── output/              # Auto-generated (ignored by git)
│   ├── videos/
│   ├── audio/
│   ├── scripts/
│   ├── subtitles/
│   ├── thumbnails/
│   └── seo/
│
└── venv/                # Virtual environment (ignored)
```

---

## ⚙️ Requirements

* Python 3.9+
* FFmpeg (installed and added to PATH)
* Google Cloud account (for YouTube upload)
* Internet connection

---

## 📦 Installation

### 1. Clone Repository

```bash
git clone https://github.com/Adit-Vij/ai_video_bot.git
cd ai_video_bot
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg

#### macOS

```bash
brew install ffmpeg
```

#### Ubuntu/Debian

```bash
sudo apt install ffmpeg
```

#### Windows

Download from: [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)

Add to PATH.

---

## 🔑 API Configuration

Create a file named `config.py` and add your keys:

```python
GEMINI_API_KEY = "your_gemini_key"
PEXELS_API_KEY = "your_pexels_key"
```

---

## ▶️ Basic Usage

### Generate Video (No Upload)

```bash
python main.py "How AI Detects Cyber Attacks"
```

This generates:

* Video (MP4)
* Subtitles (SRT)
* Thumbnail (JPG)
* SEO metadata (TXT)

All saved in `output/`.

---

## 🚀 YouTube Auto Upload (Optional)

### 1. Enable YouTube API

* Create project on Google Cloud
* Enable YouTube Data API v3
* Create OAuth Desktop credentials
* Download as `client_secret.json`
* Place in project root

### 2. Run With Upload Flag

```bash
python main.py "How AI Detects Cyber Attacks" -upload
```

On first run, browser authentication is required.

---

## 📝 Output Files

After execution:

```
output/
├── videos/topic.mp4
├── subtitles/topic.srt
├── thumbnails/topic.jpg
├── seo/
│   ├── topic_title.txt
│   ├── topic_description.txt
│   └── topic_tags.txt
└── scripts/topic.txt
```

---

## 🛠️ Command-Line Options

| Flag    | Description                |
| ------- | -------------------------- |
| -upload | Enable YouTube auto-upload |

---

## ⚠️ Notes

* Custom thumbnails require verified YouTube channel
* Subtitles require extended OAuth scopes
* API quotas may limit daily requests
* Generated `token.pickle` should not be committed

---

## 🧪 Troubleshooting

### FFmpeg Not Found

```bash
ffmpeg -version
```

If not found, reinstall FFmpeg.

### OAuth Errors

Delete token and re-auth:

```bash
rm token.pickle
```

Re-run with `-upload`.

### API Quota Exceeded

Wait for reset or switch API key.

---

## 📈 Future Improvements

* Web dashboard
* Batch scheduling
* Analytics tracking
* Cloud deployment
* Multi-language support

---

## 📄 License

This project is for educational and technical evaluation purposes.

---

## 👤 Author

Adit Vij
