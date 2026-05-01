async function loadReports() {
  const res = await fetch('/api/digests/daily');
  const json = await res.json();
  const items = json.data.items || [];
  document.getElementById('reportTable').innerHTML = `
    <tr><th>日期</th><th>候选数</th><th>入选数</th><th>生成时间</th><th>操作</th></tr>
    ${items.map(x => `<tr><td>${x.digest_date}</td><td>${x.candidate_count}</td><td>${x.selected_count}</td><td>${x.generated_at}</td><td><button class="btn-secondary" onclick="viewReport('${x.digest_date}')">查看</button> <a class="btn-secondary" href="/api/digests/daily/${x.digest_date}/download">下载MD</a></td></tr>`).join('')}
  `;
}

async function viewReport(digestDate) {
  const res = await fetch(`/api/digests/daily/${digestDate}`);
  const json = await res.json();
  document.getElementById('reportContent').textContent = json.data.content;
}

document.getElementById('generateBtn').onclick = async () => {
  const digestDate = document.getElementById('digestDate').value.trim();
  const targetCount = Number(document.getElementById('targetCount').value || '10');
  await fetch('/api/digests/daily/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      digest_date: digestDate || null,
      target_count: Number.isFinite(targetCount) ? targetCount : 10,
    }),
  });
  await loadReports();
};

loadReports();
