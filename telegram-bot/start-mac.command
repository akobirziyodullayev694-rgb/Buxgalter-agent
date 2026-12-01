#!/bin/bash
# Buxgalter AI agent - Telegram bot (macOS). Double-click in Finder to run.
cd "$(dirname "$0")" || exit 1

echo "============================================"
echo "  Buxgalter AI agent - Telegram bot"
echo "============================================"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[!] Python topilmadi. https://www.python.org/downloads/ dan o'rnating."
  open "https://www.python.org/downloads/"
  read -r -p "Enter bosing..."
  exit 1
fi

if [ ! -f .env ]; then
  cp .env.example .env
  echo "[i] .env fayli yaratildi va TextEdit'da ochiladi."
  echo "    TELEGRAM_BOT_TOKEN, ANTHROPIC_API_KEY va ALLOWED_USER_IDS ni yozing,"
  echo "    saqlang va shu faylni qayta ishga tushiring."
  open -e .env
  read -r -p "Enter bosing..."
  exit 0
fi

if [ ! -d .venv ]; then
  echo "[i] Birinchi ishga tushirish: kutubxonalar o'rnatilmoqda (2-5 daqiqa)..."
  python3 -m venv .venv
fi
source .venv/bin/activate
python -m pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt || { echo "[!] O'rnatib bo'lmadi."; read -r -p "Enter..."; exit 1; }

command -v ffmpeg >/dev/null 2>&1 || echo "[i] ffmpeg yo'q: ovozli xabar WAV bo'lib keladi (brew install ffmpeg bilan tuzatiladi)."

echo
echo "[OK] Bot ishga tushdi. Telegram'da botingizga /start yozing. To'xtatish: Ctrl+C"
python bot.py
