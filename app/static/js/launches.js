let page = 1;
let initialSource = '';

function applyQueryFilters() {
  const query = new URLSearchParams(window.location.search);
  const keyword = query.get('keyword');
  const category = query.get('category');
  initialSource = query.get('source') || '';
  if (keyword) document.getElementById('keyword').value = keyword;
  if (category) document.getElementById('category').value = category;
}

async function loadArticles() {
  const keyword = document.getElementById('keyword').value.trim();
  const category = document.getElementById('category').value;
  const source = document.getElementById('source').value;
  const qs = new URLSearchParams({
    page: String(page),
    page_size: '20',
    sort_by: 'published_date',
    sort_order: 'desc',
  });
  if (keyword) qs.set('keyword', keyword);
  if (category) qs.set('category', category);
  if (source) qs.set('source', source);

  const res = await fetch(`/api/articles?${qs.toString()}`);
  const json = await res.json();
  const data = json.data;

  const sourceSelect = document.getElementById('source');
  const currentSource = sourceSelect.value || initialSource;
  if (sourceSelect.options.length === 1) {
    for (const item of data.sources || []) {
      const opt = document.createElement('option');
      opt.value = item;
      opt.textContent = item;
      sourceSelect.appendChild(opt);
    }
    if (currentSource) sourceSelect.value = currentSource;
    initialSource = '';
  }

  document.getElementById('articleTable').innerHTML = `
    <tr><th>标题（英文）</th><th>标题（中文）</th><th>主题</th><th>来源</th><th>日期</th><th>综合评分</th><th>操作</th></tr>
    ${data.items.map(x => `<tr><td>${x.title}</td><td>${x.title_cn || ''}</td><td>${x.category}</td><td>${x.source_name}</td><td>${x.published_date}</td><td>${x.total_score.toFixed(3)}</td><td><a class="text-green-700" href="/articles/${x.id}">详情</a></td></tr>`).join('')}
  `;

  const totalPages = Math.ceil(data.meta.total / data.meta.page_size) || 1;
  document.getElementById('pager').innerHTML = `
    第 ${data.meta.page}/${totalPages} 页，共 ${data.meta.total} 条
    <button class="btn-secondary ml-2" ${data.meta.page <= 1 ? 'disabled' : ''} id="prevBtn">上一页</button>
    <button class="btn-secondary ml-2" ${data.meta.page >= totalPages ? 'disabled' : ''} id="nextBtn">下一页</button>
  `;
  const prevBtn = document.getElementById('prevBtn');
  const nextBtn = document.getElementById('nextBtn');
  if (prevBtn) prevBtn.onclick = () => { page -= 1; loadArticles(); };
  if (nextBtn) nextBtn.onclick = () => { page += 1; loadArticles(); };
}

document.getElementById('searchBtn').onclick = () => {
  page = 1;
  const keyword = document.getElementById('keyword').value.trim();
  const category = document.getElementById('category').value;
  const source = document.getElementById('source').value;
  const query = new URLSearchParams();
  if (keyword) query.set('keyword', keyword);
  if (category) query.set('category', category);
  if (source) query.set('source', source);
  const nextUrl = query.toString() ? `/articles?${query.toString()}` : '/articles';
  history.replaceState(null, '', nextUrl);
  loadArticles();
};

document.getElementById('collectBtn').onclick = async () => {
  const msg = document.getElementById('collectMsg');
  msg.textContent = '采集中...';
  try {
    const res = await fetch('/api/collect/trigger', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ days_back: 14, per_source: 30 }),
    });
    const json = await res.json();
    msg.textContent = `完成：抓取${json.data.fetched}，去重${json.data.deduped}，新增${json.data.inserted}`;
    page = 1;
    await loadArticles();
  } catch (e) {
    msg.textContent = `采集失败：${String(e)}`;
  }
};

applyQueryFilters();
loadArticles();
