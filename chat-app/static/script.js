const chatBox = document.getElementById("chat-box");
const form = document.getElementById("chat-form");
const input = document.getElementById("user-input");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = input.value.trim();
  if (!message) return;

  addMessage("🧍 You", message);
  input.value = "";

  const assistantMsg = document.createElement("div");
  assistantMsg.className = "message assistant";
  assistantMsg.innerHTML = "<strong>🤖 Mysterious Character:</strong> ";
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

function addMessage(sender, text) {
  const msg = document.createElement("div");
  msg.className = "message";
  msg.innerHTML = `<strong>${sender}:</strong> ${text}`;
  chatBox.appendChild(msg);
  chatBox.scrollTop = chatBox.scrollHeight;
}