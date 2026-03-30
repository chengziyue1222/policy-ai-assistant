const chat = document.getElementById('chat');
const inputBox = document.getElementById('inputBox');
const sendBtn = document.getElementById('sendBtn');
const welcome = document.getElementById('welcome');

function autoResize(el) {
  el.style.height = 'auto';
  el.style.height = Math.min(el.scrollHeight, 120) + 'px';
}

function handleKey(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMsg();
  }
}

function quickSend(text) {
  inputBox.value = text;
  autoResize(inputBox);
  sendMsg();
}

function newChat() {
  chat.innerHTML = '';
  if (welcome) {
    chat.appendChild(welcome);
    welcome.style.display = 'flex';
  }
}

function addRow(text, role) {
  const row = document.createElement('div');
  row.className = 'msg-row ' + role;
  const av = document.createElement('div');
  av.className = 'avatar ' + role;
  av.textContent = role === 'user' ? '我' : 'AI';
  const b = document.createElement('div');
  b.className = 'bubble ' + role;
  row.appendChild(av);
  row.appendChild(b);
  chat.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
  return b;
}

function addThinking() {
  const id = 'think_' + Date.now();
  const row = document.createElement('div');
  row.className = 'msg-row bot';
  row.id = id;
  row.innerHTML = '<div class="avatar bot">AI</div>'
    + '<div class="bubble bot">🤖 正在分析政策，请稍候'
    + '<span class="thinking-dot"></span><span class="thinking-dot"></span><span class="thinking-dot"></span></div>';
  chat.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
  return id;
}

function removeThinking(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

function typeText(el, text, done) {
  el.textContent = '';
  let i = 0;
  const timer = setInterval(() => {
    el.textContent += text[i] || '';
    i++;
    chat.scrollTop = chat.scrollHeight;
    if (i >= text.length) {
      clearInterval(timer);
      if (done) done();
    }
  }, 12);
}

function addCards(cards) {
  if (!cards || !cards.length) return;
  const row = document.createElement('div');
  row.className = 'cards-row';
  cards.slice(0, 3).forEach(c => {
    const card = document.createElement('div');
    card.className = 'card';
    card.innerHTML =
      '<div class="card-title">' + esc(c.title) + '</div>'
      + (c.desc ? '<div class="card-desc">' + esc(c.desc) + '</div>' : '')
      + '<div class="card-score">匹配度 ' + Math.round(c.score * 100) + '%</div>';
    card.onclick = () => {
      inputBox.value = '详细介绍「' + c.title + '」的申请材料和流程';
      autoResize(inputBox);
    };
    row.appendChild(card);
  });
  chat.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
}

function addSuggestions(suggestions) {
  if (!suggestions || !suggestions.length) return;
  const row = document.createElement('div');
  row.className = 'sugg-row';
  suggestions.forEach(s => {
    const btn = document.createElement('button');
    btn.className = 'sugg-btn';
    btn.textContent = '👉 ' + s;
    btn.onclick = () => {
      inputBox.value = s;
      autoResize(inputBox);
      sendMsg();
    };
    row.appendChild(btn);
  });
  chat.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
}

function esc(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

async function sendMsg() {
  const text = inputBox.value.trim();
  if (!text) return;

  // hide welcome screen
  if (welcome && welcome.parentNode) welcome.style.display = 'none';

  addRow(text, 'user');
  inputBox.value = '';
  inputBox.style.height = 'auto';
  sendBtn.disabled = true;

  const thinkId = addThinking();

  try {
    const res = await fetch('/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: text }),
    });
    const data = await res.json();
    removeThinking(thinkId);

    const bubble = addRow('', 'bot');
    typeText(bubble, data.answer, () => {
      addCards(data.cards);
      addSuggestions(data.suggestions);
    });
  } catch (e) {
    removeThinking(thinkId);
    const b = addRow('', 'bot');
    b.textContent = '请求失败，请检查服务是否正常运行。';
  } finally {
    sendBtn.disabled = false;
    inputBox.focus();
  }
}

// 加载分类侧边栏 + 政策计数
fetch('/list')
  .then(r => r.json())
  .then(cats => {
    const ul = document.getElementById('catList');
    if (!ul) return;
    ul.innerHTML = '';
    const total = Object.values(cats).reduce((a, b) => a + b.length, 0);
    const pc = document.getElementById('policyCount');
    if (pc) pc.textContent = total + ' 条政策';
    Object.entries(cats).slice(0, 8).forEach(([cat, items]) => {
      const li = document.createElement('li');
      li.textContent = cat + ' (' + items.length + ')';
      li.onclick = () => quickSend('查询' + cat + '相关政策');
      ul.appendChild(li);
    });
  })
  .catch(() => {
    const pc = document.getElementById('policyCount');
    if (pc) pc.textContent = '已就绪';
  });

inputBox.focus();
