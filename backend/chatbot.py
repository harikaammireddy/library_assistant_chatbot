"""Library Assistant Chatbot - Intent recognition and response logic."""
import json
import os
import re
from datetime import datetime, timedelta

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
with open(os.path.join(DATA_DIR, 'books.json'), encoding='utf-8') as f:
    books = json.load(f)
with open(os.path.join(DATA_DIR, 'policies.json'), encoding='utf-8') as f:
    policies = json.load(f)

try:
    from storage import add_search, add_borrowing, get_searches, get_borrowings
except ImportError:
    def add_search(*_): pass
    def add_borrowing(*_): pass
    def get_searches(_): return []
    def get_borrowings(_): return []


def detect_intent(message):
    text = message.lower().strip()
    if any(k in text for k in ['borrowing history', 'my history', 'past borrow', 'borrowed books', 'show me my', 'what have i borrowed']):
        return 'borrowing_history'
    if any(k in text for k in ['search history', 'past searches', 'previous queries', 'my searches']):
        return 'search_history'
    if any(k in text for k in ['policy', 'policies', 'rules']) or 'how long' in text or 'borrowing limit' in text:
        return 'borrowing_policy'
    if any(k in text for k in ['i want to borrow', 'i\'d like to borrow', 'can i borrow', 'check out']):
        return 'borrow_book'
    if any(k in text for k in ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening']):
        return 'greeting'
    if any(k in text for k in ['bye', 'goodbye']):
        return 'goodbye'
    if any(k in text for k in ['help', 'what can you do', 'how does this work', 'options']):
        return 'help'
    if any(k in text for k in ['search', 'find', 'look for', 'book', 'books by', 'author', 'genre']):
        return 'search_book'
    if any(k in text for k in ['available', 'availability', 'in stock']):
        return 'availability'
    if 'borrow' in text:
        return 'borrow_book'
    if any(k in text for k in ['renew', 'fine', 'fines', 'membership', 'card', 'limit', 'duration']):
        return 'borrowing_policy'
    if len(text) >= 2:
        return 'search_book'  # Default: treat as book search (flexible like ChatGPT)
    return 'unclear'


# Map generic prompts to genres/keywords for relevant book suggestions
PROMPT_TO_GENRE = {
    'adventure': ['fantasy', 'fiction', 'adventure'],
    'fun': ['fantasy', 'fiction', 'romance'],
    'exciting': ['fantasy', 'science fiction'],
    'romance': ['romance', 'fiction'],
    'love': ['romance', 'fiction'],
    'fantasy': ['fantasy'],
    'sci-fi': ['science fiction', 'fantasy'],
    'science': ['science fiction', 'technology'],
    'technology': ['technology'],
    'programming': ['technology'],
    'python': ['technology'],
    'classic': ['fiction', 'classic'],
    'fiction': ['fiction'],
    'teen': ['fantasy', 'fiction'],
    'young': ['fantasy', 'fiction'],
    'recommend': ['fiction', 'fantasy', 'romance'],
    'suggest': ['fiction', 'fantasy', 'romance'],
    'something': ['fiction', 'fantasy'],
    'good': ['fiction', 'fantasy'],
    'interesting': ['fiction', 'fantasy', 'romance'],
}


def extract_search_terms(message):
    """Extract meaningful search terms - flexible like RegExp/partial match."""
    stop_words = {
        'find', 'search', 'look', 'for', 'book', 'books', 'by', 'about', 'author', 'title',
        'genre', 'isbn', 'the', 'a', 'an', 'want', 'borrow', 'i', 'in', 'or', 'to', 'called',
        'me', 'it', 'is', 'are', 'can', 'you', 'show', 'get', 'give', 'list', 'all', 'please'
    }
    # Normalize: lowercase, keep letters/numbers, split on non-word chars
    raw = message.lower().strip()
    words = re.findall(r'[a-z0-9.]+', raw)
    terms = [w for w in words if len(w) >= 2 and w not in stop_words]
    return terms if terms else [w for w in words if len(w) >= 1]


def search_books(query):
    """
    Flexible search - matches if ANY term appears in title, author, genre, or ISBN.
    For generic prompts (recommend, suggest, adventure, fun), map to relevant genres.
    Returns relevant results like ChatGPT - only shows error when truly no match.
    """
    terms = extract_search_terms(query)
    text_lower = query.lower()
    # Check for generic prompts - suggest books by genre
    for keyword, genres in PROMPT_TO_GENRE.items():
        if keyword in text_lower:
            results = []
            for b in books:
                g = b['genre'].lower()
                alts = [x.lower() for x in b.get('altGenres', [])]
                if any(gen in g or gen in alts for gen in genres):
                    results.append(b)
            if results:
                return results
    if not terms:
        return books  # Empty query = show all books
    results = []
    for b in books:
        title_l = b['title'].lower()
        author_l = b['author'].lower()
        genre_l = b['genre'].lower()
        fields = [title_l, author_l, genre_l, b.get('isbn', '')]
        fields.extend(t.lower() for t in b.get('altTitles', []))
        fields.extend(t.lower() for t in b.get('altGenres', []))
        if any(term in field for term in terms for field in fields):
            results.append(b)
    return results


def find_book_by_title(message):
    """Find a book when user says 'I want to borrow [title]'."""
    text = message.lower()
    for phrase in ['i want to borrow', 'borrow', 'check out', 'i\'d like to borrow', 'can i borrow']:
        text = text.replace(phrase, '').strip()
    text = text.strip('"\'').strip()
    if not text:
        return None
    for b in books:
        if text in b['title'].lower() or b['title'].lower() in text:
            return b
        if any(text in t.lower() for t in b.get('altTitles', [])):
            return b
    results = search_books(text)
    return results[0] if results else None


def get_policy_response(topic):
    t = topic.lower()
    if 'loan' in t or 'duration' in t or 'how long' in t:
        ld = policies['loanDuration']
        return f"**Loan Duration:**\n• Standard books: {ld['standard']}\n• New releases: {ld['newReleases']}\n• Reference books: {ld['reference']}"
    if 'renew' in t:
        r = policies['renewal']
        return f"**Renewal Policy:**\n• Maximum {r['maxRenewals']} renewals\n• Each renewal: {r['renewalPeriod']}\n• {r['conditions']}"
    if 'fine' in t or 'late' in t:
        f = policies['fines']
        return f"**Fines:**\n• {f['dailyRate']}\n• Maximum: {f['maxFine']}\n• Grace period: {f['gracePeriod']}"
    if 'member' in t or 'card' in t or 'register' in t:
        m = policies['membership']
        return f"**Membership:**\n• {m['eligibility']}\n• Registration: {m['registration']}\n• Card replacement: {m['cardReplacement']}"
    if 'limit' in t:
        l = policies['limits']
        return f"**Borrowing Limits:**\n• Maximum {l['maxBooks']} books at a time\n• Maximum {l['maxHolds']} holds"
    ld, r, f, l = policies['loanDuration'], policies['renewal'], policies['fines'], policies['limits']
    return f"**Borrowing Policies Summary:**\n• Loan: {ld['standard']}\n• Renewals: {r['maxRenewals']} ({r['renewalPeriod']})\n• Fines: {f['dailyRate']}\n• Limits: {l['maxBooks']} books, {l['maxHolds']} holds"


def format_book_compressed(book):
    """Compressed catalog format - compact display."""
    status = '✓' if book['available'] else '✗'
    return f"{status} **{book['title']}** | {book['author']} | {book['genre']}"


def format_book_result(book):
    status = '✓ Available' if book['available'] else '✗ Checked out'
    return f"**{book['title']}** by {book['author']}\nGenre: {book['genre']} | {status}\nLocation: {book['location']}"


def process_message(message, session_id='default', user_id=None):
    intent = detect_intent(message)

    if intent == 'greeting':
        return {'text': "Hello! I'm your Library Assistant. I can help you search for books, borrow items, check borrowing policies, and view your history. What would you like to do?", 'type': 'text'}

    if intent == 'goodbye':
        return {'text': "Goodbye! Feel free to return anytime if you need more help. Happy reading!", 'type': 'text'}

    if intent == 'help':
        return {'text': "**I can help you with:**\n\n• **Search books** – \"Find books by J.K. Rowling\" or \"Search for 1984\"\n• **Borrow a book** – \"I want to borrow Harry Potter and the Philosopher's Stone\"\n• **Borrowing history** – \"Show me my borrowing history\"\n• **Search history** – \"Show my past searches\"\n• **Borrowing policies** – \"What are the library's borrowing policies?\"\n\nJust type your question!", 'type': 'text'}

    if intent == 'borrow_book':
        book = find_book_by_title(message)
        if not book:
            return {'text': "I couldn't find that book. Try searching first: \"Find books by [author]\" or \"Search for [title]\"", 'type': 'text'}
        if not book['available']:
            return {'text': f"Sorry, **{book['title']}** is currently checked out. You can place a hold or try another book.", 'type': 'text'}
        due_date = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')
        add_borrowing(session_id, book['title'], book['author'], due_date)
        return {'text': f"You have successfully borrowed **{book['title']}** by {book['author']}. Your due date is **{due_date}**. Enjoy your read!", 'type': 'text'}

    if intent == 'borrowing_history':
        borrowings = get_borrowings(session_id, user_id)
        if not borrowings:
            return {'text': "You have no borrowing history yet. Search for a book and say \"I want to borrow [title]\" to get started!", 'type': 'text'}
        lines = [f"• **{b['title']}** – Borrowed {b['borrowed_date']}, Due {b['due_date']}" for b in borrowings[-10:]]
        return {'text': f"**Your Borrowing History:**\n\n" + "\n".join(lines), 'type': 'text'}

    if intent == 'search_history':
        searches = get_searches(session_id, user_id)
        if not searches:
            return {'text': "You have no search history yet. Try searching for a book!", 'type': 'text'}
        lines = [f"• \"{s['query']}\" – {s['results']} result(s)" for s in searches[-10:]]
        return {'text': f"**Your Past Searches:**\n\n" + "\n".join(lines), 'type': 'text'}

    if intent in ('search_book', 'availability', 'unclear'):
        results = search_books(message)
        add_search(session_id, message, len(results), user_id)
        if not results:
            return {'text': "I couldn't find any books matching your search. Please try a different title, author, or genre.", 'type': 'text'}
        # Format response based on result count (like ChatGPT - natural responses)
        if len(results) == 1:
            b = results[0]
            text = f"Here is the book **{b['title']}** by {b['author']}.\nGenre: {b['genre']} | {'✓ Available' if b['available'] else '✗ Checked out'}\nLocation: {b['location']}\n\nWould you like to borrow it?"
        else:
            formatted = '\n\n'.join(format_book_result(b) for b in results[:8])
            text = f"Here are the books I found:\n\n{formatted}"
        return {'text': text, 'type': 'text', 'books': results}

    if intent == 'borrowing_policy':
        return {'text': get_policy_response(message), 'type': 'text'}

    return {'text': "I'm not sure I understood. Type **help** to see what I can do.", 'type': 'text'}
