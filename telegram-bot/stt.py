"""Speech-to-text for Telegram voice messages.

Providers (set STT_PROVIDER):
- "aisha"  — Aisha AI, Uzbek-first STT with uz/ru/en (https://aisha.group). Needs AISHA_API_KEY.
- "openai" — OpenAI gpt-transcribe. Needs OPENAI_API_KEY.
"""

from __future__ import annotations

import os
from pathlib import Path

import httpx

STT_PROVIDER = os.environ.get("STT_PROVIDER", "aisha").lower()
STT_LANGUAGE = os.environ.get("STT_LANGUAGE", "uz")  # fallback when the user language is unknown
SUPPORTED = ("uz", "ru", "en")
TIMEOUT = httpx.Timeout(120.0, connect=15.0)

# Accounting vocabulary helps the recogniser with domain terms.
KEYWORDS = ["QQS", "IFRS", "provodka", "debet", "kredit", "hisob-faktura", "aylanma",
            "ish haqi", "foyda solig'i", "balans", "1C", "so'm",
            "НДС", "МСФО", "проводка", "счёт-фактура", "сальдо", "VAT", "journal entry"]
PROMPTS = {
    "uz": "Buxgalteriya va soliq haqida ovozli xabar.",
    "ru": "Голосовое сообщение о бухгалтерии и налогах.",
    "en": "A voice message about accounting and taxes.",
}


class STTError(RuntimeError):
    pass


def is_configured() -> bool:
    if STT_PROVIDER == "aisha":
        return bool(os.environ.get("AISHA_API_KEY"))
    if STT_PROVIDER == "openai":
        return bool(os.environ.get("OPENAI_API_KEY"))
    return False


async def transcribe(path: Path, lang: str | None = None) -> str:
    """Transcribe a voice file. `lang` is the user's expected language (uz/ru/en)."""
    lang = lang if lang in SUPPORTED else STT_LANGUAGE
    if STT_PROVIDER == "aisha":
        return await _aisha(path, lang)
    if STT_PROVIDER == "openai":
        return await _openai(path, lang)
    raise STTError(f"Unknown STT_PROVIDER: {STT_PROVIDER}")


async def _aisha(path: Path, lang: str) -> str:
    """POST /api/v1/stt/post/ (sync). Form: audio, language. Response: {"transcript": ...}."""
    key = os.environ["AISHA_API_KEY"]
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        with path.open("rb") as fh:
            resp = await client.post(
                "https://back.aisha.group/api/v1/stt/post/",
                headers={"X-Api-Key": key},
                files={"audio": (path.name, fh, "audio/ogg")},
                data={"language": lang},
            )
    if resp.status_code == 402:
        raise STTError("Aisha balansida mablag' yetarli emas")
    if resp.status_code != 200:
        raise STTError(f"Aisha STT HTTP {resp.status_code}: {resp.text[:200]}")
    text = (resp.json().get("transcript") or "").strip()
    if not text:
        raise STTError("Ovozdan matn ajratilmadi")
    return text


async def _openai(path: Path, lang: str) -> str:
    """POST /v1/audio/transcriptions with gpt-transcribe. Response: {"text": ...}."""
    key = os.environ["OPENAI_API_KEY"]
    model = os.environ.get("OPENAI_STT_MODEL", "gpt-transcribe")
    base = {"model": model, "prompt": PROMPTS[lang]}
    # expected language first, then the other two (users often mix uz/ru/en)
    hints = {"languages[]": [lang] + [x for x in SUPPORTED if x != lang], "keywords[]": KEYWORDS}

    async def post(fields: dict) -> httpx.Response:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            with path.open("rb") as fh:
                return await client.post(
                    "https://api.openai.com/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {key}"},
                    files={"file": (path.name, fh, "audio/ogg")},
                    data=fields,
                )

    resp = await post({**base, **hints})
    if resp.status_code == 400:  # e.g. a language/keyword hint not accepted — retry plain
        resp = await post(base)
    if resp.status_code != 200:
        raise STTError(f"OpenAI STT HTTP {resp.status_code}: {resp.text[:200]}")
    text = (resp.json().get("text") or "").strip()
    if not text:
        raise STTError("Ovozdan matn ajratilmadi")
    return text
