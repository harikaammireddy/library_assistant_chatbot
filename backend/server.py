from flask import Flask, request, jsonify
from flask_cors import CORS
from chatbot import process_message, search_books
from auth import init_db, register, login, verify_token, logout
import json
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'library-assistant-secret-key')
CORS(app, supports_credentials=True)

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

# Initialize database on startup
init_db()


def get_user_from_request():
    """Get user from Authorization header or token param."""
    auth = request.headers.get('Authorization')
    token = request.args.get('token') if request.method == 'GET' else None
    if not token and auth and auth.startswith('Bearer '):
        token = auth[7:]
    data = request.get_json(silent=True) or {}
    if not token:
        token = data.get('token')
    if token:
        user = verify_token(token)
        return user
    return None


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'message': 'Library Assistant Backend is running'})


@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    if not username or not email or not password:
        return jsonify({'error': 'Username, email and password are required'}), 400
    user_id, err = register(username, email, password)
    if err:
        return jsonify({'error': err}), 400
    return jsonify({'success': True, 'message': 'Registration successful. Please login.'})


@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json() or {}
    username_or_email = data.get('username', '').strip() or data.get('email', '').strip()
    password = data.get('password', '')
    if not username_or_email or not password:
        return jsonify({'error': 'Username/email and password are required'}), 400
    token, result = login(username_or_email, password)
    if not token:
        return jsonify({'error': result}), 401
    return jsonify({'success': True, 'token': token, 'user': result})


@app.route('/api/logout', methods=['POST'])
def api_logout():
    user = get_user_from_request()
    data = request.get_json(silent=True) or {}
    token = data.get('token') or (request.headers.get('Authorization') or '').replace('Bearer ', '')
    if token:
        logout(token)
    return jsonify({'success': True})


@app.route('/api/me', methods=['GET'])
def api_me():
    user = get_user_from_request()
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    return jsonify({'user': dict(user)})


@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json() or {}
    message = data.get('message')
    session_id = data.get('session_id', 'default')
    user = get_user_from_request()
    user_id = user['id'] if user else None
    if not message or not isinstance(message, str):
        return jsonify({'error': 'Message is required'}), 400
    response = process_message(message.strip(), session_id, user_id)
    return jsonify(response)


@app.route('/api/books', methods=['GET'])
def books():
    with open(os.path.join(DATA_DIR, 'books.json'), encoding='utf-8') as f:
        results = json.load(f)
    q = request.args.get('q')
    author = request.args.get('author')
    genre = request.args.get('genre')
    isbn = request.args.get('isbn')
    if q:
        query = q.lower()
        results = [b for b in results if query in b['title'].lower() or query in b['author'].lower() or query in b['genre'].lower()]
    if author:
        results = [b for b in results if author.lower() in b['author'].lower()]
    if genre:
        results = [b for b in results if genre.lower() in b['genre'].lower()]
    if isbn:
        results = [b for b in results if b['isbn'] == isbn]
    return jsonify(results)


@app.route('/api/policies', methods=['GET'])
def policies():
    with open(os.path.join(DATA_DIR, 'policies.json'), encoding='utf-8') as f:
        return jsonify(json.load(f))


@app.route('/api/history', methods=['GET'])
def history():
    from storage import get_searches, get_borrowings
    session_id = request.args.get('session_id', 'default')
    user = get_user_from_request()
    user_id = user['id'] if user else None
    searches = get_searches(session_id, user_id)
    borrowings = get_borrowings(session_id, user_id)
    return jsonify({'searches': searches[-20:], 'borrowings': borrowings[-20:]})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3001, debug=False)
