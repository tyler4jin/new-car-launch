from __future__ import annotations
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api.launches import router as articles_router
from app.api.reports import router as digests_router
from app.api.stats import router as stats_router
from app.db.session import SessionLocal, engine, ensure_sqlite_schema
from app.models import Base
from app.services.collector_service import ensure_seed_data
from app.services.report_service import ensure_today_digest
from app.tasks.scheduler import start_scheduler, stop_scheduler


templates = Jinja2Templates(directory="app/templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_sqlite_schema()
    db = SessionLocal()
    try:
        ensure_seed_data(db)
        ensure_today_digest(db)
    finally:
        db.close()

    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="AutoTech Frontier Daily", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(articles_router)
app.include_router(digests_router)
app.include_router(stats_router)


@app.get("/", response_class=HTMLResponse)
def dashboard_page(request: Request):
    return templates.TemplateResponse(request, "dashboard.html", {"page": "dashboard"})


@app.get("/articles", response_class=HTMLResponse)
def articles_page(request: Request):
    return templates.TemplateResponse(request, "launches.html", {"page": "articles"})


@app.get("/articles/{article_id}", response_class=HTMLResponse)
def article_detail_page(request: Request, article_id: str):
    return templates.TemplateResponse(request, "launch_detail.html", {"page": "article_detail", "article_id": article_id})


@app.get("/digests", response_class=HTMLResponse)
def digests_page(request: Request):
    return templates.TemplateResponse(request, "reports.html", {"page": "digests"})


@app.get("/sources", response_class=HTMLResponse)
def sources_page(request: Request):
    return templates.TemplateResponse(request, "verification.html", {"page": "sources"})
