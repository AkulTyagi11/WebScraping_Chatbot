"""
Chat module — uses Groq (Llama 3.3) to answer questions based on scraped content.
"""

import os
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv

# Initialised lazily so the module can be imported even if key is missing
_client: Groq | None = None


def _get_client() -> Groq:
    global _client
    if _client is None:
        # Ensure .env is loaded
        _env_path = Path(__file__).resolve().parent.parent / ".env"
        load_dotenv(dotenv_path=_env_path)
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY environment variable is not set. "
                "Create a .env file with your key or export it in your shell. "
                "Get a free key at https://console.groq.com/keys"
            )
        _client = Groq(api_key=api_key)
    return _client


SYSTEM_PROMPT = """You are a helpful assistant that answers questions based ONLY on the provided webpage content.

Rules:
- Answer the user's question using the scraped content below.
- If the answer is not in the content, say so honestly.
- Be concise but thorough; use bullet points or numbered lists when helpful.
- When citing facts, mention that they come from the scraped page.
- Do NOT make up information that isn't in the content.

---

**Page Title:** {title}
**Source URL:** {url}

**Page Content:**
{content}
"""


def ask_question(
    question: str,
    page_data: dict,
    conversation_history: list[dict] | None = None,
    model: str = "llama-3.3-70b-versatile",
) -> str:
    """
    Ask a question about the scraped page content.

    Args:
        question: The user's question.
        page_data: Dict with 'title', 'url', 'content' from the scraper.
        conversation_history: Prior messages for multi-turn conversations.
        model: Groq model to use (default: llama-3.3-70b-versatile — free tier).

    Returns:
        The assistant's answer as a string.
    """
    client = _get_client()

    # Safety truncation: keep content under ~24k chars regardless of scraper setting
    content = page_data["content"][:24_000]

    system_message = SYSTEM_PROMPT.format(
        title=page_data["title"],
        url=page_data["url"],
        content=content,
    )

    messages: list[dict] = [{"role": "system", "content": system_message}]

    # Append prior conversation turns if any
    if conversation_history:
        messages.extend(conversation_history)

    messages.append({"role": "user", "content": question})

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.3,
        max_tokens=1024,
    )

    return response.choices[0].message.content
