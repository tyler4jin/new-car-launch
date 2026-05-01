from __future__ import annotations

from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.core.config import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from app.core.state import TASK_STATE
from app.db.session import get_db
from app.repositories.launch_repository import ArticleRepository
from app.schemas.dto import ArticleOut, CollectTriggerRequest, ReprocessFullTextRequest
from app.services.collector_service import collect_latest_articles, reprocess_articles_by_fulltext_links
from app.services.export_service import export_articles_csv

router = APIRouter(prefix="/api", tags=["articles"])


@router.get("/articles")
def list_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    keyword: str | None = None,
    category: str | None = None,
    source: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    sort_by: str = "published_date",
    sort_order: str = "desc",
    db: Session = Depends(get_db),
):
    repo = ArticleRepository(db)
    rows, total = repo.list_articles(page, page_size, keyword, category, source, start_date, end_date, sort_by, sort_order)
    return {
        "code": 0,
        "message": "ok",
        "data": {
            "items": [ArticleOut.model_validate(row).model_dump() for row in rows],
            "meta": {"page": page, "page_size": page_size, "total": total},
            "sources": repo.list_source_names(),
        },
    }


@router.get("/articles/export/csv")
def export_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(MAX_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
):
    rows, _ = ArticleRepository(db).list_articles(
        page=page,
        page_size=page_size,
        keyword=None,
        category=None,
        source=None,
        start_date=None,
        end_date=None,
        sort_by="published_date",
        sort_order="desc",
    )
    csv_text = export_articles_csv(rows)
    return PlainTextResponse(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=autotech-frontier-articles.csv"},
    )


@router.get("/articles/{article_id}")
def get_article(article_id: str, db: Session = Depends(get_db)):
    row = ArticleRepository(db).get_article(article_id)
    if not row:
        raise HTTPException(status_code=404, detail="article not found")
    return {"code": 0, "message": "ok", "data": ArticleOut.model_validate(row).model_dump()}


@router.post("/collect/trigger")
def collect_trigger(payload: CollectTriggerRequest, db: Session = Depends(get_db)):
    result = collect_latest_articles(db, days_back=payload.days_back, per_source=payload.per_source)
    TASK_STATE["last_collect_run"] = datetime.now().isoformat()
    TASK_STATE["last_collect_inserted"] = result["inserted"]
    return {"code": 0, "message": "ok", "data": result}


@router.post("/articles/reprocess/fulltext")
def reprocess_fulltext(payload: ReprocessFullTextRequest, db: Session = Depends(get_db)):
    result = reprocess_articles_by_fulltext_links(db, limit=payload.limit)
    return {"code": 0, "message": "ok", "data": result}
