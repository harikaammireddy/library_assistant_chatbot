const express = require('express');
const cors = require('cors');
const path = require('path');
const { processMessage, searchBooks } = require('./chatbot');
const books = require('./data/books.json');
const policies = require('./data/policies.json');

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());

// Health check
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', message: 'Library Assistant Backend is running' });
});

// Chat endpoint - main chatbot interaction
app.post('/api/chat', (req, res) => {
  const { message } = req.body;
  if (!message || typeof message !== 'string') {
    return res.status(400).json({ error: 'Message is required' });
  }
  const response = processMessage(message.trim());
  res.json(response);
});

// Book search API (direct)
app.get('/api/books', (req, res) => {
  const { q, author, genre, isbn } = req.query;
  let results = [...books];
  
  if (q) {
    const query = q.toLowerCase();
    results = results.filter(b => 
      b.title.toLowerCase().includes(query) ||
      b.author.toLowerCase().includes(query) ||
      b.genre.toLowerCase().includes(query)
    );
  }
  if (author) {
    results = results.filter(b => b.author.toLowerCase().includes(author.toLowerCase()));
  }
  if (genre) {
    results = results.filter(b => b.genre.toLowerCase().includes(genre.toLowerCase()));
  }
  if (isbn) {
    results = results.filter(b => b.isbn === isbn);
  }
  
  res.json(results);
});

// Borrowing policies API
app.get('/api/policies', (req, res) => {
  res.json(policies);
});

// Start server
app.listen(PORT, () => {
  console.log(`Library Assistant Backend running at http://localhost:${PORT}`);
});
