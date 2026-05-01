from __future__ import annotations

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "autotech_frontier.db"
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
DEFAULT_DAILY_TARGET = 10
APP_TIMEZONE = "Asia/Shanghai"
