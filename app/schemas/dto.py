from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class ArticleOut(BaseModel):
    id: str
    title: str
    title_cn: str
    authors: str
    abstract: str
    abstract_cn_full: str
    summary_cn: str
    engineering_takeaway: str
    summary_basis: str
    category: str
    source_name: str
    source_type: str
    venue: str
    doi: str
    source_url: str
    full_text_url: str
    full_text_length: int
    published_date: date
    collected_at: datetime
    relevance_score: float
    quality_score: float
    freshness_score: float
    total_score: float

    model_config = ConfigDict(from_attributes=True)


class CollectTriggerRequest(BaseModel):
    days_back: int = Field(default=14, ge=1, le=90)
    per_source: int = Field(default=30, ge=5, le=100)


class ReprocessFullTextRequest(BaseModel):
    limit: int = Field(default=500, ge=1, le=5000)


class DigestGenerateRequest(BaseModel):
    digest_date: date | None = None
    target_count: int = Field(default=10, ge=5, le=20)


class DigestOut(BaseModel):
    id: str
    digest_date: date
    candidate_count: int
    selected_count: int
    content: str
    generated_at: datetime

    model_config = ConfigDict(from_attributes=True)
