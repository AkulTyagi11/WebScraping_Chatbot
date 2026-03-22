"""
FastAPI application — serves the frontend and exposes API endpoints.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import os
from pathlib import Path

# Load .env from project root BEFORE other backend imports
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=_env_path)

from backend.scraper import scrape_webpage
from backend.chat import ask_question

app = FastAPI(title="Web Scraping ChatBot")

# ---------------------------------------------------------------------------
# In-memory session store  (url -> page_data + conversation history)
# For a production app you'd use Redis / a DB, but this is fine for local use.
# ---------------------------------------------------------------------------
sessions: dict[str, dict] = {}

# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------


class ScrapeRequest(BaseModel):
    url: str


class ChatRequest(BaseModel):
    url: str
    question: str


# ---------------------------------------------------------------------------
# API routes
# ---------------------------------------------------------------------------


@app.post("/api/scrape")
async def api_scrape(req: ScrapeRequest):
    """Scrape the given URL and store its content in the session."""
    try:
        page_data = scrape_webpage(req.url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch page: {e}")

    # Store in session
    sessions[req.url] = {
        "page_data": page_data,
        "history": [],
    }

    return {
        "title": page_data["title"],
        "url": page_data["url"],
        "char_count": page_data["char_count"],
        "message": f"Successfully scraped '{page_data['title']}' ({page_data['char_count']:,} chars).",
    }


@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    """Ask a question about a previously-scraped URL."""
    session = sessions.get(req.url)
    if not session:
        raise HTTPException(
            status_code=404,
            detail="This URL has not been scraped yet. Please scrape it first.",
        )

    try:
        answer = ask_question(
            question=req.question,
            page_data=session["page_data"],
            conversation_history=session["history"],
        )
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {e}")

    # Append to conversation history for multi-turn support
    session["history"].append({"role": "user", "content": req.question})
    session["history"].append({"role": "assistant", "content": answer})

    # Keep history reasonable (last 20 messages)
    if len(session["history"]) > 20:
        session["history"] = session["history"][-20:]

    return {"answer": answer}


# ---------------------------------------------------------------------------
# Serve frontend static files
# ---------------------------------------------------------------------------

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
async def serve_index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
