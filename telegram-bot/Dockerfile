FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY telegram-bot/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt

# Agent: CLAUDE.md, .claude/skills, .claude/agents, references
COPY . /app
RUN useradd -m bot && mkdir -p /app/workspace && chown -R bot:bot /app/workspace
USER bot

ENV AGENT_DIR=/app
CMD ["python", "telegram-bot/bot.py"]
