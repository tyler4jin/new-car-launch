from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class ResearchArticle(Base):
    __tablename__ = "research_articles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    title: Mapped[str] = mapped_column(String(600), index=True)
    title_cn: Mapped[str] = mapped_column(Text, default="")
    authors: Mapped[str] = mapped_column(Text, default="")
    abstract: Mapped[str] = mapped_column(Text, default="")
    abstract_cn_full: Mapped[str] = mapped_column(Text, default="")
    summary_cn: Mapped[str] = mapped_column(Text, default="")
    engineering_takeaway: Mapped[str] = mapped_column(Text, default="")
    summary_basis: Mapped[str] = mapped_column(String(32), default="abstract")

    category: Mapped[str] = mapped_column(String(64), index=True)
    source_name: Mapped[str] = mapped_column(String(128), index=True)
    source_type: Mapped[str] = mapped_column(String(64))
    venue: Mapped[str] = mapped_column(String(255), default="")
    doi: Mapped[str] = mapped_column(String(255), default="", index=True)
    source_url: Mapped[str] = mapped_column(String(1000), default="")
    full_text_url: Mapped[str] = mapped_column(String(1000), default="")
    full_text_length: Mapped[int] = mapped_column(Integer, default=0)

    published_date: Mapped[date] = mapped_column(Date, index=True)
    collected_at: Mapped[datetime] = mapped_column(DateTime, index=True)

    relevance_score: Mapped[float] = mapped_column(Float, default=0.0)
    quality_score: Mapped[float] = mapped_column(Float, default=0.0)
    freshness_score: Mapped[float] = mapped_column(Float, default=0.0)
    total_score: Mapped[float] = mapped_column(Float, default=0.0, index=True)

    digest_items: Mapped[list[DailyDigestItem]] = relationship(
        "DailyDigestItem",
        back_populates="article",
        cascade="all, delete-orphan",
    )


class DailyDigest(Base):
    __tablename__ = "daily_digests"

    id: Mapped[str] = mapped_column(String(10), primary_key=True)
    digest_date: Mapped[date] = mapped_column(Date, unique=True, index=True)
    candidate_count: Mapped[int] = mapped_column(Integer, default=0)
    selected_count: Mapped[int] = mapped_column(Integer, default=0)
    content: Mapped[str] = mapped_column(Text)
    generated_at: Mapped[datetime] = mapped_column(DateTime)

    items: Mapped[list[DailyDigestItem]] = relationship(
        "DailyDigestItem",
        back_populates="digest",
        cascade="all, delete-orphan",
    )


class DailyDigestItem(Base):
    __tablename__ = "daily_digest_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    digest_id: Mapped[str] = mapped_column(String(10), ForeignKey("daily_digests.id"), index=True)
    article_id: Mapped[str] = mapped_column(String(36), ForeignKey("research_articles.id"), index=True)
    rank: Mapped[int] = mapped_column(Integer)
    selection_reason: Mapped[str] = mapped_column(String(255), default="")

    digest: Mapped[DailyDigest] = relationship("DailyDigest", back_populates="items")
    article: Mapped[ResearchArticle] = relationship("ResearchArticle", back_populates="digest_items")


Index("ix_digest_item_unique", DailyDigestItem.digest_id, DailyDigestItem.article_id, unique=True)
