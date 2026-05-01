from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from html import unescape
from typing import Any
from xml.etree import ElementTree

import httpx
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.core.enums import ALL_CATEGORIES, ResearchCategory, SourceType
from app.core.verification import blend_score, freshness_score
from app.models.entities import ResearchArticle


AUTOMOTIVE_HINTS = {
    "automotive",
    "vehicle",
    "vehicular",
    "electric vehicle",
    "ev",
    "intelligent vehicle",
    "autonomous vehicle",
    "car",
}

CATEGORY_KEYWORDS: dict[str, list[str]] = {
    ResearchCategory.battery.value: [
        "battery",
        "cell",
        "electrolyte",
        "anode",
        "cathode",
        "solid-state",
        "lithium",
        "bms",
        "state of charge",
        "thermal runaway",
    ],
    ResearchCategory.motor.value: [
        "motor",
        "traction",
        "pmsm",
        "inverter",
        "drive unit",
        "torque ripple",
        "e-machine",
    ],
    ResearchCategory.autonomy.value: [
        "autonomous",
        "self-driving",
        "adas",
        "perception",
        "planning",
        "sensor fusion",
        "lane",
        "noa",
    ],
    ResearchCategory.cockpit.value: [
        "cockpit",
        "hmi",
        "in-vehicle",
        "driver monitoring",
        "speech interaction",
        "infotainment",
        "occupant",
    ],
    ResearchCategory.chip.value: [
        "chip",
        "soc",
        "accelerator",
        "semiconductor",
        "automotive-grade",
        "ecu",
        "domain controller",
    ],
    ResearchCategory.chassis.value: [
        "chassis",
        "vehicle dynamics",
        "suspension",
        "brake",
        "steering",
        "yaw",
        "ride comfort",
    ],
    ResearchCategory.ai_auto.value: [
        "machine learning",
        "deep learning",
        "foundation model",
        "llm",
        "reinforcement learning",
        "ai",
        "generative",
    ],
}

SOURCE_BASE_QUALITY = {
    "arXiv": 0.75,
    "PubMed": 0.88,
    "Crossref": 0.85,
    "OpenAlex": 0.82,
    "DemoSeed": 0.55,
}

HIGH_QUALITY_VENUE_HINTS = {
    "nature",
    "science",
    "ieee",
    "sae",
    "joule",
    "applied energy",
    "energy storage",
    "transportation research",
    "neurips",
    "icra",
    "cvpr",
    "itsc",
}

TRANSLATE_URL = "https://translate.googleapis.com/translate_a/single"
TRANSLATE_CACHE: dict[str, str] = {}

