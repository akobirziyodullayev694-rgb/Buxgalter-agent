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


async def synthesize_wav(text: str, lang: str) -> Path:
    """Generate speech with Aisha and return the downloaded WAV file."""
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
    wav = Path(tempfile.mkdtemp(prefix="tts_")) / "report.wav"
    wav.write_bytes(audio.content)
    return wav


async def convert(wav: Path, fmt: str, dest: Path | None = None) -> Path | None:
    """Convert WAV to 'ogg' (Opus, for Telegram voice) or 'mp3' (for phone calls) with ffmpeg."""
    if not shutil.which("ffmpeg"):
        return None
    out = dest or wav.with_suffix("." + fmt)
    codec = ["-c:a", "libopus", "-b:a", "32k"] if fmt == "ogg" else ["-c:a", "libmp3lame", "-b:a", "64k"]
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), *codec, str(out)
    )
    await proc.wait()
    return out if proc.returncode == 0 and out.exists() else None


async def synthesize(text: str, lang: str) -> Path:
    """Return a voice file for Telegram: .ogg (Opus) if ffmpeg is available, else .wav."""
    wav = await synthesize_wav(text, lang)
    return await convert(wav, "ogg") or wav
