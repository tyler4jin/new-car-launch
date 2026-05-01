from __future__ import annotations

import uuid
from collections import Counter
from datetime import date, datetime

from sqlalchemy.orm import Session

from app.core.config import DEFAULT_DAILY_TARGET
from app.core.enums import ALL_CATEGORIES
from app.models.entities import DailyDigest, DailyDigestItem, ResearchArticle
from app.repositories.launch_repository import ArticleRepository
from app.repositories.report_repository import DigestRepository


def _pick_articles(candidates: list[ResearchArticle], target_count: int) -> list[ResearchArticle]:
    if not candidates:
        return []

    selected: list[ResearchArticle] = []
    selected_ids: set[str] = set()
    grouped: dict[str, list[ResearchArticle]] = {}
    for article in candidates:
        grouped.setdefault(article.category, []).append(article)
    for rows in grouped.values():
        rows.sort(key=lambda x: (x.total_score, x.published_date), reverse=True)

    # 先保证主题覆盖，再按综合评分补齐到目标数量。
    for category in ALL_CATEGORIES:
        rows = grouped.get(category) or []
        if rows:
            top = rows[0]
            if top.id not in selected_ids:
                selected.append(top)
                selected_ids.add(top.id)
        if len(selected) >= target_count:
            break

    if len(selected) < target_count:
        remaining = [row for row in candidates if row.id not in selected_ids]
        remaining.sort(key=lambda x: (x.total_score, x.published_date), reverse=True)
        for row in remaining:
            selected.append(row)
            selected_ids.add(row.id)
            if len(selected) >= target_count:
                break

    selected.sort(key=lambda x: (x.total_score, x.published_date), reverse=True)
    return selected[:target_count]


def _selection_reason(article: ResearchArticle) -> str:
    basis = "全文" if article.summary_basis == "full_text" else "摘要"
    return (
        f"相关性{article.relevance_score:.2f}，来源质量{article.quality_score:.2f}，"
        f"新鲜度{article.freshness_score:.2f}；总结依据：{basis}"
    )


def _render_digest_markdown(digest_date: date, candidates: list[ResearchArticle], selected: list[ResearchArticle]) -> str:
    category_counter = Counter([x.category for x in selected])
    source_counter = Counter([x.source_name for x in selected])
    lines = [
        f"# 汽车技术前沿每日简报 {digest_date.isoformat()}",
        "",
        "## 简报摘要",
        f"- 候选条目：{len(candidates)} 篇",
        f"- 入选条目：{len(selected)} 篇（目标 10 篇）",
        "- 覆盖主题：" + ("、".join([f"{k}({v})" for k, v in category_counter.items()]) if category_counter else "无"),
        "- 来源分布：" + ("、".join([f"{k}({v})" for k, v in source_counter.items()]) if source_counter else "无"),
        "",
        "## 今日入选 Top 10",
    ]

    for idx, article in enumerate(selected, start=1):
        authors = article.authors or "未知作者"
        basis = "通读全文" if article.summary_basis == "full_text" else "基于摘要（全文暂不可得）"
        lines.extend(
            [
                f"### {idx}. {article.title}",
                f"- 中文标题：{article.title_cn or '暂无'}",
                f"- 主题：{article.category}",
                f"- 来源：{article.source_name} / {article.venue or '未标注期刊会议'}",
                f"- 发表日期：{article.published_date.isoformat()}",
                f"- 作者：{authors}",
                f"- 原文链接：{article.source_url or '暂无'}",
                f"- 总结依据：{basis}",
                f"- 中文摘要（全文翻译）：{article.abstract_cn_full or '暂无'}",
                f"- 总结：{article.summary_cn or '暂无'}",
                f"- 工程启发：{article.engineering_takeaway or '暂无'}",
                "",
            ]
        )

    lines.extend(
        [
            "## 方法说明",
            "- 筛选逻辑：先保证主题覆盖，再按综合评分补齐到 10 篇。",
            "- 综合评分：相关性 + 来源质量 + 新鲜度。",
            f"- 生成时间：{datetime.now().isoformat()}",
        ]
    )
    return "\n".join(lines)


def generate_daily_digest(db: Session, digest_date: date | None = None, target_count: int = DEFAULT_DAILY_TARGET):
    target_date = digest_date or date.today()
    candidate_rows = ArticleRepository(db).list_articles_for_digest(target_date, window_days=30)
    selected = _pick_articles(candidate_rows, target_count=target_count)
    content = _render_digest_markdown(target_date, candidate_rows, selected)

    digest = DailyDigest(
        id=target_date.isoformat(),
        digest_date=target_date,
        candidate_count=len(candidate_rows),
        selected_count=len(selected),
        content=content,
        generated_at=datetime.now(),
    )
    items: list[DailyDigestItem] = []
    for idx, article in enumerate(selected, start=1):
        items.append(
            DailyDigestItem(
                id=str(uuid.uuid4()),
                digest_id=digest.id,
                article_id=article.id,
                rank=idx,
                selection_reason=_selection_reason(article),
            )
        )

    repo = DigestRepository(db)
    repo.upsert_digest(digest, items)
    return repo.get_digest(target_date)


def ensure_today_digest(db: Session):
    today = date.today()
    repo = DigestRepository(db)
    existing = repo.get_digest(today)
    if existing:
        return existing
    return generate_daily_digest(db, digest_date=today, target_count=DEFAULT_DAILY_TARGET)
