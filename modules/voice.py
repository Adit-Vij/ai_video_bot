"""Text-to-speech audio generation using Edge TTS."""

import os
import asyncio
import edge_tts

AUDIO_DIR = "output/audio"
VOICE = "en-US-AriaNeural"
os.makedirs(AUDIO_DIR, exist_ok=True)


async def generate_voice(text, topic, retries=3):
    """Generate speech audio from text using Edge TTS."""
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
