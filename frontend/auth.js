/** Auth helpers - token and user management */
const API_URL = 'http://localhost:3001';

function getToken() {
  return localStorage.getItem('library_token');
}

function getUser() {
  try {
    return JSON.parse(localStorage.getItem('library_user') || 'null');
  } catch {
    return null;
  }
}

function isLoggedIn() {
  return !!getToken();
}

function logout() {
  const token = getToken();
  if (token) {
    fetch(`${API_URL}/api/logout`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token })
    }).catch(() => {});
  }
  localStorage.removeItem('library_token');
  localStorage.removeItem('library_user');
}
