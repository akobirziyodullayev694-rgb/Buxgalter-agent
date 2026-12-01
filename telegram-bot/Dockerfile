FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

# ffmpeg converts the voice report to Telegram's OGG/Opus format
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

COPY telegram-bot/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt

# Agent: CLAUDE.md, .claude/skills, .claude/agents, references
COPY . /app
RUN useradd -m bot && mkdir -p /app/workspace && chown -R bot:bot /app/workspace
USER bot

ENV AGENT_DIR=/app
CMD ["python", "telegram-bot/bot.py"]
