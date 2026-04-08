const input    = document.getElementById('userInput');
const sendBtn  = document.getElementById('sendBtn');
const messages = document.getElementById('chatMessages');

document.addEventListener('DOMContentLoaded', function () {
  loadHistory();
});

input.addEventListener('keydown', function (e) {
  if (e.key === 'Enter') sendMessage();
});

function scrollToBottom() {
  messages.scrollTop = messages.scrollHeight;
}

function addMessage(text, sender) {
  const row = document.createElement('div');
  row.className = 'message ' + sender;

  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.textContent = sender === 'bot' ? '🌸' : '👤';

  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.innerHTML = text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>');

  row.appendChild(avatar);
  row.appendChild(bubble);
  messages.appendChild(row);
  scrollToBottom();
}

function addSQLMessage(sql) {
  const row = document.createElement('div');
  row.className = 'message bot';

  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.textContent = '🌸';

  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.style.fontFamily = 'monospace';
  bubble.style.fontSize = '12px';
  bubble.style.background = '#f0f4f0';
  bubble.style.color = '#2d6a4f';
  bubble.style.borderLeft = '3px solid #2d6a4f';
  bubble.style.padding = '8px 12px';
  bubble.innerHTML = '<strong>SQL:</strong><br>' + sql;

  row.appendChild(avatar);
  row.appendChild(bubble);
  messages.appendChild(row);
  scrollToBottom();
}

function addChartMessage(base64Image, chartType) {
  const row = document.createElement('div');
  row.className = 'message bot';

  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.textContent = '🌸';

  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.style.padding = '8px';

  const img = document.createElement('img');
  img.src = 'data:image/png;base64,' + base64Image;
  img.className = 'chart-image';
  img.style.maxWidth = '100%';
  img.style.borderRadius = '8px';
  img.style.display = 'block';

  const caption = document.createElement('div');
  caption.className = 'chart-caption';
  caption.textContent = chartType
    ? chartType.charAt(0).toUpperCase() + chartType.slice(1) + ' Chart'
    : 'Chart';

  const downloadBtn = document.createElement('a');
  downloadBtn.href = 'data:image/png;base64,' + base64Image;
  downloadBtn.download = 'chart_' + Date.now() + '.png';
  downloadBtn.className = 'download-btn';
  downloadBtn.textContent = '⬇ Download Chart';
  downloadBtn.style.marginTop = '8px';
  downloadBtn.style.display = 'inline-block';

  bubble.appendChild(img);
  bubble.appendChild(caption);
  bubble.appendChild(downloadBtn);
  row.appendChild(avatar);
  row.appendChild(bubble);
  messages.appendChild(row);
  scrollToBottom();
}

function showTyping() {
  const row = document.createElement('div');
  row.className = 'message bot typing';
  row.id = 'typingIndicator';

  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.textContent = '🌸';

  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.innerHTML = '<div class="dot"></div><div class="dot"></div><div class="dot"></div>';

  row.appendChild(avatar);
  row.appendChild(bubble);
  messages.appendChild(row);
  scrollToBottom();
}

function removeTyping() {
  const el = document.getElementById('typingIndicator');
  if (el) el.remove();
}

function loadHistory() {
  fetch('/history')
    .then(res => res.json())
    .then(data => {
      if (!data.messages || data.messages.length === 0) return;

      data.messages.forEach(msg => {
        const sender = msg.role === 'user' ? 'user' : 'bot';
        addMessage(msg.content, sender);

        if (msg.graph_data) {
          addChartMessage(msg.graph_data, null);
        }
      });
    })
    .catch(err => console.error('Could not load history:', err));
}

function sendMessage() {
  const text = input.value.trim();
  if (!text) return;

  addMessage(text, 'user');
  input.value = '';
  sendBtn.disabled = true;
  input.disabled = true;

  showTyping();

  fetch('/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question: text })
  })
  .then(res => res.json())
  .then(data => {
    removeTyping();

    if (data.detail) {
      addMessage('Error: ' + data.detail, 'bot');
    } else {
      addMessage(data.answer, 'bot');

      if (data.sql) {
        addSQLMessage(data.sql);
      }

      if (data.chart) {
        addChartMessage(data.chart, data.chart_type);
      }
    }

    sendBtn.disabled = false;
    input.disabled = false;
    input.focus();
  })
  .catch(() => {
    removeTyping();
    addMessage('Sorry, something went wrong. Is the server running?', 'bot');
    sendBtn.disabled = false;
    input.disabled = false;
    input.focus();
  });
}

function clearChat() {
  if (!confirm('Clear the chat history?')) return;

  fetch('/history/clear', { method: 'POST' })
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        messages.innerHTML = '';
        const row = document.createElement('div');
        row.className = 'message bot';
        const avatar = document.createElement('div');
        avatar.className = 'avatar';
        avatar.textContent = '🌸';
        const bubble = document.createElement('div');
        bubble.className = 'bubble';
        bubble.textContent = "Hi! I'm your flower shop assistant. Ask me anything!";
        row.appendChild(avatar);
        row.appendChild(bubble);
        messages.appendChild(row);
      }
    })
    .catch(() => addMessage('Could not clear history. Try again.', 'bot'));
}