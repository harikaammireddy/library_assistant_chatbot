const books = require('./data/books.json');
const policies = require('./data/policies.json');

/**
 * Simple NLP: Intent recognition via keyword matching
 * Supports: search_book, borrowing_policy, availability, greeting, help, goodbye
 */
function detectIntent(message) {
  const text = message.toLowerCase().trim();
  
  const intentPatterns = {
    greeting: ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening'],
    goodbye: ['bye', 'goodbye', 'thanks bye', 'thank you bye'],
    search_book: ['search', 'find', 'look for', 'book about', 'books by', 'author', 'title', 'genre', 'isbn'],
    availability: ['available', 'availability', 'in stock', 'check out', 'borrow', 'reserve'],
    borrowing_policy: ['borrow', 'loan', 'renew', 'renewal', 'fine', 'fines', 'policy', 'policies', 'how long', 'duration', 'membership', 'card', 'limit'],
    help: ['help', 'what can you do', 'how does this work', 'options']
  };

  for (const [intent, keywords] of Object.entries(intentPatterns)) {
    if (keywords.some(kw => text.includes(kw))) {
      if (intent === 'search_book' && (text.includes('search') || text.includes('find') || text.includes('book'))) return 'search_book';
      if (intent === 'availability' && !intentPatterns.borrowing_policy.some(k => text.includes(k))) return 'availability';
      if (intent === 'borrowing_policy') return 'borrowing_policy';
      return intent;
    }
  }

  if (text.length < 3) return 'unclear';
  return 'search_book'; // Default: assume book search
}

function extractSearchTerm(message) {
  const stopWords = ['find', 'search', 'look', 'for', 'book', 'books', 'by', 'about', 'author', 'title', 'genre', 'isbn', 'the', 'a', 'an'];
  let terms = message.toLowerCase().replace(/[^\w\s]/g, ' ').split(/\s+/);
  terms = terms.filter(t => t.length > 1 && !stopWords.includes(t));
  return terms.join(' ') || message.toLowerCase();
}

function searchBooks(query) {
  const searchTerm = extractSearchTerm(query);
  if (!searchTerm) return books;
  const results = books.filter(book => 
    book.title.toLowerCase().includes(searchTerm) ||
    book.author.toLowerCase().includes(searchTerm) ||
    book.genre.toLowerCase().includes(searchTerm) ||
    book.isbn.includes(searchTerm)
  );
  return results;
}

function getPolicyResponse(topic) {
  const t = topic.toLowerCase();
  if (t.includes('loan') || t.includes('duration') || t.includes('how long')) {
    return `**Loan Duration:**\n• Standard books: ${policies.loanDuration.standard}\n• New releases: ${policies.loanDuration.newReleases}\n• Reference books: ${policies.loanDuration.reference}`;
  }
  if (t.includes('renew')) {
    return `**Renewal Policy:**\n• Maximum ${policies.renewal.maxRenewals} renewals\n• Each renewal: ${policies.renewal.renewalPeriod}\n• ${policies.renewal.conditions}`;
  }
  if (t.includes('fine') || t.includes('late')) {
    return `**Fines:**\n• ${policies.fines.dailyRate}\n• Maximum: ${policies.fines.maxFine}\n• Grace period: ${policies.fines.gracePeriod}`;
  }
  if (t.includes('member') || t.includes('card') || t.includes('register')) {
    return `**Membership:**\n• ${policies.membership.eligibility}\n• Registration: ${policies.membership.registration}\n• Card replacement: ${policies.membership.cardReplacement}`;
  }
  if (t.includes('limit')) {
    return `**Borrowing Limits:**\n• Maximum ${policies.limits.maxBooks} books at a time\n• Maximum ${policies.limits.maxHolds} holds`;
  }
  return `**Borrowing Policies Summary:**\n• Loan: ${policies.loanDuration.standard}\n• Renewals: ${policies.renewal.maxRenewals} (${policies.renewal.renewalPeriod})\n• Fines: ${policies.fines.dailyRate}\n• Limits: ${policies.limits.maxBooks} books, ${policies.limits.maxHolds} holds`;
}

function formatBookResult(book) {
  const status = book.available ? '✓ Available' : '✗ Checked out';
  return `**${book.title}** by ${book.author}\nGenre: ${book.genre} | ${status}\nLocation: ${book.location}`;
}

function processMessage(message) {
  const intent = detectIntent(message);
  
  switch (intent) {
    case 'greeting':
      return {
        text: "Hello! I'm your Library Assistant. I can help you search for books, check availability, and answer questions about borrowing policies. What would you like to know?",
        type: 'text'
      };

    case 'goodbye':
      return {
        text: "Goodbye! Feel free to return anytime if you need more help. Happy reading!",
        type: 'text'
      };

    case 'help':
      return {
        text: "**I can help you with:**\n\n• **Search books** – Try: \"Find books by Harper Lee\" or \"Search for 1984\"\n• **Check availability** – Ask about specific books\n• **Borrowing policies** – Loan duration, renewals, fines, membership\n\nJust type your question in natural language!",
        type: 'text'
      };

    case 'search_book':
    case 'availability': {
      const results = searchBooks(message);
      if (results.length === 0) {
        return { text: "I couldn't find any books matching your search. Try a different title, author, or genre.", type: 'text' };
      }
      const formatted = results.slice(0, 5).map(formatBookResult).join('\n\n');
      return {
        text: `I found ${results.length} book(s):\n\n${formatted}`,
        type: 'text',
        books: results
      };
    }

    case 'borrowing_policy':
      return {
        text: getPolicyResponse(message),
        type: 'text'
      };

    case 'unclear':
    default:
      return {
        text: "I'm not sure I understood. You can ask me to:\n• Search for books (by title, author, or genre)\n• Check borrowing policies\n• Get help\n\nType 'help' for more options.",
        type: 'text'
      };
  }
}

module.exports = { processMessage, searchBooks, detectIntent };
