from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass
class ScoreDetail:
    relevance: float
    quality: float
    freshness: float
    total: float


def freshness_score(published_date: date, base_date: date) -> float:
    delta_days = max((base_date - published_date).days, 0)
    return max(0.0, (30.0 - min(delta_days, 30)) / 30.0)


def blend_score(relevance: float, quality: float, freshness: float) -> ScoreDetail:
    total = 0.45 * relevance + 0.35 * quality + 0.20 * freshness
    return ScoreDetail(
        relevance=round(relevance, 4),
        quality=round(quality, 4),
        freshness=round(freshness, 4),
        total=round(total, 4),
    )
