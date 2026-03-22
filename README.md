# 🌐 Web Scraping ChatBot

A simple chatbot that scrapes any webpage (Wikipedia, news articles, docs, etc.) and lets you ask questions about its content using AI.

![Stack](https://img.shields.io/badge/Python-FastAPI-009688?style=flat-square)
![Frontend](https://img.shields.io/badge/Frontend-HTML%2FCSS%2FJS-f7df1e?style=flat-square)
![AI](https://img.shields.io/badge/AI-OpenAI-412991?style=flat-square)

## Features

- **Paste any URL** — scrapes and extracts clean text from web pages
- **Multi-turn chat** — ask follow-up questions with conversation context
- **Dark modern UI** — responsive sidebar + chat layout
- **Wikipedia-friendly** — handles large articles with smart truncation

## Quick Start

### 1. Clone & install dependencies

```bash
cd WebScraping_ChatBot
pip install -r requirements.txt
```

### 2. Set your Model's API key

```bash
# Copy the example and fill in your key
cp .env.example .env
# Edit .env and replace sk-your-key-here with your actual key
```

### 3. Run the app

```bash
uvicorn backend.main:app --reload
```

Open **http://127.0.0.1:8000** in your browser.

## How It Works

1. **Paste a URL** in the sidebar and click **Scrape Page**
2. The backend fetches the page, strips scripts/styles/nav, and extracts clean text
3. **Ask a question** in the chat — the scraped content is sent to OpenAI as context
4. The AI answers based **only** on the page content (no hallucination)

## Project Structure

```
WebScraping_ChatBot/
├── backend/
│   ├── main.py          # FastAPI app & API routes
│   ├── scraper.py       # BeautifulSoup web scraper
│   ├── chat.py          # OpenAI chat integration
│   └── __init__.py
├── frontend/
│   ├── index.html       # Main page
│   ├── styles.css       # Dark theme styles
│   └── script.js        # Client-side logic
├── requirements.txt
├── .env.example
└── README.md
```

## Tech Stack

| Layer    | Technology                   |
| -------- | ---------------------------- |
| Backend  | Python, FastAPI, Uvicorn     |
| Scraping | Requests, BeautifulSoup4     |
| AI       | Groq-API                     |
| Frontend | Vanilla HTML, CSS, JavaScript|

## Configuration

| Env Variable     | Description                | Default       |
| ---------------- | -------------------------- | ------------- |
| `OPENAI_API_KEY` | Your Model's API key       | *(required)*  |

You can also change the model in `backend/chat.py`.
