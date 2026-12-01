"""Load telegram-bot/.env into os.environ on import (no extra dependency).

Imported first by bot.py so every module sees the settings. Real environment
variables (e.g. from docker-compose env_file) take precedence.
"""

import os
from pathlib import Path


def load(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.split(" #", 1)[0].strip().strip('"').strip("'")
        os.environ.setdefault(key.strip(), value)


load(Path(__file__).resolve().parent / ".env")
