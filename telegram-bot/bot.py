"""Buxgalter AI agent — Telegram bot (Uzbek / Russian / English).

Users send text, voice, Excel/CSV/PDF files or photos; the bot runs the Buxgalter
agent (Claude Agent SDK, with this repository's CLAUDE.md and .claude/skills loaded)
and replies with the answer plus any report files the agent produced.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import time
from datetime import time as dtime
from pathlib import Path
from zoneinfo import ZoneInfo

import envload  # noqa: F401  (must be first: loads .env)
import callme
import stt
import tts
from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query
from i18n import COMMANDS, LANG_FULL, LANG_NAMES, LANGS, from_telegram, t
from telegram import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CallbackQueryHandler,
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
MODEL = os.environ.get("CLAUDE_MODEL") or "sonnet"  # default to the cheaper model; "opus" costs several times more
MAX_BUDGET_USD = float(os.environ.get("MAX_BUDGET_USD", "0.5"))  # per request
MAX_TURNS = int(os.environ.get("MAX_TURNS", "40"))
MAX_FILE_MB = 20  # Telegram bot API download limit
SESSIONS_FILE = WORK_ROOT / "sessions.json"
LANGS_FILE = WORK_ROOT / "langs.json"
DAILY_FILE = WORK_ROOT / "daily.json"  # chat_id -> "on"
CALLS_FILE = WORK_ROOT / "calls.json"  # chat_id -> Telegram @username for CallMeBot
PUBLIC_DIR = WORK_ROOT / "public"  # MP3s served to CallMeBot (random names, deleted after 1 h)
TZ = ZoneInfo(os.environ.get("BOT_TIMEZONE", "Asia/Tashkent"))
DAILY_TIME = os.environ.get("DAILY_REPORT_TIME", "21:00")  # HH:MM in BOT_TIMEZONE
TG_LIMIT = 4000

logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)
log = logging.getLogger("buxgalter-bot")
# httpx logs every request URL, and Telegram URLs contain the bot token.
for _name in ("httpx", "httpcore", "telegram.ext.Application"):
    logging.getLogger(_name).setLevel(logging.WARNING)

TELEGRAM_RULES = """
## Telegram mode
You are answering through a Telegram bot.

### Language
- You are fluent in Uzbek, Russian and English. **Reply in the language of the user's
  latest message.** If the message mixes languages or is unclear (e.g. only numbers or
  a file), reply in {lang_full}.
- Uzbek: use Latin script by default; if the user writes in Uzbek Cyrillic, reply in Cyrillic.
- Use the standard accounting terms of that language (e.g. ru: проводка, НДС, МСФО,
  счёт-фактура; uz: provodka, QQS, hisob-faktura; en: journal entry, VAT, IFRS).
- Name Excel files and sheet/column headers in the same language as your reply.

### Business profile
- The client's business profile is `{profile}`. Read it first if it exists. If it does not
  exist and the request is substantive, ask at most 5 short questions and save the answers
  there (see "Target clients" in CLAUDE.md). Keep it updated.

### Business ledger (daftar)
- Keep the business's records in the Excel file `{ledger}` with sheets Sotuvlar (sales),
  Xaridlar (purchases), Atirlar/Tovarlar (products and stock) and Xarajatlar (expenses).
  Create it with openpyxl if it does not exist; name sheets and columns in the user's language.
- When the user reports a sale, purchase, return or expense (often by voice: "bugun Aliga
  2 ta Chanel sotdim, 300 mingdan, Click"), append a row with today's date unless they say
  another, then confirm in one short line (what was recorded and the day's running total).
  If a key figure (quantity, price, product) is missing or unclear, ask before recording.
- Product names must match existing ones: if a name is close to an existing product, ask
  whether it is the same one instead of creating a duplicate.
- Never delete or overwrite rows without the user's explicit confirmation.

### Files and format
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


# ---------------------------------------------------------------- storage helpers
def _load(path: Path) -> dict[str, str]:
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _store(path: Path, key: int, value: str | None) -> None:
    data = _load(path)
    if value:
        data[str(key)] = value
    else:
        data.pop(str(key), None)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))


def load_sessions() -> dict[str, str]:
    return _load(SESSIONS_FILE)


def save_session(chat_id: int, session_id: str | None) -> None:
    _store(SESSIONS_FILE, chat_id, session_id)


def user_lang(update: Update) -> str:
    """Saved choice, else the user's Telegram app language, else Uzbek."""
    user = update.effective_user
    if not user:
        return from_telegram(None)
    saved = _load(LANGS_FILE).get(str(user.id))
    return saved if saved in LANGS else from_telegram(user.language_code)


