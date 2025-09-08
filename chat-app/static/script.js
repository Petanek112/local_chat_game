const chatBox = document.getElementById("chat-box");
const form = document.getElementById("chat-form");
const input = document.getElementById("user-input");
const resetBtn = document.getElementById("resetBtn");
const guessBtn = document.getElementById("guessBtn");
const guessModal = document.getElementById("guessModal");
const closeModal = document.getElementById("closeModal");
const guessForm = document.getElementById("guessForm");
const guessInput = document.getElementById("guessInput");


form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = input.value.trim();
  if (!message) return;

  addMessage("🧍 You", message);
  input.value = "";

  const assistantMsg = document.createElement("div");
  assistantMsg.className = "message assistant";
  assistantMsg.innerHTML = "<strong>🤖 AI:</strong> ";
  chatBox.appendChild(assistantMsg);
  chatBox.scrollTop = chatBox.scrollHeight;

  const res = await fetch("/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message })
  });

  const reader = res.body.getReader();
  const decoder = new TextDecoder();

  let done = false;
 while (!done) {
  const { value, done: readerDone } = await reader.read();
  done = readerDone;

  const chunk = decoder.decode(value || new Uint8Array(), { stream: !done });
  assistantMsg.innerHTML += chunk; // ✅ direct text stream
  chatBox.scrollTop = chatBox.scrollHeight;
}
});

resetBtn.addEventListener("click", async () => {
  console.log("🔁 Reset button was pressed");
  await fetch("/reset", { method: "POST" });
  chatBox.innerHTML = "";
  addMessage("🤖 AI", "Memory reset. Let's go again.");
});

function addMessage(sender, text, type = "user") {
  const msg = document.createElement("div");
  msg.className = `message ${type}`;
  msg.innerHTML = text;
  chatBox.appendChild(msg);
  chatBox.scrollTop = chatBox.scrollHeight;
}

// Guess Button with Modal
// Open modal when "Ready to Guess?" button is clicked
guessBtn.addEventListener("click", () => {
  console.log("Clicked ✅");
  guessModal.style.display = "flex";
});

// Close modal when "x" is clicked
closeModal.addEventListener("click", () => {
  guessModal.style.display = "none";
});

// Close modal when clicking outside modal content
window.addEventListener("click", (e) => {
  if (e.target === guessModal) {
    guessModal.style.display = "none";
  }
});

// Handle guess form submit
guessForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const guess = guessInput.value.trim();
  if (!guess) return;

  const response = await fetch("/guess", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ guess })
  });

  const result = await response.json();
  addMessage("🤖 AI", result.message, "assistant");

  guessInput.value = "";
  guessModal.style.display = "none";
});