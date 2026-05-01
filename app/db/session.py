from __future__ import annotations

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import DATABASE_URL


engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def ensure_sqlite_schema():
    with engine.begin() as conn:
        inspector = inspect(conn)
        if "research_articles" not in inspector.get_table_names():
            return

        existing_cols = {col["name"] for col in inspector.get_columns("research_articles")}
        expected_cols = {
            "title_cn": "TEXT DEFAULT ''",
            "abstract_cn_full": "TEXT DEFAULT ''",
            "summary_basis": "VARCHAR(32) DEFAULT 'abstract'",
            "full_text_url": "VARCHAR(1000) DEFAULT ''",
            "full_text_length": "INTEGER DEFAULT 0",
        }
        for col_name, ddl in expected_cols.items():
            if col_name not in existing_cols:
                conn.execute(text(f"ALTER TABLE research_articles ADD COLUMN {col_name} {ddl}"))

        conn.execute(text("UPDATE research_articles SET title_cn = '' WHERE title_cn IS NULL"))
        conn.execute(text("UPDATE research_articles SET abstract_cn_full = '' WHERE abstract_cn_full IS NULL"))
        conn.execute(text("UPDATE research_articles SET summary_basis = 'abstract' WHERE summary_basis IS NULL OR summary_basis = ''"))
        conn.execute(text("UPDATE research_articles SET full_text_url = source_url WHERE full_text_url IS NULL OR full_text_url = ''"))
        conn.execute(text("UPDATE research_articles SET full_text_length = 0 WHERE full_text_length IS NULL"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
