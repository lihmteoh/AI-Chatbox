const API_URL = "http://localhost:8000/api/chat";

// Elements
const chatbox = document.getElementById("chatbox");
const chatToggle = document.getElementById("chat-toggle");
const messagesDiv = document.getElementById("messages");
const textInput = document.getElementById("text");

// FAQ list
const FAQS = [
  "How do I register a new account in SubscribeNet?",
  "How do I retrieve my license key?",
  "Why is my serial number invalid?",
  "How do I add a new member into SubscribeNet?",
  "Where do I download Agilent software?"
];

// Toggle chatbox
chatToggle.onclick = () => {
  chatbox.style.display = chatbox.style.display === "flex" ? "none" : "flex";
};

// Render FAQ cards
function renderFAQ() {
  const container = document.getElementById("faq-container");
  if (!container) return;

  container.innerHTML = "";

  FAQS.forEach((q) => {
    const div = document.createElement("div");
    div.className = "faq-card";
    div.innerText = q;
    div.onclick = () => {
      addMessage(q, "user");
      sendFAQ(q);
    };
    container.appendChild(div);
  });
}
renderFAQ();

// Add message bubble
function addMessage(text, sender = "bot") {
  const div = document.createElement("div");
  div.className = `msg ${sender}`;

  // Render markdown for bot messages
  if (sender === "bot") {
    div.innerHTML = `<div class="bubble">${marked.parse(text)}</div>`;
  } else {
    div.innerHTML = `<div class="bubble">${text}</div>`;
  }

  messagesDiv.appendChild(div);

  // Smooth auto-scroll
  messagesDiv.scrollTo({
    top: messagesDiv.scrollHeight,
    behavior: "smooth"
  });
}

// Main send function
async function sendMsg() {
  const msg = textInput.value.trim();
  if (!msg) return;

  addMessage(msg, "user");
  textInput.value = "";

  addMessage("Typing...", "bot-temp");

  try {
    const resp = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: msg })
    });

    const data = await resp.json();

    // Remove "Typing..."
    document.querySelector(".bot-temp")?.remove();

    // STEP 1 — Clean up text
    let tidy = data.reply
      .replace(/\n{3,}/g, "\n\n") // remove triple newlines
      .replace(/\s{2,}/g, " "); // clean spaces

    // STEP 2 — Fix inline "1. 2. 3." numbering
    tidy = tidy.replace(/(\d+)\.\s+(?=\d+\.)/g, "$1.\n");

    // STEP 3 — Convert URLs to hyperlinks (markdown-compatible)
    tidy = tidy.replace(
      /(https?:\/\/[^\s]+)/g,
      `<a href="$1" target="_blank" class="chat-link">$1</a>`
    );

    // STEP 4 — Show result
    addMessage(tidy.trim(), "bot");

  } catch (err) {
    document.querySelector(".bot-temp")?.remove();
    addMessage("Error contacting server. Please try again.", "bot");
  }
}

// Send FAQ message using bot flow
async function sendFAQ(question) {
  addMessage("Typing...", "bot-temp");

  const resp = await fetch(API_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message: question })
  });

  const data = await resp.json();

  document.querySelector(".bot-temp")?.remove();

  let tidy = data.reply.replace(/\n{3,}/g, "\n\n");
  tidy = tidy.replace(/(\d+)\.\s+(?=\d+\.)/g, "$1.\n");

  tidy = tidy.replace(
    /(https?:\/\/[^\s]+)/g,
    `<a href="$1" target="_blank" class="chat-link">$1</a>`
  );

  addMessage(tidy.trim(), "bot");
}

// Enter key handling
document.getElementById("sendBtn").onclick = sendMsg;

// ENTER = send, SHIFT+ENTER = newline
textInput.addEventListener("keydown", function (e) {
  if (e.key === "Enter") {
    if (e.shiftKey) return; // allow multi-line
    e.preventDefault();
    sendMsg();
  }
});
