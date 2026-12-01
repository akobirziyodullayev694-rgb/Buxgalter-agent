@echo off
chcp 65001 >nul
title Buxgalter bot
cd /d "%~dp0"

echo ============================================
echo   Buxgalter AI agent - Telegram bot
echo ============================================
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo [!] Python topilmadi.
  echo     https://www.python.org/downloads/ dan yuklab o'rnating.
  echo     O'rnatishda "Add python.exe to PATH" belgisini ALBATTA qo'ying.
  start https://www.python.org/downloads/
  pause
  exit /b 1
)

where git >nul 2>nul
if errorlevel 1 (
  echo [!] Git for Windows topilmadi - agent ishlashi uchun kerak.
  echo     https://git-scm.com/download/win dan yuklab o'rnating, keyin shu faylni qayta oching.
  start https://git-scm.com/download/win
  pause
  exit /b 1
)

if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo [i] .env fayli yaratildi va Bloknotda ochiladi.
  echo     TELEGRAM_BOT_TOKEN, ANTHROPIC_API_KEY va ALLOWED_USER_IDS ni yozing,
  echo     saqlang ^(Ctrl+S^), Bloknotni yoping va shu faylni qayta ishga tushiring.
  notepad ".env"
  pause
  exit /b 0
)

if not exist ".venv" (
  echo [i] Birinchi ishga tushirish: kutubxonalar o'rnatilmoqda ^(2-5 daqiqa^)...
  python -m venv .venv
)
call ".venv\Scripts\activate.bat"
python -m pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
if errorlevel 1 (
  echo [!] Kutubxonalarni o'rnatib bo'lmadi. Internetni tekshirib, qayta urinib ko'ring.
  pause
  exit /b 1
)

rem Avval ochiq qolgan eski bot nusxalarini to'xtatamiz (Telegram bitta nusxaga ruxsat beradi)
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and $_.CommandLine -like '*bot.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }" >nul 2>nul
timeout /t 2 /nobreak >nul

echo.
echo [OK] Bot ishga tushdi. Telegram'da botingizga /start yozing.
echo      To'xtatish: shu oynani yoping. Kompyuter o'chsa, bot ham to'xtaydi.
echo.
python bot.py
pause