def set_user_lang(user_id: int, lang: str) -> None:
    _store(LANGS_FILE, user_id, lang)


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
async def run_agent(chat_id: int, prompt: str, lang: str) -> tuple[str, list[Path]]:
    workdir, inbox, outbox = chat_dirs(chat_id)
    before = {p: p.stat().st_mtime for p in outbox.iterdir()}
    session_id = load_sessions().get(str(chat_id))
    rules = TELEGRAM_RULES.format(
        inbox=inbox, outbox=outbox, workdir=workdir, lang_full=LANG_FULL[lang],
        profile=workdir / "profile.md", ledger=workdir / "hisob.xlsx",
    )

    def make_options(resume: str | None) -> ClaudeAgentOptions:
        return ClaudeAgentOptions(
            cwd=str(AGENT_DIR),
            setting_sources=["project"],  # loads CLAUDE.md and .claude/agents
            skills="all",  # all skills in .claude/skills
            system_prompt={"type": "preset", "preset": "claude_code", "append": rules},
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
        return t("no_answer", lang), []
    save_session(chat_id, result.session_id)
    log.info(
        "chat=%s lang=%s turns=%s cost=$%.4f error=%s",
        chat_id, lang, result.num_turns, result.total_cost_usd or 0, result.is_error,
    )

    text = result.result or ""
    if result.is_error and not text:
        text = t("error", lang, err=result.subtype)
    new_files = [
        p for p in outbox.iterdir()
        if p.is_file() and (p not in before or p.stat().st_mtime > before[p])
    ]
    return text, sorted(new_files)


async def handle_request(update: Update, context: ContextTypes.DEFAULT_TYPE, prompt: str) -> None:
    chat_id = update.effective_chat.id
    lang = user_lang(update)
    lock = _locks.setdefault(chat_id, asyncio.Lock())
    if lock.locked():
        await update.message.reply_text(t("busy", lang))
        return
    async with lock:
        stop = asyncio.Event()
        typing = asyncio.create_task(keep_typing(context.bot, chat_id, stop))
        try:
            text, files = await run_agent(chat_id, prompt, lang)
        except Exception as exc:  # noqa: BLE001
            log.exception("agent failed")
            text, files = t("error", lang, err=type(exc).__name__), []
        finally:
            stop.set()
            await typing
    for part in split_text(text) or [t("done", lang)]:
        await update.message.reply_text(part)
    for path in files:
        with path.open("rb") as fh:
            await update.message.reply_document(document=fh, filename=path.name)


# ---------------------------------------------------------------- handlers
def lang_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(LANG_NAMES[code], callback_data=f"lang:{code}") for code in LANGS]]
    )


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = user_lang(update)
    if not allowed(update):
        await update.message.reply_text(t("no_access", lang, id=update.effective_user.id))
        return
    await update.message.reply_text(t("start", lang), reply_markup=lang_keyboard())


async def cmd_lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        return
    await update.message.reply_text(t("choose_lang", user_lang(update)), reply_markup=lang_keyboard())


async def on_lang_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    code = (q.data or "").removeprefix("lang:")
    if not allowed(update) or code not in LANGS:
        await q.answer()
        return
    set_user_lang(update.effective_user.id, code)
    await q.answer(LANG_NAMES[code])
    await q.message.reply_text(t("lang_set", code))


