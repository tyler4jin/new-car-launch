from __future__ import annotations

import time

from fastapi.testclient import TestClient

from app.main import app


def test_api_articles_list_ok():
    with TestClient(app) as client:
        r = client.get("/api/articles?page=1&page_size=20")
        assert r.status_code == 200
        payload = r.json()
        assert payload["code"] == 0
        assert payload["data"]["meta"]["total"] > 0
        assert "title_cn" in payload["data"]["items"][0]
        assert "abstract_cn_full" in payload["data"]["items"][0]


def test_api_collect_trigger_ok():
    with TestClient(app) as client:
        r = client.post("/api/collect/trigger", json={"days_back": 3, "per_source": 5})
        assert r.status_code == 200
        payload = r.json()
        assert payload["code"] == 0
        assert "inserted" in payload["data"]


def test_api_digest_generate_and_detail():
    with TestClient(app) as client:
        gen = client.post("/api/digests/daily/generate", json={"target_count": 10})
        assert gen.status_code == 200
        data = gen.json()["data"]
        assert data["selected_count"] == 10

        detail = client.get(f"/api/digests/daily/{data['digest_date']}")
        assert detail.status_code == 200
        assert "# 汽车技术前沿每日简报" in detail.json()["data"]["content"]


def test_api_system_status():
    with TestClient(app) as client:
        r = client.get("/api/system/status")
        assert r.status_code == 200
        assert r.json()["data"]["database"] == "ok"


def test_performance_articles_under_500ms_local():
    with TestClient(app) as client:
        t0 = time.perf_counter()
        r = client.get("/api/articles?page=1&page_size=20")
        dt = (time.perf_counter() - t0) * 1000
        assert r.status_code == 200
        assert dt <= 500
