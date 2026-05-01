from __future__ import annotations

from datetime import date, timedelta

from app.core.verification import blend_score, freshness_score


def test_freshness_score_today():
    assert freshness_score(date.today(), date.today()) == 1.0


def test_freshness_score_after_30_days():
    old_day = date.today() - timedelta(days=40)
    assert freshness_score(old_day, date.today()) == 0.0


def test_blend_score_range():
    detail = blend_score(0.8, 0.9, 0.7)
    assert 0.0 <= detail.total <= 1.0
