from __future__ import annotations

from datetime import date

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models.entities import DailyDigest, DailyDigestItem


class DigestRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_digests(self):
        return self.db.scalars(select(DailyDigest).order_by(DailyDigest.digest_date.desc())).all()

    def get_digest(self, digest_date: date) -> DailyDigest | None:
        return self.db.scalar(select(DailyDigest).where(DailyDigest.digest_date == digest_date))

    def upsert_digest(self, digest: DailyDigest, items: list[DailyDigestItem]):
        existing = self.get_digest(digest.digest_date)
        if existing:
            self.db.execute(delete(DailyDigestItem).where(DailyDigestItem.digest_id == existing.id))
            existing.candidate_count = digest.candidate_count
            existing.selected_count = digest.selected_count
            existing.content = digest.content
            existing.generated_at = digest.generated_at
            self.db.add(existing)
            digest_id = existing.id
        else:
            self.db.add(digest)
            digest_id = digest.id

        for item in items:
            item.digest_id = digest_id
            self.db.add(item)

        self.db.commit()

    def digest_count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(DailyDigest)) or 0
