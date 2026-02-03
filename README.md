# Library Assistant Chatbot

An intelligent conversational system that assists library patrons with book catalogs, borrowing policies, and library services.

## Project Overview

The Library Assistant Chatbot provides quick access to:
- **Login / Register** – User accounts with SQLite database
- **Book Search** – by title, author, genre, or ISBN (compressed catalog display)
- **Borrow Books** – "I want to borrow [title]" with due date confirmation
- **Borrowing History** – view past borrowed items
- **Search History** – view past searches
- **Borrowing Policies** – loan duration, renewals, fines, membership

## Project Structure

```
intel project/
├── frontend/
│   ├── index.html      # Chat interface
│   ├── login.html      # Login page
│   ├── register.html   # Register page
│   ├── about.html     # About page
│   ├── styles.css     # UI styles
│   └── app.js         # Chat logic & API integration
├── backend/
│   ├── server.py       # Flask API server (Python)
│   ├── auth.py         # User auth & SQLite database
│   ├── chatbot.py      # NLP intent recognition & response logic
│   ├── storage.py      # History storage (searches, borrowings)
│   └── data/
│       ├── books.json      # Book catalog
│       ├── policies.json   # Borrowing policies
│       ├── history.json    # User history (auto-generated)
│       └── library.db     # SQLite database (users, tokens)
└── README.md
```

## Running the Project

### 1. Start the Backend (choose one)

**Option A – Python (no npm needed):** Double-click `backend/start_python.bat`

Or from terminal:
```bash
cd backend
pip install flask flask-cors
python server.py
```

**Option B – Node.js:** Double-click `backend/start.bat` or run:
```bash
cd backend
npm install
npm start
```

The API runs at `http://localhost:3001`.

### Fix: "npm is not recognized"

Use the **Python backend** instead: double-click `backend/start_python.bat`. Python is often pre-installed on Windows. If needed, install from [python.org](https://www.python.org/downloads/).

### 2. Open the Frontend

**Option A:** Open `frontend/index.html` directly in a browser.

**Option B:** Use a local server (recommended for CORS):

```bash
cd frontend
npx serve .
```

Then open `http://localhost:3000`.

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/register` | POST | Register (username, email, password) |
| `/api/login` | POST | Login (username/email, password) |
| `/api/logout` | POST | Logout (token in body) |
| `/api/health` | GET | Health check |
| `/api/chat` | POST | Chat with the bot (body: `{ "message": "...", "token": "..." }`) |
| `/api/books` | GET | Search books |
| `/api/policies` | GET | Get borrowing policies |
| `/api/history` | GET | Get search & borrowing history |

## Chatbot Capabilities

| Intent | Example Queries |
|--------|-----------------|
| Search books | "Find books by J.K. Rowling", "Search for 1984" |
| Borrow book | "I want to borrow Harry Potter and the Philosopher's Stone" |
| Borrowing history | "Show me my borrowing history" |
| Search history | "Show my past searches" |
| Borrowing policy | "What are the library's borrowing policies?", "How long can I borrow?" |
| Help | "Help", "What can you do?" |

## Technologies

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python (Flask)
- **Database:** SQLite (users, tokens)
- **NLP:** Keyword-based intent recognition
- **Data:** JSON (books, policies, history)

## Customization

- **Add books:** Edit `backend/data/books.json`
- **Update policies:** Edit `backend/data/policies.json`
- **Extend intents:** Modify `backend/chatbot.js` – `detectIntent()` and `processMessage()`