DEMO_SEED_POOL = [
    {
        "title": "[Demo] Interface Stability Modeling of Solid-State Batteries for High-Power EVs",
        "abstract": "This study builds an interface degradation model and evaluates lifespan under fast-charging conditions.",
        "authors": "Demo Research Group",
        "source_name": "DemoSeed",
        "source_type": SourceType.demo.value,
        "venue": "Nature Energy (seed style)",
        "doi": "",
        "source_url": "https://example.org/demo/battery-1",
        "published_date": date.today() - timedelta(days=2),
        "category": ResearchCategory.battery.value,
    },
    {
        "title": "[Demo] Multi-objective PMSM Control Optimization for High Torque Density E-Drive Systems",
        "abstract": "The paper improves high-speed efficiency while reducing torque ripple for EV traction systems.",
        "authors": "Demo Research Group",
        "source_name": "DemoSeed",
        "source_type": SourceType.demo.value,
        "venue": "IEEE Transactions on Vehicular Technology (seed style)",
        "doi": "",
        "source_url": "https://example.org/demo/motor-1",
        "published_date": date.today() - timedelta(days=3),
        "category": ResearchCategory.motor.value,
    },
    {
        "title": "[Demo] Multi-sensor Cooperative Perception and Prediction in Urban NOA Scenarios",
        "abstract": "The work addresses trajectory prediction at complex intersections for urban autonomous driving stability.",
        "authors": "Demo Research Group",
        "source_name": "DemoSeed",
        "source_type": SourceType.demo.value,
        "venue": "IEEE IV (seed style)",
        "doi": "",
        "source_url": "https://example.org/demo/autonomy-1",
        "published_date": date.today() - timedelta(days=1),
        "category": ResearchCategory.autonomy.value,
    },
    {
        "title": "[Demo] Low-latency Semantic Fusion for In-vehicle Multimodal Cockpit Interaction",
        "abstract": "The study proposes voice-vision fusion to reduce cognitive load under driving tasks.",
        "authors": "Demo Research Group",
        "source_name": "DemoSeed",
        "source_type": SourceType.demo.value,
        "venue": "AutomotiveUI (seed style)",
        "doi": "",
        "source_url": "https://example.org/demo/cockpit-1",
        "published_date": date.today() - timedelta(days=5),
        "category": ResearchCategory.cockpit.value,
    },
    {
        "title": "[Demo] Mixed-precision Inference and Power Scheduling on Automotive AI SoCs",
        "abstract": "The paper studies latency-power trade-offs for autonomous driving workloads on automotive chips.",
        "authors": "Demo Research Group",
        "source_name": "DemoSeed",
        "source_type": SourceType.demo.value,
        "venue": "DAC Automotive Session (seed style)",
        "doi": "",
        "source_url": "https://example.org/demo/chip-1",
        "published_date": date.today() - timedelta(days=4),
        "category": ResearchCategory.chip.value,
    },
    {
        "title": "[Demo] Integrated Chassis Stability and Ride Comfort Control for Steer-by-wire",
        "abstract": "The study evaluates yaw stability and comfort trade-offs under high-speed lane-change scenarios.",
        "authors": "Demo Research Group",
        "source_name": "DemoSeed",
        "source_type": SourceType.demo.value,
        "venue": "Vehicle System Dynamics (seed style)",
        "doi": "",
        "source_url": "https://example.org/demo/chassis-1",
        "published_date": date.today() - timedelta(days=6),
        "category": ResearchCategory.chassis.value,
    },
    {
        "title": "[Demo] LLM-assisted On-board Diagnosis and Energy Forecasting for Connected Vehicles",
        "abstract": "The work explores combining LLMs and time-series models for in-vehicle operation intelligence.",
        "authors": "Demo Research Group",
        "source_name": "DemoSeed",
        "source_type": SourceType.demo.value,
        "venue": "arXiv (seed style)",
        "doi": "",
        "source_url": "https://example.org/demo/ai-auto-1",
        "published_date": date.today() - timedelta(days=2),
        "category": ResearchCategory.ai_auto.value,
    },
    {
        "title": "[Demo] Fast-charge Lithium Plating Risk Detection for High Nickel Battery Systems",
        "abstract": "A practical online risk warning pipeline is proposed to reduce cell degradation under high C-rates.",
        "authors": "Demo Research Group",
        "source_name": "DemoSeed",
        "source_type": SourceType.demo.value,
        "venue": "Joule (seed style)",
        "doi": "",
        "source_url": "https://example.org/demo/battery-2",
        "published_date": date.today() - timedelta(days=7),
        "category": ResearchCategory.battery.value,
    },
    {
        "title": "[Demo] Coordinated Thermal Management in SiC Automotive Inverter Systems",
        "abstract": "A coupled thermal-electrical model improves reliability at high power density operating points.",
        "authors": "Demo Research Group",
        "source_name": "DemoSeed",
        "source_type": SourceType.demo.value,
        "venue": "SAE Technical Paper (seed style)",
        "doi": "",
        "source_url": "https://example.org/demo/motor-2",
        "published_date": date.today() - timedelta(days=8),
        "category": ResearchCategory.motor.value,
    },
    {
        "title": "[Demo] Explainable Decision Layers for End-to-end Autonomous Driving",
        "abstract": "The research introduces explainability constraints to reduce unsafe decisions in edge cases.",
        "authors": "Demo Research Group",
        "source_name": "DemoSeed",
        "source_type": SourceType.demo.value,
        "venue": "CVPR Workshop (seed style)",
        "doi": "",
        "source_url": "https://example.org/demo/autonomy-2",
        "published_date": date.today() - timedelta(days=4),
        "category": ResearchCategory.autonomy.value,
    },
]


@dataclass
class CandidateArticle:
    title: str
    title_cn: str
    authors: str
    abstract: str
    abstract_cn_full: str
    summary_cn: str
    engineering_takeaway: str
    summary_basis: str
    category: str
    source_name: str
    source_type: str
    venue: str
    doi: str
    source_url: str
    full_text_url: str
    full_text_length: int
    published_date: date
    relevance_score: float
    quality_score: float
    freshness_score: float
    total_score: float


