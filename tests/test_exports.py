from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_csv_export():
    with TestClient(app) as client:
        r = client.get("/api/articles/export/csv")
        assert r.status_code == 200
        assert "text/csv" in r.headers["content-type"]
        assert "标题(英文),标题(中文)" in r.text


def test_markdown_download():
    with TestClient(app) as client:
        report = client.post("/api/digests/daily/generate", json={"target_count": 10}).json()["data"]
        r = client.get(f"/api/digests/daily/{report['digest_date']}/download")
        assert r.status_code == 200
        assert "# 汽车技术前沿每日简报" in r.text
