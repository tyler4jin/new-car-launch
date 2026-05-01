from __future__ import annotations

from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.state import TASK_STATE


def system_status(db: Session, scheduler_running: bool):
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    return {
        "database": "ok" if db_ok else "error",
        "scheduler": "running" if scheduler_running else "stopped",
        "last_collect_run": TASK_STATE["last_collect_run"],
        "last_collect_inserted": TASK_STATE["last_collect_inserted"],
        "last_digest_run": TASK_STATE["last_digest_run"],
        "last_digest_date": TASK_STATE["last_digest_date"],
        "checked_at": datetime.now().isoformat(),
    }
