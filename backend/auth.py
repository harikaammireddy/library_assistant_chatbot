"""User authentication with SQLite database."""
import sqlite3
import os
import secrets
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'library.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS tokens (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()


def register(username, email, password):
    """Register a new user. Returns (user_id, None) or (None, error_msg)."""
    if not username or not email or not password:
        return None, 'Username, email and password are required'
    if len(username) < 3:
        return None, 'Username must be at least 3 characters'
    if len(password) < 6:
        return None, 'Password must be at least 6 characters'
    conn = get_db()
    try:
        password_hash = generate_password_hash(password)
        conn.execute(
            'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
            (username.strip(), email.strip().lower(), password_hash)
        )
        conn.commit()
        user_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
        return user_id, None
    except sqlite3.IntegrityError as e:
        if 'username' in str(e).lower():
            return None, 'Username already exists'
        if 'email' in str(e).lower():
            return None, 'Email already registered'
        return None, 'Registration failed'
    finally:
        conn.close()


def login(username_or_email, password):
    """Login user. Returns (token, user_info) or (None, error_msg)."""
    if not username_or_email or not password:
        return None, 'Username/email and password are required'
    conn = get_db()
    try:
        row = conn.execute(
            'SELECT id, username, email, password_hash FROM users WHERE username = ? OR email = ?',
            (username_or_email.strip(), username_or_email.strip().lower())
        ).fetchone()
        if not row:
            return None, 'User not found'
        if not check_password_hash(row['password_hash'], password):
            return None, 'Invalid password'
        token = secrets.token_urlsafe(32)
        conn.execute('INSERT INTO tokens (token, user_id) VALUES (?, ?)', (token, row['id']))
        conn.commit()
        return token, {'id': row['id'], 'username': row['username'], 'email': row['email']}
    finally:
        conn.close()


def verify_token(token):
    """Verify token and return user info or None."""
    if not token:
        return None
    conn = get_db()
    try:
        row = conn.execute(
            'SELECT u.id, u.username, u.email FROM users u JOIN tokens t ON u.id = t.user_id WHERE t.token = ?',
            (token,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def logout(token):
    """Remove token (logout)."""
    if not token:
        return
    conn = get_db()
    try:
        conn.execute('DELETE FROM tokens WHERE token = ?', (token,))
        conn.commit()
    finally:
        conn.close()
