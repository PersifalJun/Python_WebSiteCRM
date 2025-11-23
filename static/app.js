const form = document.getElementById('leadForm');
const input = document.getElementById('oneLine');
const statusBox = document.getElementById('status');
const btn = document.getElementById('sendBtn');

function setStatus(msg, type = '') {
  statusBox.className = `status ${type}`.trim();
  statusBox.textContent = msg || '';
}

async function submitLead() {
  const line = (input.value || '').trim();
  if (!line) {
    setStatus('Введите строку с данными', 'error');
    return;
  }

  btn.disabled = true;
  setStatus('Отправляю...');

  try {
    const r = await fetch('/api/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ line })
    });

    const data = await r.json().catch(() => ({}));

    if (r.ok && data.ok) {
      setStatus('Готово! Заявка отправлена.', 'success');
      input.value = '';
    } else if (r.status === 409) {
      const msg = data.message || data.error || 'Заявка с таким телефоном уже существует';
      setStatus(msg, 'error');
    } else {
      const detail = data.error || data.detail || `HTTP ${r.status}`;
      setStatus(`Ошибка: ${detail}`, 'error');
    }
  } catch (e) {
    setStatus(`Сеть/сервер недоступен: ${e}`, 'error');
  } finally {
    btn.disabled = false;
  }
}

btn.addEventListener('click', submitLead);
input.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') submitLead();
});
