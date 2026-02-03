const API_URL = 'http://localhost:3001';

// Auth - load auth.js for getToken, getUser, logout
function getToken() { return localStorage.getItem('library_token'); }
function getUser() { try { return JSON.parse(localStorage.getItem('library_user') || 'null'); } catch { return null; } }

function getSessionId() {
  let id = localStorage.getItem('library_session_id');
  if (!id) {
    id = 'sess_' + Date.now() + '_' + Math.random().toString(36).slice(2);
    localStorage.setItem('library_session_id', id);
  }
  return id;
}

const messagesEl = document.getElementById('messages');
const inputEl = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const statusEl = document.getElementById('connectionStatus');
const historyBtn = document.getElementById('historyBtn');
const historyPanel = document.getElementById('historyPanel');
const historyList = document.getElementById('historyList');
const historyEmpty = document.getElementById('historyEmpty');
const clearBtn = document.getElementById('clearBtn');
const closeHistory = document.getElementById('closeHistory');
const loginLink = document.getElementById('loginLink');
const logoutBtn = document.getElementById('logoutBtn');
const userNameEl = document.getElementById('userName');

// Update auth UI
function updateAuthUI() {
  if (!userNameEl || !loginLink || !logoutBtn) return;
  const user = getUser();
  const token = getToken();
  if (token && user) {
    userNameEl.textContent = user.username;
    userNameEl.style.display = 'inline';
    if (loginLink) loginLink.style.display = 'none';
    if (logoutBtn) logoutBtn.style.display = 'inline-flex';
  } else {
    if (userNameEl) userNameEl.style.display = 'none';
    if (loginLink) loginLink.style.display = 'inline-flex';
    if (logoutBtn) logoutBtn.style.display = 'none';
  }
}

// Logout
function doLogout() {
  const token = getToken();
  if (token) {
    fetch(`${API_URL}/api/logout`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token }) }).catch(() => {});
  }
  localStorage.removeItem('library_token');
  localStorage.removeItem('library_user');
  updateAuthUI();
}

const WELCOME_HTML = `
  <div class="message bot welcome-msg">
    <div class="avatar">🤖</div>
    <div class="bubble">
      <p>Hello! I'm your Library Assistant. Type <strong>anything</strong> to get book suggestions:</p>
      <ul>
        <li>Author: <em>"Books by J.K. Rowling"</em></li>
        <li>Genre: <em>"Fantasy books"</em></li>
        <li>Topic: <em>"Recommend something fun"</em> or <em>"Adventure books"</em></li>
        <li>Borrow: <em>"I want to borrow Harry Potter"</em></li>
      </ul>
      <p>Use <strong>History</strong> to see past searches, <strong>Clear</strong> to start fresh.</p>
    </div>
  </div>
`;

// Format bot response (simple **bold** support)
function formatResponse(text) {
  return text
    .replace(/\*\*(.+?)\*\*/g, '<strong class="bold">$1</strong>')
    .replace(/\n/g, '<br>');
}

function addMessage(content, isUser) {
  const div = document.createElement('div');
  div.className = `message ${isUser ? 'user' : 'bot'}`;
  
  if (isUser) {
    div.innerHTML = `
      <div class="avatar"></div>
      <div class="bubble"><p>${escapeHtml(content)}</p></div>
    `;
  } else {
    div.innerHTML = `
      <div class="avatar">🤖</div>
      <div class="bubble"><p>${formatResponse(escapeHtml(content))}</p></div>
    `;
  }
  
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function addTypingIndicator() {
  const div = document.createElement('div');
  div.className = 'message bot';
  div.id = 'typingIndicator';
  div.innerHTML = `
    <div class="avatar">🤖</div>
    <div class="bubble typing">
      <span></span><span></span><span></span>
    </div>
  `;
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function removeTypingIndicator() {
  document.getElementById('typingIndicator')?.remove();
}

// Clear chat - reset to welcome message
function clearChat() {
  const welcome = messagesEl.querySelector('.welcome-msg');
  messagesEl.innerHTML = '';
  messagesEl.insertAdjacentHTML('beforeend', WELCOME_HTML);
  messagesEl.scrollTop = 0;
}

// Load and display search history
async function loadHistory() {
  try {
    let url = `${API_URL}/api/history?session_id=${encodeURIComponent(getSessionId())}`;
    const token = getToken();
    if (token) url += `&token=${encodeURIComponent(token)}`;
    const res = await fetch(url);
    const data = await res.json();
    const searches = data.searches || [];
    
    historyEmpty.style.display = searches.length ? 'none' : 'block';
    historyList.querySelectorAll('.history-item').forEach(el => el.remove());
    
    if (searches.length) {
      searches.reverse().forEach(s => {
        const item = document.createElement('button');
        item.className = 'history-item';
        item.textContent = `"${s.query}" (${s.results} result${s.results !== 1 ? 's' : ''})`;
        item.onclick = () => {
          inputEl.value = s.query;
          historyPanel.classList.remove('open');
          sendMessage();
        };
        historyList.appendChild(item);
      });
    }
  } catch {
    historyEmpty.textContent = 'Could not load history.';
    historyEmpty.style.display = 'block';
  }
}

// Toggle history panel
function toggleHistory() {
  historyPanel.classList.toggle('open');
  if (historyPanel.classList.contains('open')) {
    loadHistory();
  }
}

async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text) return;

  inputEl.value = '';
  sendBtn.disabled = true;
  addMessage(text, true);
  addTypingIndicator();

  try {
    const payload = { message: text, session_id: getSessionId() };
    const token = getToken();
    if (token) payload.token = token;
    const res = await fetch(`${API_URL}/api/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    
    const data = await res.json();
    removeTypingIndicator();
    
    if (data.text) {
      addMessage(data.text, false);
    } else {
      addMessage('Sorry, I encountered an error. Please try again.', false);
    }
    
    // Refresh history if panel is open
    if (historyPanel.classList.contains('open')) {
      loadHistory();
    }
  } catch (err) {
    removeTypingIndicator();
    addMessage('Unable to connect. Make sure the backend is running (python server.py in the backend folder).', false);
  }

  sendBtn.disabled = false;
}

async function checkConnection() {
  try {
    const res = await fetch(`${API_URL}/api/health`);
    const data = await res.json();
    statusEl.textContent = '● Connected';
    statusEl.classList.add('connected');
    statusEl.classList.remove('error');
  } catch {
    statusEl.textContent = '● Backend offline';
    statusEl.classList.add('error');
    statusEl.classList.remove('connected');
  }
}

// Event listeners
sendBtn.addEventListener('click', sendMessage);
inputEl.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

clearBtn.addEventListener('click', clearChat);
historyBtn.addEventListener('click', toggleHistory);
closeHistory.addEventListener('click', () => historyPanel.classList.remove('open'));
logoutBtn.addEventListener('click', doLogout);

updateAuthUI();
checkConnection();
setInterval(checkConnection, 30000);