async def cmd_new(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        return
    save_session(update.effective_chat.id, None)
    await update.message.reply_text(t("new", user_lang(update)))


async def cmd_files(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        return
    _, inbox, outbox = chat_dirs(update.effective_chat.id)
    ins = "\n".join(f"• {p.name}" for p in sorted(inbox.iterdir()) if p.is_file()) or "—"
    outs = "\n".join(f"• {p.name}" for p in sorted(outbox.iterdir()) if p.is_file()) or "—"
    await update.message.reply_text(t("files", user_lang(update), ins=ins, outs=outs))


async def cmd_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(t("id", user_lang(update), id=update.effective_user.id))


async def cmd_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        return
    workdir, _, _ = chat_dirs(update.effective_chat.id)
    profile = workdir / "profile.md"
    if profile.exists():
        prompt = (f"Show the user their saved business profile from {profile} in short form "
                  "and ask whether anything needs to change.")
    else:
        prompt = ("Start the business profile interview: ask the key questions (legal form, "
                  "activity/industry, tax regime, number of employees, accounting software and "
                  f"banks) in one short message. Save the answers later to {profile}.")
    await handle_request(update, context, prompt)


async def cmd_report(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        return
    period = " ".join(context.args) if context.args else "the last full month"
    prompt = (f"Prepare the monthly owner report (SMB pack from CLAUDE.md) for {period}, "
              "using the files in the inbox and the business profile. If key data is missing, "
              "list exactly which files you need (e.g. bank statement, sales export) instead of guessing.")
    await handle_request(update, context, prompt)


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        await update.message.reply_text(t("no_access_short", user_lang(update)))
        return
    await handle_request(update, context, update.message.text)


async def on_file(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = user_lang(update)
    if not allowed(update):
        await update.message.reply_text(t("no_access_short", lang))
        return
    msg = update.message
    _, inbox, _ = chat_dirs(update.effective_chat.id)
    if msg.document:
        tg_file, name, size = msg.document, msg.document.file_name or "document", msg.document.file_size
    else:  # photo: take the largest size
        tg_file = msg.photo[-1]
        name, size = f"photo_{int(time.time())}.jpg", tg_file.file_size
    if size and size > MAX_FILE_MB * 1024 * 1024:
        await msg.reply_text(t("too_big", lang, mb=MAX_FILE_MB))
        return
    path = inbox / safe_name(name)
    file = await tg_file.get_file()
    await file.download_to_drive(custom_path=path)
    caption = (msg.caption or "").strip()
    prompt = (
        f"The user sent a new file: {path}\n"
        + (f"User's note: {caption}" if caption else
           "No note: read the file, identify what it is and act as the accountant "
           "(journal entries, analysis or report). If unclear, ask one short question.")
    )
    await handle_request(update, context, prompt)


async def on_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = user_lang(update)
    if not allowed(update):
        await update.message.reply_text(t("no_access_short", lang))
        return
    msg = update.message
    if not stt.is_configured():
        await msg.reply_text(t("stt_off", lang))
        return
    media = msg.voice or msg.audio or msg.video_note
    if media.file_size and media.file_size > MAX_FILE_MB * 1024 * 1024:
        await msg.reply_text(t("too_big", lang, mb=MAX_FILE_MB))
        return
    _, inbox, _ = chat_dirs(update.effective_chat.id)
    voice_dir = inbox / "voice"
    voice_dir.mkdir(exist_ok=True)
    ext = ".mp4" if msg.video_note else ".ogg"
    path = voice_dir / f"voice_{int(time.time())}{ext}"
    await (await media.get_file()).download_to_drive(custom_path=path)
    await context.bot.send_chat_action(update.effective_chat.id, ChatAction.TYPING)
    try:
        text = await stt.transcribe(path, lang)
    except Exception as exc:  # noqa: BLE001
        log.warning("STT failed: %s", exc)
        await msg.reply_text(t("stt_fail", lang, err=exc))
        return
    finally:
        path.unlink(missing_ok=True)  # don't keep voice recordings
    await msg.reply_text(t("heard", lang, text=text))
    await handle_request(
        update, context,
        "The user sent a voice message (automatic transcription, may contain small errors; "
        f"if a number or name looks wrong, ask to confirm):\n{text}",
    )


# ---------------------------------------------------------------- daily report
DAILY_PROMPT = (
    "It is the scheduled evening report. From the ledger, summarise TODAY for the owner in "
    "plain words, 3-5 short sentences, no tables or symbols (it will also be read aloud): "
    "revenue, number of orders, profit, best-selling product, stock that is running low, and "
    "anything unusual. If nothing was recorded today, say so. End by asking whether there were "
    "other sales or expenses today that are not recorded yet. Do not create files."
)


def chat_lang(chat_id: int) -> str:
    saved = _load(LANGS_FILE).get(str(chat_id))
    return saved if saved in LANGS else from_telegram(None)


async def send_daily_report(bot, chat_id: int) -> None:
    lock = _locks.setdefault(chat_id, asyncio.Lock())
    if lock.locked():
        return
    lang = chat_lang(chat_id)
    async with lock:
        try:
            text, _ = await run_agent(chat_id, DAILY_PROMPT, lang)
        except Exception:  # noqa: BLE001
            log.exception("daily report failed for chat %s", chat_id)
            return
    await bot.send_message(chat_id, t("daily_title", lang))
    for part in split_text(text):
        await bot.send_message(chat_id, part)
    if tts.is_configured():
        try:
            path = await tts.synthesize(text, lang)
            with path.open("rb") as fh:
                if path.suffix == ".ogg":
                    await bot.send_voice(chat_id, voice=fh)
                else:
                    await bot.send_audio(chat_id, audio=fh, filename="hisobot.wav")
        except Exception as exc:  # noqa: BLE001 — voice is a bonus, text already sent
            log.warning("TTS failed for chat %s: %s", chat_id, exc)
    await place_call(bot, chat_id, text, lang)


async def place_call(bot, chat_id: int, text: str, lang: str) -> None:
    username = _load(CALLS_FILE).get(str(chat_id))
    if not username or not callme.is_configured():
        return
    try:
        await callme.call_with_report(PUBLIC_DIR, username, text, lang)
    except Exception as exc:  # noqa: BLE001
        log.warning("call failed for chat %s: %s", chat_id, exc)
        await bot.send_message(chat_id, t("call_failed", lang, err=exc))


async def daily_job(context: ContextTypes.DEFAULT_TYPE) -> None:
    for chat_id, state in _load(DAILY_FILE).items():
        if state == "on":
            await send_daily_report(context.bot, int(chat_id))


async def cmd_daily(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        return
    lang, chat_id = user_lang(update), update.effective_chat.id
    arg = (context.args[0].lower() if context.args else "")
    if arg in ("now", "hozir", "сейчас"):
        await send_daily_report(context.bot, chat_id)
        return
    turn_on = _load(DAILY_FILE).get(str(chat_id)) != "on" if arg not in ("on", "off") else arg == "on"
    _store(DAILY_FILE, chat_id, "on" if turn_on else None)
    await update.message.reply_text(
        t("daily_on", lang, time=DAILY_TIME) if turn_on else t("daily_off", lang)
    )


async def cmd_call(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        return
    lang, chat_id = user_lang(update), update.effective_chat.id
    if not callme.is_configured():
        await update.message.reply_text(t("call_not_setup", lang))
        return
    arg = context.args[0] if context.args else ""
    if arg.lower() == "off":
        _store(CALLS_FILE, chat_id, None)
        await update.message.reply_text(t("call_off", lang))
        return
    if arg.lower() == "test":
        if not _load(CALLS_FILE).get(str(chat_id)):
            await update.message.reply_text(t("call_need_user", lang))
            return
        await place_call(context.bot, chat_id, t("call_test_text", lang), lang)
        return
    username = arg or (update.effective_user.username or "")
    if not username:
        await update.message.reply_text(t("call_need_user", lang))
        return
    _store(CALLS_FILE, chat_id, username.lstrip("@"))
    await update.message.reply_text(t("call_on", lang, user="@" + username.lstrip("@"), time=DAILY_TIME))


async def post_init(app: Application) -> None:
    """Show the command menu in the user's Telegram app language."""
    for code, cmds in COMMANDS.items():
        await app.bot.set_my_commands([BotCommand(c, d) for c, d in cmds], language_code=code)
    await app.bot.set_my_commands([BotCommand(c, d) for c, d in COMMANDS["uz"]])  # default


def main() -> None:
    if not ALLOWED_USER_IDS:
        log.warning("ALLOWED_USER_IDS is empty: nobody can use the bot. Send /id to the bot to get your ID.")
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    app = (
        Application.builder().token(BOT_TOKEN).concurrent_updates(True).post_init(post_init).build()
    )
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("new", cmd_new))
    app.add_handler(CommandHandler("files", cmd_files))
    app.add_handler(CommandHandler("lang", cmd_lang))
    app.add_handler(CommandHandler("profile", cmd_profile))
    app.add_handler(CommandHandler("report", cmd_report))
    app.add_handler(CommandHandler("daily", cmd_daily))
    app.add_handler(CommandHandler("call", cmd_call))
    if callme.PUBLIC_BASE_URL:
        callme.start_media_server(PUBLIC_DIR)
    hour, minute = (int(x) for x in DAILY_TIME.split(":"))
    app.job_queue.run_daily(daily_job, time=dtime(hour, minute, tzinfo=TZ), name="daily-report")
    app.add_handler(CommandHandler("id", cmd_id))
    app.add_handler(CallbackQueryHandler(on_lang_button, pattern=r"^lang:"))
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO | filters.VIDEO_NOTE, on_voice))
    app.add_handler(MessageHandler(filters.Document.ALL | filters.PHOTO, on_file))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    log.info("Buxgalter bot started (agent dir: %s)", AGENT_DIR)
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
