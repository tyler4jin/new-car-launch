from __future__ import annotations

from datetime import date, datetime

from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import APP_TIMEZONE, DEFAULT_DAILY_TARGET
from app.core.state import TASK_STATE
from app.db.session import SessionLocal
from app.services.collector_service import collect_latest_articles
from app.services.report_service import generate_daily_digest

scheduler = BackgroundScheduler(timezone=APP_TIMEZONE)


def daily_collect_and_digest_job():
    db = SessionLocal()
    try:
        collect_result = collect_latest_articles(db, days_back=14, per_source=30)
        TASK_STATE["last_collect_run"] = datetime.now().isoformat()
        TASK_STATE["last_collect_inserted"] = collect_result["inserted"]

        digest = generate_daily_digest(db, digest_date=date.today(), target_count=DEFAULT_DAILY_TARGET)
        TASK_STATE["last_digest_run"] = datetime.now().isoformat()
        TASK_STATE["last_digest_date"] = digest.digest_date.isoformat() if digest else None
    finally:
        db.close()


def start_scheduler():
    if not scheduler.running:
        scheduler.add_job(
            daily_collect_and_digest_job,
            "cron",
            hour=8,
            minute=15,
            id="daily_collect_and_digest",
            replace_existing=True,
        )
        scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
