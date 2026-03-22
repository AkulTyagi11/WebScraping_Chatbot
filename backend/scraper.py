"""
Web scraping module — extracts clean text content from web pages.
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


def is_valid_url(url: str) -> bool:
    """Check if the provided string is a valid URL."""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def scrape_webpage(url: str) -> dict:
    """
    Scrape a webpage and return its title and cleaned text content.

    Args:
        url: The URL to scrape.

    Returns:
        A dict with 'title', 'url', and 'content' keys.

    Raises:
        ValueError: If the URL is invalid.
        requests.RequestException: If the HTTP request fails.
    """
    if not is_valid_url(url):
        raise ValueError(f"Invalid URL: {url}")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove non-content elements
    for tag in soup(["script", "style", "nav", "footer", "header", "aside",
                     "form", "iframe", "noscript", "svg", "img", "button"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else "Untitled"

    # Extract text from meaningful tags
    content_parts: list[str] = []
    for element in soup.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6",
                                   "li", "td", "th", "blockquote", "pre",
                                   "article", "section", "div"]):
        text = element.get_text(separator=" ", strip=True)
        if text and len(text) > 20:  # skip tiny fragments
            content_parts.append(text)

    # Deduplicate while keeping order (parent divs often repeat child text)
    seen: set[str] = set()
    unique_parts: list[str] = []
    for part in content_parts:
        if part not in seen:
            seen.add(part)
            unique_parts.append(part)

    content = "\n\n".join(unique_parts)

    # Truncate to ~24k chars — keeps us under Groq free-tier TPM limits
    max_chars = 24_000
    if len(content) > max_chars:
        content = content[:max_chars] + "\n\n[Content truncated due to length...]"

    return {
        "title": title,
        "url": url,
        "content": content,
        "char_count": len(content),
    }
