// ── DOM refs ──────────────────────────────────────────────
const urlInput = document.getElementById("url-input");
const scrapeBtn = document.getElementById("scrape-btn");
const pageInfo = document.getElementById("page-info");
const pageTitle = document.getElementById("page-title");
const pageChars = document.getElementById("page-chars");
const messagesEl = document.getElementById("messages");
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");
const sendBtn = document.getElementById("send-btn");

let currentUrl = null;

// ── Helpers ───────────────────────────────────────────────

function addMessage(text, role = "bot") {
  const div = document.createElement("div");
  div.className = `message ${role}`;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  div.appendChild(bubble);
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return div;
}

function addTypingIndicator() {
  const div = document.createElement("div");
  div.className = "message bot typing";
  div.id = "typing";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = "Thinking…";
  div.appendChild(bubble);
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function removeTypingIndicator() {
  const el = document.getElementById("typing");
  if (el) el.remove();
}

function setLoading(btn, loading, text) {
  btn.disabled = loading;
  btn.textContent = loading ? "…" : text;
}

// ── Scrape ────────────────────────────────────────────────

scrapeBtn.addEventListener("click", async () => {
  const url = urlInput.value.trim();
  if (!url) {
    urlInput.focus();
    return;
  }

  setLoading(scrapeBtn, true, "Scrape Page");
  pageInfo.classList.add("hidden");

  try {
    const res = await fetch("/api/scrape", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });

    const data = await res.json();

    if (!res.ok) {
      addMessage(`❌ ${data.detail || "Failed to scrape the page."}`, "bot");
      return;
    }

    currentUrl = url;
    pageTitle.textContent = data.title;
    pageChars.textContent = `${data.char_count.toLocaleString()} characters extracted`;
    pageInfo.classList.remove("hidden");

    addMessage(
      `✅ Scraped "${data.title}"\n${data.char_count.toLocaleString()} characters extracted. You can now ask questions!`,
      "bot"
    );

    // Enable chat
    chatInput.disabled = false;
    sendBtn.disabled = false;
    chatInput.focus();
  } catch (err) {
    addMessage(`❌ Network error: ${err.message}`, "bot");
  } finally {
    setLoading(scrapeBtn, false, "Scrape Page");
  }
});

// ── Chat ──────────────────────────────────────────────────

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const question = chatInput.value.trim();
  if (!question || !currentUrl) return;

  addMessage(question, "user");
  chatInput.value = "";
  chatInput.disabled = true;
  sendBtn.disabled = true;
  addTypingIndicator();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: currentUrl, question }),
    });

    removeTypingIndicator();
    const data = await res.json();

    if (!res.ok) {
      addMessage(`❌ ${data.detail || "Something went wrong."}`, "bot");
    } else {
      addMessage(data.answer, "bot");
    }
  } catch (err) {
    removeTypingIndicator();
    addMessage(`❌ Network error: ${err.message}`, "bot");
  } finally {
    chatInput.disabled = false;
    sendBtn.disabled = false;
    chatInput.focus();
  }
});

// Allow Enter in URL input to trigger scrape
urlInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    e.preventDefault();
    scrapeBtn.click();
  }
});
