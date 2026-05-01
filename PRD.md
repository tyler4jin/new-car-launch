# 汽车技术前沿论文与文章每日简报系统 PRD

**文档版本**：v1.0  
**创建日期**：2026-04-19  
**产品名称**：AutoTech Frontier Daily  
**状态**：已定稿（用于本次实现）

## 1. 项目目标

构建一个可每日自动生成“汽车技术前沿论文/文章简报”的 Web 应用，满足以下核心要求：

1. 每日自动收集并汇总汽车技术前沿内容。
2. 每天产出 10 篇入选论文/文章的中文摘要。
3. 覆盖主题必须包含：
   - 电池技术
   - 汽车电机技术
   - 自动驾驶技术
   - 座舱技术
   - 芯片技术
   - 底盘运动技术
   - AI 在汽车领域应用
4. 查找范围包含主流科研论文渠道（期刊、会议、预印本等）并可扩展。

## 2. 用户与使用场景

### 2.1 目标用户

- 智能汽车研发工程师
- 汽车行业分析师
- 技术战略与创新团队
- 学术/产业研究人员

### 2.2 典型场景

1. 早晨查看“今日 10 篇”技术前沿，快速掌握方向。
2. 按主题筛选论文，定位某技术细分趋势。
3. 回看历史日报，观察近期热点变化。

## 3. 功能范围（MVP）

### 3.1 数据采集

1. 支持从公开学术数据源抓取论文元数据（标题、摘要、作者、发布日期、链接、来源）。
2. 支持至少 3 类主流来源：
   - arXiv（预印本）
   - Crossref（期刊论文元数据聚合）
   - OpenAlex（学术论文索引）
3. 支持按主题关键词采集，并带有失败容错与重试。
4. 具备离线/网络异常回退数据，保证系统可演示与可用。

### 3.2 主题分类与去重

1. 自动将文章归类到 7 大主题之一。
2. 标题 + DOI + 链接联合去重。
3. 对未命中的条目归入“AI+汽车应用”或最相关主题（保证主题覆盖）。

### 3.3 评分与入选策略

1. 评分维度：
   - 相关性（与汽车技术主题匹配度）
   - 来源质量（期刊/会议/来源可信度）
   - 新鲜度（发布时间接近当天）
2. 每日入选数量固定为 10 篇。
3. 优先保证多主题覆盖，再按综合评分补足到 10 篇。

### 3.4 摘要生成

每篇入选论文/文章输出：

1. 核心内容中文摘要（2-4 句）
2. 工程启发（面向汽车研发）
3. 关键信息：来源、日期、作者、原文链接

### 3.5 日报管理

1. 生成“每日简报”并持久化存储。
2. 支持查看日报列表与指定日期详情。
3. 支持下载 Markdown 日报。
4. 支持手动触发指定日期生成。

### 3.6 Web 页面

1. 概览页：核心指标 + 主题/来源分布 + 最近日报
2. 论文库页：筛选、分页、导出 CSV
3. 论文详情页：元数据、摘要、工程启发
4. 每日简报页：生成、查看、下载

### 3.7 定时任务

1. 每日定时自动执行：
   - 采集
   - 生成当日 10 篇简报
2. 记录最近采集与简报生成时间。

## 4. 数据模型

### 4.1 research_articles

- id
- title
- authors
- abstract
- summary_cn
- engineering_takeaway
- category
- source_name
- source_type
- venue
- doi
- source_url
- published_date
- collected_at
- relevance_score
- quality_score
- freshness_score
- total_score

### 4.2 daily_digests

- id（yyyy-mm-dd）
- digest_date
- candidate_count
- selected_count（固定 10）
- content（Markdown）
- generated_at

### 4.3 daily_digest_items

- id
- digest_id
- article_id
- rank
- selection_reason

## 5. API 设计（MVP）

1. `GET /api/articles`
2. `GET /api/articles/{article_id}`
3. `GET /api/articles/export/csv`
4. `POST /api/collect/trigger`
5. `GET /api/digests/daily`
6. `POST /api/digests/daily/generate`
7. `GET /api/digests/daily/{digest_date}`
8. `GET /api/digests/daily/{digest_date}/download`
9. `GET /api/dashboard/overview`
10. `GET /api/system/status`

## 6. 非功能要求

1. 默认查询接口本地响应时间目标 < 500ms（MVP 测试环境）。
2. 网络失败不导致系统不可用（可回退本地种子数据）。
3. 数据结构可扩展，后续可接入更多来源（IEEE、SAE、Springer 等）。

## 7. 验收标准（与本次实现绑定）

1. 可以从 Web 页面手动触发采集与日报生成。
2. 系统每天可生成一份“10 篇入选”的日报。
3. 报告内容覆盖多个汽车技术主题，并有中文摘要与工程启发。
4. 可以筛选、查看、导出论文列表。
5. 提供系统状态、最近任务时间与仪表盘统计。

## 8. 版本说明

- **v1.0（本次交付）**：可运行的本地 Web MVP，具备采集、筛选、摘要、日报、展示全链路。
- **v1.1（后续）**：引入更高质量来源权重、关键词可配置、主题热度趋势分析。
- **v2.0（后续）**：接入 LLM 高质量摘要、双语输出、周报/月报自动化。
