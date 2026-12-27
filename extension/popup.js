// When served by the API this is same-origin; in the Chrome extension set API to your server.
  const API = (window.EYED_API || (location.protocol.startsWith("http") ? "" : "http://localhost:8000"));
  let sessionId = localStorage.getItem("eyed_session") || null;
  const log = document.getElementById("log"), q = document.getElementById("q"), send = document.getElementById("send");

  function add(cls, text, sources) {
    const d = document.createElement("div"); d.className = "msg " + cls;
    if (cls.includes("urgent")) {
      const [lead, ...rest] = text.split("\n\n");
      const l = document.createElement("div"); l.className = "lead"; l.textContent = lead; d.appendChild(l);
      if (rest.length) { const r = document.createElement("div"); r.style.marginTop = "6px"; r.textContent = rest.join("\n\n"); d.appendChild(r); }
    } else { d.textContent = text; }
    if (sources && sources.length) {
      const s = document.createElement("div"); s.className = "src"; s.append("Sources: ");
      sources.forEach((x, i) => { const a = document.createElement("a"); a.href = x.url; a.target = "_blank"; a.rel = "noopener";
        a.textContent = `${x.publisher}: ${x.title}`; s.append(a); if (i < sources.length - 1) s.append("; "); });
      d.appendChild(s);
    }
    log.appendChild(d); log.scrollTop = log.scrollHeight; return d;
  }

  document.getElementById("f").addEventListener("submit", async (e) => {
    e.preventDefault(); const text = q.value.trim(); if (!text) return;
    add("user", text); q.value = ""; send.disabled = true;
    const wait = add("bot", "...");
    try {
      const r = await fetch(API + "/chat", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, session_id: sessionId }) });
      const j = await r.json(); wait.remove();
      sessionId = j.session_id; localStorage.setItem("eyed_session", sessionId);
      add("bot" + (j.type === "urgent" ? " urgent" : ""), j.answer, j.sources);
    } catch (err) { wait.textContent = "Sorry, I couldn't reach the EyeD server. Is it running?"; }
    send.disabled = false; q.focus();
  });

  document.getElementById("reset").addEventListener("click", async () => {
    if (sessionId) { try { await fetch(API + "/reset", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: "reset", session_id: sessionId }) }); } catch (e) {} }
    sessionId = null; localStorage.removeItem("eyed_session");
    log.innerHTML = ""; add("bot", "New chat started. What would you like to know?");
  });
