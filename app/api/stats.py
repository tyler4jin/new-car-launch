from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.stats_repository import StatsRepository
from app.services.system_service import system_status
from app.tasks.scheduler import scheduler

router = APIRouter(prefix="/api", tags=["stats"])


@router.get("/stats/categories")
def stats_categories(db: Session = Depends(get_db)):
    breakdown = StatsRepository(db).category_counts()
    return {
        "code": 0,
        "message": "ok",
        "data": {"summary": {"total_categories": len(breakdown)}, "breakdown": breakdown, "generated_at": datetime.now().isoformat()},
    }


@router.get("/stats/sources")
def stats_sources(db: Session = Depends(get_db)):
    breakdown = StatsRepository(db).source_counts()
    return {
        "code": 0,
        "message": "ok",
        "data": {"summary": {"total_sources": len(breakdown)}, "breakdown": breakdown, "generated_at": datetime.now().isoformat()},
    }


@router.get("/dashboard/overview")
def dashboard_overview(db: Session = Depends(get_db)):
    stats = StatsRepository(db)
    return {
        "code": 0,
        "message": "ok",
        "data": {
            "cards": stats.summary_counts(),
            "category_breakdown": stats.category_counts(),
            "source_breakdown": stats.source_counts(),
            "latest_articles": [
                {
                    "id": row.id,
                    "title": row.title,
                    "title_cn": row.title_cn,
                    "category": row.category,
                    "published_date": row.published_date.isoformat(),
                    "source_name": row.source_name,
                    "total_score": row.total_score,
                }
                for row in stats.latest_articles(limit=8)
            ],
            "recent_digests": [
                {
                    "digest_date": row.digest_date.isoformat(),
                    "candidate_count": row.candidate_count,
                    "selected_count": row.selected_count,
                    "generated_at": row.generated_at.isoformat(),
                }
                for row in stats.latest_digests(limit=8)
            ],
        },
    }


@router.get("/system/status")
def status(db: Session = Depends(get_db)):
    return {"code": 0, "message": "ok", "data": system_status(db, scheduler_running=scheduler.running)}
