from __future__ import annotations

from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.core.state import TASK_STATE
from app.db.session import get_db
from app.repositories.report_repository import DigestRepository
from app.schemas.dto import DigestGenerateRequest
from app.services.report_service import generate_daily_digest

router = APIRouter(prefix="/api", tags=["digests"])


@router.get("/digests/daily")
def list_daily_digests(db: Session = Depends(get_db)):
    rows = DigestRepository(db).list_digests()
    return {
        "code": 0,
        "message": "ok",
        "data": {
            "items": [
                {
                    "id": row.id,
                    "digest_date": row.digest_date.isoformat(),
                    "candidate_count": row.candidate_count,
                    "selected_count": row.selected_count,
                    "generated_at": row.generated_at.isoformat(),
                }
                for row in rows
            ]
        },
    }


@router.post("/digests/daily/generate")
def generate_digest(payload: DigestGenerateRequest, db: Session = Depends(get_db)):
    row = generate_daily_digest(db, digest_date=payload.digest_date, target_count=payload.target_count)
    TASK_STATE["last_digest_run"] = datetime.now().isoformat()
    TASK_STATE["last_digest_date"] = row.digest_date.isoformat()
    return {
        "code": 0,
        "message": "ok",
        "data": {
            "id": row.id,
            "digest_date": row.digest_date.isoformat(),
            "candidate_count": row.candidate_count,
            "selected_count": row.selected_count,
            "generated_at": row.generated_at.isoformat(),
        },
    }


@router.get("/digests/daily/{digest_date}")
def digest_detail(digest_date: str, db: Session = Depends(get_db)):
    try:
        parsed = date.fromisoformat(digest_date)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="invalid digest date") from exc
    row = DigestRepository(db).get_digest(parsed)
    if not row:
        raise HTTPException(status_code=404, detail="digest not found")
    return {
        "code": 0,
        "message": "ok",
        "data": {
            "id": row.id,
            "digest_date": row.digest_date.isoformat(),
            "candidate_count": row.candidate_count,
            "selected_count": row.selected_count,
            "content": row.content,
            "generated_at": row.generated_at.isoformat(),
        },
    }


@router.get("/digests/daily/{digest_date}/download")
def digest_download(digest_date: str, db: Session = Depends(get_db)):
    try:
        parsed = date.fromisoformat(digest_date)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="invalid digest date") from exc
    row = DigestRepository(db).get_digest(parsed)
    if not row:
        raise HTTPException(status_code=404, detail="digest not found")
    return PlainTextResponse(
        content=row.content,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename=autotech-digest-{digest_date}.md"},
    )
