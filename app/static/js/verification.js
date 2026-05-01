async function loadStatus() {
  const res = await fetch('/api/system/status');
  const json = await res.json();
  document.getElementById('statusText').textContent = JSON.stringify(json.data, null, 2);
}

document.getElementById('refreshStatus').onclick = loadStatus;
loadStatus();
