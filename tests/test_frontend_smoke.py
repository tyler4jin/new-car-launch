from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


PAGES = ["/", "/articles", "/digests", "/sources"]


def test_pages_smoke_ok():
    with TestClient(app) as client:
        for page in PAGES:
            r = client.get(page)
            assert r.status_code == 200
            assert "AutoTech Frontier Daily" in r.text


def test_article_detail_page_ok():
    with TestClient(app) as client:
        article = client.get("/api/articles?page=1&page_size=1").json()["data"]["items"][0]
        r = client.get(f"/articles/{article['id']}")
        assert r.status_code == 200
        assert "完整中文摘要翻译" in r.text