def _clean_text(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", unescape(raw))
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _normalize_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def _contains_cjk(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", text))


def _split_chunks(text: str, chunk_size: int = 900) -> list[str]:
    cleaned = text.strip()
    if len(cleaned) <= chunk_size:
        return [cleaned]
    chunks: list[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        if end < len(cleaned):
            pivot = cleaned.rfind(" ", start, end)
            if pivot > start + 100:
                end = pivot
        chunks.append(cleaned[start:end].strip())
        start = end
    return [c for c in chunks if c]


def _translate_to_zh(text: str, client: httpx.Client) -> str:
    raw = text.strip()
    if not raw:
        return ""
    if _contains_cjk(raw):
        return raw
    if raw in TRANSLATE_CACHE:
        return TRANSLATE_CACHE[raw]

    translated_parts: list[str] = []
    for chunk in _split_chunks(raw):
        try:
            resp = client.get(
                TRANSLATE_URL,
                params={
                    "client": "gtx",
                    "sl": "auto",
                    "tl": "zh-CN",
                    "dt": "t",
                    "q": chunk,
                },
                timeout=8.0,
            )
            resp.raise_for_status()
            payload = resp.json()
            chunk_zh = "".join(part[0] for part in payload[0] if part and part[0]).strip()
            translated_parts.append(chunk_zh or chunk)
        except Exception:
            translated_parts.append(chunk)

    merged = "".join(translated_parts).strip()
    TRANSLATE_CACHE[raw] = merged
    return merged


def _decode_openalex_abstract(inv_idx: dict[str, list[int]] | None) -> str:
    if not inv_idx:
        return ""
    pairs: list[tuple[int, str]] = []
    for word, positions in inv_idx.items():
        for pos in positions:
            pairs.append((pos, word))
    pairs.sort(key=lambda x: x[0])
    return " ".join(word for _, word in pairs)


def _contains_any(text: str, keywords: list[str] | set[str]) -> int:
    lower_text = text.lower()
    return sum(1 for kw in keywords if kw in lower_text)


def _pick_category(title: str, abstract: str) -> tuple[str, float]:
    text = f"{title} {abstract}".lower()
    vehicle_hits = _contains_any(text, AUTOMOTIVE_HINTS)

    best_category = ResearchCategory.ai_auto.value
    best_hits = -1
    for category, keywords in CATEGORY_KEYWORDS.items():
        hits = _contains_any(text, keywords)
        if category == ResearchCategory.ai_auto.value and vehicle_hits == 0:
            hits = max(hits - 1, 0)
        if hits > best_hits:
            best_hits = hits
            best_category = category

    relevance = min(1.0, (max(best_hits, 0) + min(vehicle_hits, 3)) / 7.0)
    return best_category, relevance


def _quality_score(source_name: str, venue: str) -> float:
    score = SOURCE_BASE_QUALITY.get(source_name, 0.70)
    venue_text = venue.lower()
    if any(hint in venue_text for hint in HIGH_QUALITY_VENUE_HINTS):
        score += 0.12
    return min(score, 1.0)


def _split_sentences(text: str) -> list[str]:
    cleaned = _clean_text(text)
    if not cleaned:
        return []
    parts = re.split(r"(?<=[.!?。；;])\s+", cleaned)
    return [p.strip() for p in parts if p.strip()]


def _resolve_full_text_url(source_name: str, source_url: str) -> str:
    if source_name == "arXiv":
        url = source_url.strip()
        if "/abs/" in url:
            return url.replace("https://arxiv.org/abs/", "https://ar5iv.org/abs/").replace("http://arxiv.org/abs/", "https://ar5iv.org/abs/")
    return source_url.strip()


def _fetch_full_text(full_text_url: str, client: httpx.Client) -> str:
    if not full_text_url:
        return ""
    try:
        resp = client.get(full_text_url, timeout=8.0)
        resp.raise_for_status()
        text = _clean_text(resp.text)
        return text[:120000]
    except Exception:
        return ""


def _summarize_from_text(source_text: str, category: str, client: httpx.Client) -> tuple[str, str]:
    sentences = _split_sentences(source_text)
    if not sentences:
        return (
            f"该研究属于“{category}”方向，目前可获取文本较少，建议结合原文进一步研读。",
            f"工程启发：可将该研究用于{category}方向的方案对标与实验设计。",
        )

    picks: list[str] = []
    picks.append(sentences[0])
    if len(sentences) > 4:
        picks.append(sentences[len(sentences) // 3])
        picks.append(sentences[(2 * len(sentences)) // 3])
    if len(sentences) > 1:
        picks.append(sentences[-1])
    english_summary = " ".join(dict.fromkeys(picks))
    summary_cn = _translate_to_zh(english_summary, client)
    if not summary_cn:
        summary_cn = f"该研究属于“{category}”方向，文本解析成功但翻译失败。"

    takeaway_en = (
        f"For automotive engineering, this paper can inform benchmark design, "
        f"test protocol definition, and risk boundary setting in {category}."
    )
    takeaway_cn = _translate_to_zh(takeaway_en, client)
    if not takeaway_cn:
        takeaway_cn = f"工程启发：该研究可用于{category}方向的对标、测试规程设计与风险边界评估。"
    return summary_cn[:420], takeaway_cn[:260]


def _to_candidate(
    title: str,
    abstract: str,
    authors: str,
    source_name: str,
    source_type: str,
    venue: str,
    doi: str,
    source_url: str,
    published_date: date,
    client: httpx.Client,
) -> CandidateArticle | None:
    title = _clean_text(title)
    abstract = _clean_text(abstract)
    if not title:
        return None

    category, relevance = _pick_category(title, abstract)
    quality = _quality_score(source_name, venue)
    fresh = freshness_score(published_date, date.today())
    score = blend_score(relevance, quality, fresh)

    full_text_url = _resolve_full_text_url(source_name, source_url)
    full_text = _fetch_full_text(full_text_url, client)
    summary_basis = "full_text" if len(full_text) >= 3200 else "abstract"
    summary_source = full_text if summary_basis == "full_text" else abstract
    summary_cn, takeaway_cn = _summarize_from_text(summary_source, category, client)

    return CandidateArticle(
        title=title,
        title_cn=_translate_to_zh(title, client),
        authors=authors.strip(),
        abstract=abstract,
        abstract_cn_full=_translate_to_zh(abstract, client),
        summary_cn=summary_cn,
        engineering_takeaway=takeaway_cn,
        summary_basis=summary_basis,
        category=category,
        source_name=source_name,
        source_type=source_type,
        venue=_clean_text(venue),
        doi=(doi or "").strip().lower(),
        source_url=source_url.strip(),
        full_text_url=full_text_url,
        full_text_length=len(full_text),
        published_date=published_date,
        relevance_score=score.relevance,
        quality_score=score.quality,
        freshness_score=score.freshness,
        total_score=score.total,
    )


def _fetch_arxiv(days_back: int, per_source: int, client: httpx.Client) -> list[CandidateArticle]:
    query = "(all:autonomous%20driving%20OR%20all:electric%20vehicle%20battery%20OR%20all:vehicle%20dynamics%20OR%20all:in-vehicle%20HMI%20OR%20all:automotive%20chip)"
    url = (
        "https://export.arxiv.org/api/query"
        f"?search_query={query}&start=0&max_results={per_source}&sortBy=submittedDate&sortOrder=descending"
    )
    resp = client.get(url, timeout=12.0)
    resp.raise_for_status()

    root = ElementTree.fromstring(resp.text)
    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    cutoff = date.today() - timedelta(days=days_back)
    out: list[CandidateArticle] = []
    for entry in root.findall("atom:entry", ns):
        title = entry.findtext("atom:title", default="", namespaces=ns)
        abstract = entry.findtext("atom:summary", default="", namespaces=ns)
        link = entry.findtext("atom:id", default="", namespaces=ns)
        published_raw = entry.findtext("atom:published", default="", namespaces=ns)
        primary = entry.find("arxiv:primary_category", ns)
        venue = primary.attrib.get("term", "arXiv") if primary is not None else "arXiv"
        authors = [a.findtext("atom:name", default="", namespaces=ns).strip() for a in entry.findall("atom:author", ns)]
        try:
            published_date = datetime.fromisoformat(published_raw.replace("Z", "+00:00")).date()
        except Exception:
            continue
        if published_date < cutoff:
            continue

        candidate = _to_candidate(
            title=title,
            abstract=abstract,
            authors=", ".join(x for x in authors if x),
            source_name="arXiv",
            source_type=SourceType.preprint.value,
            venue=venue,
            doi="",
            source_url=link,
            published_date=published_date,
            client=client,
        )
        if candidate:
            out.append(candidate)
    return out


def _parse_crossref_date(item: dict[str, Any]) -> date | None:
    date_parts = (
        item.get("published-print", {}).get("date-parts")
        or item.get("published-online", {}).get("date-parts")
        or item.get("issued", {}).get("date-parts")
        or []
    )
    if not date_parts or not date_parts[0]:
        return None
    parts = date_parts[0]
    year = int(parts[0])
    month = int(parts[1]) if len(parts) > 1 else 1
    day = int(parts[2]) if len(parts) > 2 else 1
    try:
        return date(year, month, day)
    except ValueError:
        return None


def _fetch_crossref(days_back: int, per_source: int, client: httpx.Client) -> list[CandidateArticle]:
    cutoff = date.today() - timedelta(days=days_back)
    query = "automotive electric vehicle autonomous driving cockpit chip chassis"
    url = "https://api.crossref.org/works"
    params = {
        "query": query,
        "rows": str(per_source),
        "sort": "published",
        "order": "desc",
        "filter": f"from-pub-date:{cutoff.isoformat()},type:journal-article",
    }
    resp = client.get(url, params=params, timeout=12.0)
    resp.raise_for_status()
    payload = resp.json()
    out: list[CandidateArticle] = []

    for item in payload.get("message", {}).get("items", []):
        title = (item.get("title") or [""])[0]
        abstract = item.get("abstract") or ""
        doi = item.get("DOI", "")
        link = f"https://doi.org/{doi}" if doi else str(item.get("URL") or "")
        venue = (item.get("container-title") or [""])[0]
        published_date = _parse_crossref_date(item)
        if not published_date or published_date < cutoff:
            continue

        authors = []
        for au in item.get("author", []):
            given = str(au.get("given") or "").strip()
            family = str(au.get("family") or "").strip()
            full_name = " ".join(x for x in [given, family] if x).strip()
            if full_name:
                authors.append(full_name)

        candidate = _to_candidate(
            title=title,
            abstract=abstract,
            authors=", ".join(authors),
            source_name="Crossref",
            source_type=SourceType.journal.value,
            venue=venue,
            doi=doi,
            source_url=link,
            published_date=published_date,
            client=client,
        )
        if candidate:
            out.append(candidate)
    return out


def _fetch_openalex(days_back: int, per_source: int, client: httpx.Client) -> list[CandidateArticle]:
    cutoff = date.today() - timedelta(days=days_back)
    query = "automotive electric vehicle autonomous driving battery motor cockpit chip chassis ai"
    url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per-page": str(per_source),
        "sort": "publication_date:desc",
        "filter": f"from_publication_date:{cutoff.isoformat()}",
    }
    resp = client.get(url, params=params, timeout=12.0)
    resp.raise_for_status()
    payload = resp.json()

    out: list[CandidateArticle] = []
    for item in payload.get("results", []):
        published_raw = item.get("publication_date")
        try:
            published_date = date.fromisoformat(str(published_raw))
        except Exception:
            continue
        if published_date < cutoff:
            continue

        title = str(item.get("display_name") or "")
        abstract = _decode_openalex_abstract(item.get("abstract_inverted_index"))
        source_meta = (item.get("primary_location") or {}).get("source") or {}
        venue = str(source_meta.get("display_name") or "OpenAlex")
        doi = str(item.get("doi") or "").replace("https://doi.org/", "").strip()
        source_url = f"https://doi.org/{doi}" if doi else str(item.get("id") or "")

        authorships = item.get("authorships") or []
        authors = []
        for entry in authorships[:8]:
            author_name = ((entry or {}).get("author") or {}).get("display_name")
            if author_name:
                authors.append(str(author_name))

        candidate = _to_candidate(
            title=title,
            abstract=abstract,
            authors=", ".join(authors),
            source_name="OpenAlex",
            source_type=SourceType.index.value,
            venue=venue,
            doi=doi,
            source_url=source_url,
            published_date=published_date,
            client=client,
        )
        if candidate:
            out.append(candidate)
    return out


def _month_to_number(text: str) -> int:
    value = (text or "").strip().lower()
    if value.isdigit():
        month = int(value)
        return month if 1 <= month <= 12 else 1
    mapping = {
        "jan": 1, "january": 1,
        "feb": 2, "february": 2,
        "mar": 3, "march": 3,
        "apr": 4, "april": 4,
        "may": 5,
        "jun": 6, "june": 6,
        "jul": 7, "july": 7,
        "aug": 8, "august": 8,
        "sep": 9, "sept": 9, "september": 9,
        "oct": 10, "october": 10,
        "nov": 11, "november": 11,
        "dec": 12, "december": 12,
    }
    return mapping.get(value, 1)


def _parse_pubmed_date(article_elem: ElementTree.Element) -> date | None:
    # 优先 ArticleDate
    article_date = article_elem.find("./Article/ArticleDate")
    if article_date is not None:
        year = article_date.findtext("Year")
        month = article_date.findtext("Month") or "1"
        day = article_date.findtext("Day") or "1"
        try:
            return date(int(year or "0"), _month_to_number(month), int(day))
        except Exception:
            pass

    # 回退到 Journal PubDate
    pub_date = article_elem.find("./Article/Journal/JournalIssue/PubDate")
    if pub_date is None:
        return None

    year_txt = pub_date.findtext("Year")
    month_txt = pub_date.findtext("Month") or "1"
    day_txt = pub_date.findtext("Day") or "1"
    if year_txt and year_txt.isdigit():
        try:
            return date(int(year_txt), _month_to_number(month_txt), int(day_txt))
        except Exception:
            pass

    medline = pub_date.findtext("MedlineDate") or ""
    m = re.search(r"(19|20)\d{2}", medline)
    if m:
        try:
            return date(int(m.group(0)), 1, 1)
        except Exception:
            return None
    return None


def _fetch_pubmed(days_back: int, per_source: int, client: httpx.Client) -> list[CandidateArticle]:
    cutoff = date.today() - timedelta(days=days_back)
    term = (
        "(automotive OR vehicle OR electric vehicle OR autonomous driving OR ADAS OR cockpit OR chassis OR battery) "
        "AND (model OR control OR algorithm OR system OR architecture)"
    )

    search_resp = client.get(
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
        params={
            "db": "pubmed",
            "retmode": "json",
            "sort": "pub+date",
            "retmax": str(per_source),
            "term": term,
        },
        timeout=12.0,
    )
    search_resp.raise_for_status()
    id_list = (search_resp.json().get("esearchresult") or {}).get("idlist") or []
    if not id_list:
        return []

    fetch_resp = client.get(
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
        params={
            "db": "pubmed",
            "retmode": "xml",
            "id": ",".join(id_list),
        },
        timeout=16.0,
    )
    fetch_resp.raise_for_status()

    root = ElementTree.fromstring(fetch_resp.text)
    out: list[CandidateArticle] = []
    for pub_article in root.findall("./PubmedArticle"):
        medline = pub_article.find("./MedlineCitation")
        if medline is None:
            continue
        article = medline.find("./Article")
        if article is None:
            continue

        title = "".join(article.findtext("ArticleTitle", default="")).strip()
        abstract_texts = [(_clean_text(node.text or "")) for node in article.findall("./Abstract/AbstractText")]
        abstract = " ".join([x for x in abstract_texts if x]).strip()
        if not abstract:
            continue

        published_date = _parse_pubmed_date(medline)
        if not published_date or published_date < cutoff:
            continue

        pmid = (medline.findtext("PMID") or "").strip()
        if not pmid:
            continue

        journal_title = article.findtext("./Journal/Title", default="PubMed").strip() or "PubMed"
        doi = ""
        for article_id in pub_article.findall("./PubmedData/ArticleIdList/ArticleId"):
            if (article_id.attrib.get("IdType") or "").lower() == "doi":
                doi = (article_id.text or "").strip()
                if doi:
                    break

        authors = []
        for author in article.findall("./AuthorList/Author"):
            fore = (author.findtext("ForeName") or "").strip()
            last = (author.findtext("LastName") or "").strip()
            collective = (author.findtext("CollectiveName") or "").strip()
            name = collective or " ".join([x for x in [fore, last] if x]).strip()
            if name:
                authors.append(name)

        candidate = _to_candidate(
            title=title,
            abstract=abstract,
            authors=", ".join(authors),
            source_name="PubMed",
            source_type=SourceType.journal.value,
            venue=journal_title,
            doi=doi,
            source_url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            published_date=published_date,
            client=client,
        )
        if candidate:
            out.append(candidate)
    return out


def _build_demo_candidates(days_back: int, client: httpx.Client) -> list[CandidateArticle]:
    cutoff = date.today() - timedelta(days=days_back)
    out: list[CandidateArticle] = []
    for item in DEMO_SEED_POOL:
        if item["published_date"] < cutoff:
            continue
        score = blend_score(0.62, _quality_score("DemoSeed", item["venue"]), freshness_score(item["published_date"], date.today()))
        summary_cn, takeaway_cn = _summarize_from_text(item["abstract"], item["category"], client)
        out.append(
            CandidateArticle(
                title=item["title"],
                title_cn=_translate_to_zh(item["title"], client),
                authors=item["authors"],
                abstract=item["abstract"],
                abstract_cn_full=_translate_to_zh(item["abstract"], client),
                summary_cn=summary_cn,
                engineering_takeaway=takeaway_cn,
                summary_basis="abstract",
                category=item["category"],
                source_name=item["source_name"],
                source_type=item["source_type"],
                venue=item["venue"],
                doi=item["doi"],
                source_url=item["source_url"],
                full_text_url=item["source_url"],
                full_text_length=0,
                published_date=item["published_date"],
                relevance_score=score.relevance,
                quality_score=score.quality,
                freshness_score=score.freshness,
                total_score=score.total,
            )
        )
    return out


def _dedupe_candidates(candidates: list[CandidateArticle]) -> list[CandidateArticle]:
    unique: list[CandidateArticle] = []
    seen_doi: set[str] = set()
    seen_title: set[str] = set()
    for item in sorted(candidates, key=lambda x: (x.total_score, x.published_date), reverse=True):
        key_doi = item.doi.strip().lower()
        key_title = _normalize_key(item.title)
        if key_doi and key_doi in seen_doi:
            continue
        if key_title and key_title in seen_title:
            continue
        if key_doi:
            seen_doi.add(key_doi)
        seen_title.add(key_title)
        unique.append(item)
    return unique


def collect_latest_articles(db: Session, days_back: int = 14, per_source: int = 30):
    with httpx.Client(timeout=16.0, follow_redirects=True) as client:
        fetched: list[CandidateArticle] = []
        errors: list[str] = []
        for loader in (_fetch_arxiv, _fetch_pubmed, _fetch_crossref, _fetch_openalex):
            try:
                fetched.extend(loader(days_back=days_back, per_source=per_source, client=client))
            except Exception as exc:
                errors.append(f"{loader.__name__}: {exc}")

        if not fetched:
            fetched = _build_demo_candidates(days_back, client)

    deduped = _dedupe_candidates(fetched)

    existing_rows = db.execute(select(ResearchArticle.title, ResearchArticle.doi)).all()
    existing_title_keys = {_normalize_key(title) for title, _ in existing_rows if title}
    existing_doi_keys = {str(doi).strip().lower() for _, doi in existing_rows if doi}

    inserted = 0
    now = datetime.now()
    for item in deduped:
        doi_key = item.doi.strip().lower()
        title_key = _normalize_key(item.title)
        if doi_key and doi_key in existing_doi_keys:
            continue
        if title_key in existing_title_keys:
            continue

        db.add(
            ResearchArticle(
                id=str(uuid.uuid4()),
                title=item.title,
                title_cn=item.title_cn,
                authors=item.authors,
                abstract=item.abstract,
                abstract_cn_full=item.abstract_cn_full,
                summary_cn=item.summary_cn,
                engineering_takeaway=item.engineering_takeaway,
                summary_basis=item.summary_basis,
                category=item.category if item.category in ALL_CATEGORIES else ResearchCategory.ai_auto.value,
                source_name=item.source_name,
                source_type=item.source_type,
                venue=item.venue,
                doi=item.doi,
                source_url=item.source_url,
                full_text_url=item.full_text_url,
                full_text_length=item.full_text_length,
                published_date=item.published_date,
                collected_at=now,
                relevance_score=item.relevance_score,
                quality_score=item.quality_score,
                freshness_score=item.freshness_score,
                total_score=item.total_score,
            )
        )
        inserted += 1
        if doi_key:
            existing_doi_keys.add(doi_key)
        existing_title_keys.add(title_key)

    db.commit()
    return {
        "fetched": len(fetched),
        "deduped": len(deduped),
        "inserted": inserted,
        "errors": errors,
    }


def ensure_seed_data(db: Session):
    existing = db.scalar(select(ResearchArticle.id).limit(1))
    if existing:
        return {"seeded": False}

    now = datetime.now()
    with httpx.Client(timeout=8.0, follow_redirects=True) as client:
        rows: list[ResearchArticle] = []
        for item in _build_demo_candidates(days_back=30, client=client):
            rows.append(
                ResearchArticle(
                    id=str(uuid.uuid4()),
                    title=item.title,
                    title_cn=item.title_cn,
                    authors=item.authors,
                    abstract=item.abstract,
                    abstract_cn_full=item.abstract_cn_full,
                    summary_cn=item.summary_cn,
                    engineering_takeaway=item.engineering_takeaway,
                    summary_basis=item.summary_basis,
                    category=item.category,
                    source_name=item.source_name,
                    source_type=item.source_type,
                    venue=item.venue,
                    doi=item.doi,
                    source_url=item.source_url,
                    full_text_url=item.full_text_url,
                    full_text_length=item.full_text_length,
                    published_date=item.published_date,
                    collected_at=now,
                    relevance_score=item.relevance_score,
                    quality_score=item.quality_score,
                    freshness_score=item.freshness_score,
                    total_score=item.total_score,
                )
            )
    db.add_all(rows)
    db.commit()
    return {"seeded": True, "count": len(rows)}


def backfill_missing_cn_fields(db: Session, limit: int = 200):
    rows = db.scalars(
        select(ResearchArticle)
        .where(
            or_(
                ResearchArticle.title_cn == "",
                ResearchArticle.abstract_cn_full == "",
                ResearchArticle.summary_cn == "",
                ResearchArticle.engineering_takeaway == "",
                ResearchArticle.summary_basis == "",
                and_(ResearchArticle.source_name == "arXiv", ResearchArticle.summary_basis == "abstract"),
            )
        )
        .limit(limit)
    ).all()
    if not rows:
        return {"updated": 0}

    updated = 0
    with httpx.Client(timeout=8.0, follow_redirects=True) as client:
        for row in rows:
            changed = False
            if not row.title_cn:
                row.title_cn = _translate_to_zh(row.title, client)
                changed = True
            if not row.abstract_cn_full:
                row.abstract_cn_full = _translate_to_zh(row.abstract, client)
                changed = True

            full_text_url = row.full_text_url or _resolve_full_text_url(row.source_name, row.source_url)
            full_text = _fetch_full_text(full_text_url, client) if full_text_url else ""
            if full_text_url and not row.full_text_url:
                row.full_text_url = full_text_url
                changed = True
            if full_text and row.full_text_length == 0:
                row.full_text_length = len(full_text)
                changed = True

            if not row.summary_basis:
                row.summary_basis = "full_text" if len(full_text) >= 3200 else "abstract"
                changed = True

            if not row.summary_cn or not row.engineering_takeaway:
                summary_source = full_text if len(full_text) >= 3200 else row.abstract
                summary_cn, takeaway_cn = _summarize_from_text(summary_source, row.category, client)
                row.summary_cn = summary_cn
                row.engineering_takeaway = takeaway_cn
                row.summary_basis = "full_text" if len(full_text) >= 3200 else "abstract"
                changed = True
            elif row.source_name == "arXiv" and row.summary_basis == "abstract" and len(full_text) >= 3200:
                summary_cn, takeaway_cn = _summarize_from_text(full_text, row.category, client)
                row.summary_cn = summary_cn
                row.engineering_takeaway = takeaway_cn
                row.summary_basis = "full_text"
                row.full_text_length = len(full_text)
                changed = True

            if changed:
                db.add(row)
                updated += 1

    db.commit()
    return {"updated": updated}


def reprocess_articles_by_fulltext_links(db: Session, limit: int = 500):
    rows = db.scalars(
        select(ResearchArticle)
        .order_by(ResearchArticle.published_date.desc(), ResearchArticle.collected_at.desc())
        .limit(max(limit, 1))
    ).all()
    if not rows:
        return {"processed": 0, "full_text_used": 0, "fallback_abstract": 0}

    processed = 0
    full_text_used = 0
    fallback_abstract = 0

    with httpx.Client(timeout=8.0, follow_redirects=True) as client:
        for row in rows:
            candidate_url = (row.full_text_url or "").strip() or _resolve_full_text_url(row.source_name, row.source_url) or row.source_url
            full_text = _fetch_full_text(candidate_url, client) if candidate_url else ""
            # 只要抓到足够正文，就按“全文”重写总结。
            use_full_text = len(full_text) >= 800
            summary_source = full_text if use_full_text else row.abstract
            summary_cn, takeaway_cn = _summarize_from_text(summary_source, row.category, client)

            row.summary_cn = summary_cn
            row.engineering_takeaway = takeaway_cn
            row.summary_basis = "full_text" if use_full_text else "abstract"
            row.full_text_url = candidate_url
            row.full_text_length = len(full_text)

            if not row.title_cn:
                row.title_cn = _translate_to_zh(row.title, client)
            if not row.abstract_cn_full:
                row.abstract_cn_full = _translate_to_zh(row.abstract, client)

            db.add(row)
            processed += 1
            if use_full_text:
                full_text_used += 1
            else:
                fallback_abstract += 1

    db.commit()
    return {
        "processed": processed,
        "full_text_used": full_text_used,
        "fallback_abstract": fallback_abstract,
    }
