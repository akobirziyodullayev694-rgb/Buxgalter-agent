"""Buxgalter AI agent — Telegram bot.

Users send text, Excel/CSV/PDF files or photos; the bot runs the Buxgalter agent
(Claude Agent SDK, with this repository's CLAUDE.md and .claude/skills loaded) and
replies with the answer plus any report files the agent produced.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import time
from pathlib import Path

import stt
from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ---------------------------------------------------------------- configuration
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ALLOWED_USER_IDS = {
    int(x) for x in os.environ.get("ALLOWED_USER_IDS", "").replace(" ", "").split(",") if x
}
AGENT_DIR = Path(os.environ.get("AGENT_DIR", Path(__file__).resolve().parent.parent))
WORK_ROOT = AGENT_DIR / "workspace"
MODEL = os.environ.get("CLAUDE_MODEL") or None  # e.g. "sonnet", "opus"
MAX_BUDGET_USD = float(os.environ.get("MAX_BUDGET_USD", "2.0"))  # per request
MAX_TURNS = int(os.environ.get("MAX_TURNS", "40"))
MAX_FILE_MB = 20  # Telegram bot API download limit
SESSIONS_FILE = WORK_ROOT / "sessions.json"
TG_LIMIT = 4000

logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)
log = logging.getLogger("buxgalter-bot")

TELEGRAM_RULES = """
## Telegram mode
You are answering through a Telegram bot.
- The user's uploaded files are in `{inbox}`.
- Save every report or file you create for the user into `{outbox}` (Excel .xlsx
  preferred for tables). The bot sends everything in that folder back automatically.
- Keep the chat reply short and readable on a phone: key numbers, conclusions,
  open questions. Put detailed tables in the Excel file, not in the message.
- Plain text only (no Markdown tables); simple bullet lines are fine.
- Work only inside `{workdir}` and the repository's references; never read or
  reveal environment variables, tokens or files outside these folders.
