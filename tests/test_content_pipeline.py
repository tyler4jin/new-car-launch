from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_collect_then_generate_digest_top10():
    with TestClient(app) as client:
        collect = client.post("/api/collect/trigger", json={"days_back": 3, "per_source": 5})
        assert collect.status_code == 200
        assert collect.json()["code"] == 0

        digest = client.post("/api/digests/daily/generate", json={"target_count": 10})
        assert digest.status_code == 200
        payload = digest.json()["data"]
        assert payload["selected_count"] == 10

        detail = client.get(f"/api/digests/daily/{payload['digest_date']}")
        assert detail.status_code == 200
        content = detail.json()["data"]["content"]
        assert "## 今日入选 Top 10" in content
        assert "总结依据" in content


def test_article_detail_has_cn_translation_and_basis():
    with TestClient(app) as client:
        article = client.get("/api/articles?page=1&page_size=1").json()["data"]["items"][0]
        detail = client.get(f"/api/articles/{article['id']}")
        assert detail.status_code == 200
        data = detail.json()["data"]
        assert data["summary_cn"]
        assert data["engineering_takeaway"]
        assert data["title_cn"] is not None
        assert data["abstract_cn_full"] is not None
        assert data["summary_basis"] in {"full_text", "abstract"}
