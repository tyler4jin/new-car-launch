from __future__ import annotations

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.entities import DailyDigest, DailyDigestItem, ResearchArticle


class StatsRepository:
    def __init__(self, db: Session):
        self.db = db

    def category_counts(self):
        rows = self.db.execute(
            select(ResearchArticle.category, func.count(ResearchArticle.id))
            .group_by(ResearchArticle.category)
            .order_by(func.count(ResearchArticle.id).desc())
        ).all()
        return [{"category": category, "count": count} for category, count in rows]

    def source_counts(self):
        rows = self.db.execute(
            select(ResearchArticle.source_name, func.count(ResearchArticle.id))
            .group_by(ResearchArticle.source_name)
            .order_by(func.count(ResearchArticle.id).desc())
        ).all()
        return [{"source": source, "count": count} for source, count in rows]

    def latest_articles(self, limit: int = 8):
        return self.db.scalars(
            select(ResearchArticle)
            .order_by(ResearchArticle.published_date.desc(), ResearchArticle.total_score.desc())
            .limit(limit)
        ).all()

    def latest_digests(self, limit: int = 8):
        return self.db.scalars(select(DailyDigest).order_by(DailyDigest.digest_date.desc()).limit(limit)).all()

    def summary_counts(self):
        total_articles = self.db.scalar(select(func.count()).select_from(ResearchArticle)) or 0
        today = date.today()
        today_selected = self.db.scalar(
            select(func.count())
            .select_from(DailyDigestItem)
            .join(DailyDigest, DailyDigest.id == DailyDigestItem.digest_id)
            .where(DailyDigest.digest_date == today)
        ) or 0
        covered_categories = self.db.scalar(select(func.count(func.distinct(ResearchArticle.category)))) or 0
        latest_collect = self.db.scalar(select(func.max(ResearchArticle.collected_at)))
        return {
            "total_articles": total_articles,
            "today_selected": today_selected,
            "covered_categories": covered_categories,
            "latest_collect_at": latest_collect.isoformat() if latest_collect else None,
        }
