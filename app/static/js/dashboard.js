function toArticlesLink(params = {}) {
  const query = new URLSearchParams(params);
  const suffix = query.toString();
  return suffix ? `/articles?${suffix}` : '/articles';
}

async function loadOverview() {
  const res = await fetch('/api/dashboard/overview');
  const json = await res.json();
  const data = json.data;

  const cards = [
    ['文章总数', data.cards.total_articles, toArticlesLink()],
    ['今日入选条数', data.cards.today_selected, '/digests'],
    ['覆盖主题数', data.cards.covered_categories, '#categoryChart'],
    ['最近采集时间', data.cards.latest_collect_at || '暂无', '/sources'],
  ];
  document.getElementById('cards').innerHTML = cards
    .map(([k, v, link]) => `<div class="card"><h4>${k}</h4><p><a class="card-link" href="${link}">${v}</a></p></div>`)
    .join('');

  const categoryChart = echarts.init(document.getElementById('categoryChart'));
  const categoryData = data.category_breakdown.map(x => ({ name: x.category, value: x.count }));
  categoryChart.setOption({
    tooltip: { trigger: 'item' },
    series: [{ type: 'pie', radius: ['45%', '72%'], data: categoryData }],
  });
  categoryChart.on('click', (params) => {
    window.location.href = toArticlesLink({ category: params.name });
  });

  const quickLinks = document.getElementById('categoryQuickLinks');
  quickLinks.innerHTML = data.category_breakdown
    .map(x => `<a class="category-pill" href="${toArticlesLink({ category: x.category })}">${x.category}（${x.count}）</a>`)
    .join('');

  const sourceChart = echarts.init(document.getElementById('sourceChart'));
  sourceChart.setOption({
    xAxis: { type: 'category', data: data.source_breakdown.map(x => x.source), axisLabel: { interval: 0, rotate: 20 } },
    yAxis: { type: 'value' },
    series: [{ type: 'bar', data: data.source_breakdown.map(x => x.count), itemStyle: { color: '#15803d' } }],
  });

  const latestRows = data.latest_articles || [];
  document.getElementById('latestArticleTable').innerHTML = `
    <tr><th>标题（英文）</th><th>标题（中文）</th><th>主题</th><th>来源</th><th>日期</th><th>评分</th></tr>
    ${latestRows.map(x => `<tr><td><a class="text-green-700" href="/articles/${x.id}">${x.title}</a></td><td>${x.title_cn || ''}</td><td>${x.category}</td><td>${x.source_name}</td><td>${x.published_date}</td><td>${x.total_score.toFixed(3)}</td></tr>`).join('')}
  `;

  const digestRows = data.recent_digests || [];
  document.getElementById('digestTable').innerHTML = `
    <tr><th>日期</th><th>候选数</th><th>入选数</th><th>生成时间</th><th>操作</th></tr>
    ${digestRows.map(x => `<tr><td>${x.digest_date}</td><td>${x.candidate_count}</td><td>${x.selected_count}</td><td>${x.generated_at}</td><td><a class="text-green-700" href="/digests">查看</a></td></tr>`).join('')}
  `;
}

loadOverview();
