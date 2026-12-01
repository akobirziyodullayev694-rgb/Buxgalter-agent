"""Text-to-speech for the daily voice report (Aisha AI, https://aisha.group).

POST https://back.aisha.group/api/v1/tts/post/ (sync), header X-Api-Key,
form fields: transcript, language (uz|ru|en), model + mood (Uzbek voice only).
Response 201: {"audio_path": "/media/tts_audios/<id>.wav"}. Max 1000 characters.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import tempfile
from pathlib import Path

import httpx

BASE = "https://back.aisha.group"
MAX_CHARS = 1000
TIMEOUT = httpx.Timeout(120.0, connect=15.0)


def is_configured() -> bool:
    return bool(os.environ.get("AISHA_API_KEY")) and os.environ.get("TTS_ENABLED", "1") != "0"


def _shorten(text: str, limit: int = MAX_CHARS) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    cut = text.rfind(". ", 0, limit)
    return text[: cut + 1] if cut > limit // 2 else text[:limit]


async def synthesize(text: str, lang: str) -> Path:
    """Return a path to a voice file: .ogg (Opus) if ffmpeg is available, else .wav."""
    data = {"transcript": _shorten(text), "language": lang if lang in ("uz", "ru", "en") else "uz"}
    if data["language"] == "uz":
        data.update(model=os.environ.get("TTS_VOICE", "Gulnoza"), mood="Neutral", speed="1.0")
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        resp = await client.post(
            f"{BASE}/api/v1/tts/post/",
            headers={"X-Api-Key": os.environ["AISHA_API_KEY"]},
            data=data,
        )
        if resp.status_code not in (200, 201):
            raise RuntimeError(f"Aisha TTS HTTP {resp.status_code}: {resp.text[:200]}")
        audio_path = resp.json().get("audio_path")
        if not audio_path:
            raise RuntimeError("Aisha TTS: no audio_path in response")
        url = audio_path if audio_path.startswith("http") else BASE + audio_path
        audio = await client.get(url)
        audio.raise_for_status()

    tmp = Path(tempfile.mkdtemp(prefix="tts_"))
    wav = tmp / "report.wav"
    wav.write_bytes(audio.content)
    if not shutil.which("ffmpeg"):
        return wav
    ogg = tmp / "report.ogg"
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "libopus", "-b:a", "32k", str(ogg)
    )
    await proc.wait()
    return ogg if proc.returncode == 0 and ogg.exists() else wav