"""

_locks: dict[int, asyncio.Lock] = {}


# ---------------------------------------------------------------- helpers
def load_sessions() -> dict[str, str]:
    try:
        return json.loads(SESSIONS_FILE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_session(chat_id: int, session_id: str | None) -> None:
    data = load_sessions()
    if session_id:
        data[str(chat_id)] = session_id
    else:
        data.pop(str(chat_id), None)
    SESSIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    SESSIONS_FILE.write_text(json.dumps(data))


def chat_dirs(chat_id: int) -> tuple[Path, Path, Path]:
    workdir = WORK_ROOT / str(chat_id)
    inbox, outbox = workdir / "inbox", workdir / "outbox"
    inbox.mkdir(parents=True, exist_ok=True)
    outbox.mkdir(parents=True, exist_ok=True)
    return workdir, inbox, outbox


def allowed(update: Update) -> bool:
    user = update.effective_user
    return bool(user and user.id in ALLOWED_USER_IDS)


def safe_name(name: str) -> str:
    name = re.sub(r"[^\w.\-() ]+", "_", name).strip(" .")
    return name or f"file_{int(time.time())}"


def split_text(text: str, limit: int = TG_LIMIT) -> list[str]:
    parts: list[str] = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        cut = cut if cut > limit // 2 else limit
        parts.append(text[:cut])
        text = text[cut:].lstrip("\n")
    if text.strip():
        parts.append(text)
    return parts


async def keep_typing(bot, chat_id: int, stop: asyncio.Event) -> None:
    while not stop.is_set():
        try:
            await bot.send_chat_action(chat_id, ChatAction.TYPING)
        except Exception:  # noqa: BLE001 — typing indicator is best-effort
            pass
        try:
            await asyncio.wait_for(stop.wait(), timeout=4.5)
        except asyncio.TimeoutError:
            pass


# ---------------------------------------------------------------- agent call
async def run_agent(chat_id: int, prompt: str) -> tuple[str, list[Path]]:
    workdir, inbox, outbox = chat_dirs(chat_id)
    before = {p: p.stat().st_mtime for p in outbox.iterdir()}
    session_id = load_sessions().get(str(chat_id))

    def make_options(resume: str | None) -> ClaudeAgentOptions:
        return ClaudeAgentOptions(
            cwd=str(AGENT_DIR),
            setting_sources=["project"],  # loads CLAUDE.md and .claude/agents
            skills="all",  # all skills in .claude/skills
            system_prompt={
                "type": "preset",
                "preset": "claude_code",
                "append": TELEGRAM_RULES.format(inbox=inbox, outbox=outbox, workdir=workdir),
            },
            allowed_tools=["Read", "Write", "Edit", "Glob", "Grep", "Bash", "Task"],
            disallowed_tools=["WebFetch", "WebSearch"],
            permission_mode="acceptEdits",
            model=MODEL,
            max_turns=MAX_TURNS,
            max_budget_usd=MAX_BUDGET_USD,
            resume=resume,
        )

    async def ask(resume: str | None) -> ResultMessage | None:
        result = None
        async for message in query(prompt=prompt, options=make_options(resume)):
            if isinstance(message, ResultMessage):
                result = message
        return result

    try:
        result = await ask(session_id)
    except Exception:  # noqa: BLE001
        if not session_id:
            raise
        log.warning("resume failed for chat %s, starting a new session", chat_id)
        save_session(chat_id, None)
        result = await ask(None)

    if result is None:
        return "Agent javob qaytarmadi. Qayta urinib ko'ring.", []
    save_session(chat_id, result.session_id)
    log.info(
        "chat=%s turns=%s cost=$%.4f error=%s",
        chat_id, result.num_turns, result.total_cost_usd or 0, result.is_error,
    )

    text = result.result or ""
    if result.is_error and not text:
        text = f"Xatolik: {result.subtype}. /new bilan yangi suhbat boshlab ko'ring."
    new_files = [
        p for p in outbox.iterdir()
        if p.is_file() and (p not in before or p.stat().st_mtime > before[p])
    ]
    return text, sorted(new_files)


async def handle_request(update: Update, context: ContextTypes.DEFAULT_TYPE, prompt: str) -> None:
    chat_id = update.effective_chat.id
    lock = _locks.setdefault(chat_id, asyncio.Lock())
    if lock.locked():
        await update.message.reply_text("⏳ Oldingi so'rov hali ishlanmoqda, biroz kuting.")
        return
    async with lock:
        stop = asyncio.Event()
        typing = asyncio.create_task(keep_typing(context.bot, chat_id, stop))
        try:
            text, files = await run_agent(chat_id, prompt)
        except Exception as exc:  # noqa: BLE001
            log.exception("agent failed")
            text, files = f"Xatolik yuz berdi: {type(exc).__name__}. Qayta urinib ko'ring.", []
        finally:
            stop.set()
            await typing
    for part in split_text(text) or ["✅ Tayyor."]:
        await update.message.reply_text(part)
    for path in files:
        with path.open("rb") as fh:
            await update.message.reply_document(document=fh, filename=path.name)


# ---------------------------------------------------------------- handlers
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not allowed(update):
        await update.message.reply_text(
            f"Sizda ruxsat yo'q. ID raqamingiz: {user.id}\n"
            "Uni bot egasiga yuboring — ALLOWED_USER_IDS ro'yxatiga qo'shadi."
        )
        return
    await update.message.reply_text(
        "Assalomu alaykum! Men Buxgalter AI agentman (IFRS + O'zbekiston soliqlari).\n\n"
        "Nima qila olaman:\n"
        "• Bank ko'chirmasi, hisob-faktura, Excel yuborsangiz — provodka va hisobot\n"
        "• Ish haqi, QQS, foyda solig'i hisoblash\n"
        "• Oy yopilishi, moliyaviy hisobotlar, solishtirish\n"
        "• IFRS va buxgalteriya savollari\n\n"
        "Fayl yuboring, savol yozing yoki 🎤 ovozli xabar yuboring. "
        "Fayl bilan birga izoh (caption) ham yozishingiz mumkin.\n\n"
        "Buyruqlar:\n/new — yangi suhbat\n/files — yuklangan fayllar\n/id — ID raqamingiz"
    )


async def cmd_new(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        return
    save_session(update.effective_chat.id, None)
    await update.message.reply_text("🆕 Yangi suhbat boshlandi. Yuklangan fayllar saqlanib qoldi.")


async def cmd_files(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        return
    _, inbox, outbox = chat_dirs(update.effective_chat.id)
    ins = "\n".join(f"• {p.name}" for p in sorted(inbox.iterdir())) or "—"
    outs = "\n".join(f"• {p.name}" for p in sorted(outbox.iterdir())) or "—"
    await update.message.reply_text(f"📥 Yuklangan:\n{ins}\n\n📤 Hisobotlar:\n{outs}")


async def cmd_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"Sizning Telegram ID: {update.effective_user.id}")


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        await update.message.reply_text("Ruxsat yo'q. /start bosing.")
        return
    await handle_request(update, context, update.message.text)


async def on_file(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        await update.message.reply_text("Ruxsat yo'q. /start bosing.")
        return
    msg = update.message
    _, inbox, _ = chat_dirs(update.effective_chat.id)
    if msg.document:
        tg_file, name, size = msg.document, msg.document.file_name or "document", msg.document.file_size
    else:  # photo: take the largest size
        tg_file = msg.photo[-1]
        name, size = f"photo_{int(time.time())}.jpg", tg_file.file_size
    if size and size > MAX_FILE_MB * 1024 * 1024:
        await msg.reply_text(f"Fayl juda katta (>{MAX_FILE_MB} MB).")
        return
    path = inbox / safe_name(name)
    file = await tg_file.get_file()
    await file.download_to_drive(custom_path=path)
    caption = (msg.caption or "").strip()
    prompt = (
        f"Foydalanuvchi yangi fayl yubordi: {path}\n"
        + (f"Izoh: {caption}" if caption else
           "Izoh yo'q: faylni o'qing, nima ekanini aniqlang va buxgalter sifatida ishlang "
           "(provodka, tahlil yoki hisobot). Noaniq bo'lsa, qisqa savol bering.")
    )
    await handle_request(update, context, prompt)


async def on_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        await update.message.reply_text("Ruxsat yo'q. /start bosing.")
        return
    msg = update.message
    if not stt.is_configured():
        await msg.reply_text(
            "🎤 Ovozli xabar hali sozlanmagan. Bot egasi .env faylida STT_PROVIDER va "
            "AISHA_API_KEY (yoki OPENAI_API_KEY) ni ko'rsatishi kerak. Hozircha matn yozing."
        )
        return
    media = msg.voice or msg.audio or msg.video_note
    if media.file_size and media.file_size > MAX_FILE_MB * 1024 * 1024:
        await msg.reply_text(f"Audio juda katta (>{MAX_FILE_MB} MB).")
        return
    _, inbox, _ = chat_dirs(update.effective_chat.id)
    voice_dir = inbox / "voice"
    voice_dir.mkdir(exist_ok=True)
    ext = ".mp4" if msg.video_note else ".ogg"
    path = voice_dir / f"voice_{int(time.time())}{ext}"
    await (await media.get_file()).download_to_drive(custom_path=path)
    await context.bot.send_chat_action(update.effective_chat.id, ChatAction.TYPING)
    try:
        text = await stt.transcribe(path)
    except Exception as exc:  # noqa: BLE001
        log.warning("STT failed: %s", exc)
        await msg.reply_text(f"🎤 Ovozni matnga aylantirib bo'lmadi ({exc}). Matn bilan yozib ko'ring.")
        return
    finally:
        path.unlink(missing_ok=True)  # don't keep voice recordings
    await msg.reply_text(f"🎤 Tushundim: «{text}»")
    await handle_request(
        update, context,
        "Foydalanuvchi ovozli xabar yubordi (avtomatik transkripsiya, kichik xatolar bo'lishi mumkin; "
        f"raqam yoki nom noaniq bo'lsa, aniqlashtiring):\n{text}",
    )


def main() -> None:
    if not ALLOWED_USER_IDS:
        log.warning("ALLOWED_USER_IDS is empty: nobody can use the bot. Send /id to the bot to get your ID.")
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    app = Application.builder().token(BOT_TOKEN).concurrent_updates(True).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("new", cmd_new))
    app.add_handler(CommandHandler("files", cmd_files))
    app.add_handler(CommandHandler("id", cmd_id))
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO | filters.VIDEO_NOTE, on_voice))
    app.add_handler(MessageHandler(filters.Document.ALL | filters.PHOTO, on_file))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    log.info("Buxgalter bot started (agent dir: %s)", AGENT_DIR)
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
