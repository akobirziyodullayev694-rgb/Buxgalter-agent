"""Telegram voice CALL with the daily report, via CallMeBot (https://www.callmebot.com).

Telegram bots cannot place calls, so the call comes from the third-party CallMeBot
service. Flow: Aisha TTS (fluent Uzbek voice) -> MP3 -> served briefly by this bot's
small HTTP server -> CallMeBot calls the user's Telegram and plays the MP3.

API: GET http://api.callmebot.com/start.php?user=@username&file=<mp3 url>&rpt=1&cc=no
The user must authorise CallMeBot once: send /start to @CallMeBot_txtbot.
Free calls are short (about 30 s), so the spoken text is kept brief.
"""

from __future__ import annotations

import os
import secrets
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import httpx

import tts

API = "http://api.callmebot.com/start.php"
PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL", "").rstrip("/")  # e.g. http://203.0.113.5:8080
MEDIA_PORT = int(os.environ.get("MEDIA_PORT", "8080"))
CALL_CHARS = int(os.environ.get("CALL_MAX_CHARS", "380"))  # about 25-30 seconds of speech
FILE_TTL = 3600  # seconds a call file stays downloadable


def is_configured() -> bool:
    return bool(PUBLIC_BASE_URL) and tts.is_configured()


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):  # no access log noise
        pass

    def list_directory(self, path):  # never list the folder
        self.send_error(404)
        return None


def start_media_server(folder: Path) -> None:
    """Serve only `folder` (random-named MP3s) on MEDIA_PORT in a background thread."""
    folder.mkdir(parents=True, exist_ok=True)
    handler = partial(_QuietHandler, directory=str(folder))
    server = ThreadingHTTPServer(("0.0.0.0", MEDIA_PORT), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


def _cleanup(folder: Path) -> None:
    now = time.time()
    for f in folder.glob("*.mp3"):
        if now - f.stat().st_mtime > FILE_TTL:
            f.unlink(missing_ok=True)


async def call_with_report(folder: Path, username: str, text: str, lang: str) -> None:
    """Synthesize `text`, publish it as an unguessable MP3 URL and ask CallMeBot to call."""
    _cleanup(folder)
    wav = await tts.synthesize_wav(tts._shorten(text, CALL_CHARS), lang)
    name = secrets.token_urlsafe(16) + ".mp3"
    mp3 = await tts.convert(wav, "mp3", folder / name)
    if not mp3:
        raise RuntimeError("ffmpeg is required to make the MP3 for the call")
    user = username if username.startswith(("@", "+")) or username.isdigit() else "@" + username
    async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
        resp = await client.get(
            API, params={"user": user, "file": f"{PUBLIC_BASE_URL}/{name}", "rpt": "1", "cc": "no"}
        )
    if resp.status_code != 200:
        raise RuntimeError(f"CallMeBot HTTP {resp.status_code}: {resp.text[:200]}")
