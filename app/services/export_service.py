from __future__ import annotations

import csv
import io

from app.models.entities import ResearchArticle


def export_articles_csv(rows: list[ResearchArticle]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["标题(英文)", "标题(中文)", "主题", "来源", "期刊/会议", "发表日期", "综合评分", "链接"])
    for row in rows:
        writer.writerow(
            [
                row.title,
                row.title_cn,
                row.category,
                row.source_name,
                row.venue,
                row.published_date.isoformat(),
                f"{row.total_score:.3f}",
                row.source_url,
            ]
        )
    return buf.getvalue()
