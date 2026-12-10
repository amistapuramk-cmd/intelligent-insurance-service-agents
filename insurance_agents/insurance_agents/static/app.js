const log = document.getElementById("log"), form = document.getElementById("form"), input = document.getElementById("msg");
const sid = "s" + Math.random().toString(36).slice(2);

function add(text, who, agent) {
  const d = document.createElement("div");
  d.className = "msg " + who;
  if (agent) { const t = document.createElement("span"); t.className = "tag"; t.textContent = agent; d.appendChild(t); }
  d.appendChild(document.createTextNode(text.replace(/\*\*/g, "")));
  log.appendChild(d); log.scrollTop = log.scrollHeight;
}

async function send(text) {
  add(text, "user");
  try {
    const r = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, session_id: sid }) });
    const j = await r.json();
    add(j.reply || j.error, "bot", j.agent);
  } catch { add("Network error. Is the server running?", "bot", "System"); }
}

form.addEventListener("submit", e => { e.preventDefault(); const t = input.value.trim(); if (t) { input.value = ""; send(t); } });
document.querySelectorAll(".chips button").forEach(b => b.onclick = () => send(b.textContent));
add("Hi! I'm your insurance assistant. I can check policies, file or track claims, and estimate premiums.", "bot", "Welcome");
