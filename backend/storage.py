"""History storage for searches and borrowings - now user-aware."""
import json
import os
from datetime import datetime, timedelta

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
HISTORY_FILE = os.path.join(DATA_DIR, 'history.json')


def _load():
    try:
        with open(HISTORY_FILE, encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _save(data):
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


def _session_key(session_id, user_id=None):
    """Use user_id if available, else session_id."""
    return f"user_{user_id}" if user_id else f"sess_{session_id}"


def add_search(session_id, query, results_count, user_id=None):
    data = _load()
    key = _session_key(session_id, user_id)
    if key not in data:
        data[key] = {'searches': [], 'borrowings': []}
    data[key]['searches'].append({
        'query': query,
        'results': results_count,
        'timestamp': datetime.now().isoformat()
    })
    data[key]['searches'] = data[key]['searches'][-50:]
    _save(data)


def add_borrowing(session_id, book_title, book_author, due_date, user_id=None):
    data = _load()
    key = _session_key(session_id, user_id)
    if key not in data:
        data[key] = {'searches': [], 'borrowings': []}
    data[key]['borrowings'].append({
        'title': book_title,
        'author': book_author,
        'borrowed_date': datetime.now().strftime('%Y-%m-%d'),
        'due_date': due_date
    })
    _save(data)


def get_searches(session_id, user_id=None):
    data = _load()
    key = _session_key(session_id, user_id)
    return data.get(key, {}).get('searches', [])


def get_borrowings(session_id, user_id=None):
    data = _load()
    key = _session_key(session_id, user_id)
    return data.get(key, {}).get('borrowings', [])
