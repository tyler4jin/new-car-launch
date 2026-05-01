async function loadDetail() {
  const res = await fetch(`/api/articles/${window.ARTICLE_ID}`);
  const json = await res.json();
  const x = json.data;

  const basisText = x.summary_basis === 'full_text' ? '通读全文' : '基于摘要（全文暂不可得）';
  const fullTextMeta = x.full_text_length > 0 ? `，全文解析长度：${x.full_text_length} 字符` : '';
  const fullTextLink = x.full_text_url
    ? `<p class="text-sm mt-1"><a class="text-green-700 underline" href="${x.full_text_url}" target="_blank">打开全文解析来源</a></p>`
    : '';

  document.getElementById('articleInfo').innerHTML = `
    <h2 class="panel-title">${x.title}</h2>
    <p class="text-sm mt-1">中文标题：${x.title_cn || '暂无'}</p>
    <p class="text-sm">主题：${x.category} | 来源：${x.source_name} | 类型：${x.source_type}</p>
    <p class="text-sm mt-1">期刊/会议：${x.venue || '未标注'} | 发表日期：${x.published_date}</p>
    <p class="text-sm mt-1">作者：${x.authors || '未知作者'}</p>
    <p class="text-sm mt-1">总结依据：${basisText}${fullTextMeta}</p>
    <p class="text-sm mt-1">评分：相关性 ${x.relevance_score.toFixed(3)} / 来源质量 ${x.quality_score.toFixed(3)} / 新鲜度 ${x.freshness_score.toFixed(3)} / 综合 ${x.total_score.toFixed(3)}</p>
    <p class="text-sm mt-2"><a class="text-green-700 underline" href="${x.source_url}" target="_blank">打开原文链接</a></p>
    ${fullTextLink}
  `;

  document.getElementById('summaryCn').textContent = x.summary_cn || '暂无';
  document.getElementById('takeaway').textContent = x.engineering_takeaway || '暂无';
  document.getElementById('abstractCnFull').textContent = x.abstract_cn_full || '暂无';
  document.getElementById('abstractText').textContent = x.abstract || '暂无';
}

loadDetail();
