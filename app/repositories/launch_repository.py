from __future__ import annotations

from datetime import date, datetime, timedelta

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.entities import ResearchArticle


class ArticleRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_articles(
        self,
        page: int,
        page_size: int,
        keyword: str | None,
        category: str | None,
        source: str | None,
        start_date: date | None,
        end_date: date | None,
        sort_by: str,
        sort_order: str,
    ):
        q = select(ResearchArticle)
        if keyword:
            like = f"%{keyword.strip()}%"
            q = q.where(or_(ResearchArticle.title.ilike(like), ResearchArticle.title_cn.ilike(like)))
        if category:
            q = q.where(ResearchArticle.category == category)
        if source:
            q = q.where(ResearchArticle.source_name == source)
        if start_date:
            q = q.where(ResearchArticle.published_date >= start_date)
        if end_date:
            q = q.where(ResearchArticle.published_date <= end_date)

        total = self.db.scalar(select(func.count()).select_from(q.subquery())) or 0

        sortable = {
            "published_date": ResearchArticle.published_date,
            "total_score": ResearchArticle.total_score,
            "collected_at": ResearchArticle.collected_at,
            "source_name": ResearchArticle.source_name,
            "title": ResearchArticle.title,
        }
        col = sortable.get(sort_by, ResearchArticle.published_date)
        q = q.order_by(col.asc() if sort_order.lower() == "asc" else col.desc())
        q = q.offset((page - 1) * page_size).limit(page_size)
        rows = self.db.scalars(q).all()
        return rows, total

    def get_article(self, article_id: str) -> ResearchArticle | None:
        return self.db.get(ResearchArticle, article_id)

    def list_recent_articles(self, limit: int = 10):
        return self.db.scalars(
            select(ResearchArticle)
            .order_by(ResearchArticle.published_date.desc(), ResearchArticle.total_score.desc())
            .limit(limit)
        ).all()

    def list_articles_for_digest(self, digest_date: date, window_days: int = 30):
        begin = digest_date - timedelta(days=max(window_days, 1))
        return self.db.scalars(
            select(ResearchArticle)
            .where(
                ResearchArticle.published_date >= begin,
                ResearchArticle.published_date <= digest_date,
            )
            .order_by(ResearchArticle.total_score.desc(), ResearchArticle.published_date.desc())
        ).all()

    def count_articles(self) -> int:
        return self.db.scalar(select(func.count()).select_from(ResearchArticle)) or 0

    def max_collected_at(self) -> datetime | None:
        return self.db.scalar(select(func.max(ResearchArticle.collected_at)))

    def list_source_names(self):
        rows = self.db.execute(select(ResearchArticle.source_name).distinct().order_by(ResearchArticle.source_name.asc())).all()
        return [name for (name,) in rows if name]
