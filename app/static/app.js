// FundLens AI frontend: plain JS, no build step. Thread and user IDs live in localStorage (demo only, no auth).
const $ = (id) => document.getElementById(id);
const rid = () => (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random()).replace(/[^a-zA-Z0-9]/g, "").slice(0, 32);
const userId = localStorage.getItem("fl_user") || (localStorage.setItem("fl_user", "u" + rid()), localStorage.getItem("fl_user"));
let threadId = localStorage.getItem("fl_thread") || newThread();

function newThread() { const t = "t" + rid(); localStorage.setItem("fl_thread", t); return t; }

function esc(s) { return s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }

// Minimal, safe Markdown: escape first, then bold, inline code, bullets, simple tables, paragraphs.
function md(text) {
  const lines = esc(text || "").split("\n");
  let html = "", list = false, table = [];
  const inline = (s) => s.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>").replace(/`([^`]+)`/g, "<code>$1</code>");
  const flushTable = () => {
    if (!table.length) return;
    const rows = table.filter((r) => !/^\s*\|?\s*:?-{2,}/.test(r));
    html += "<table>" + rows.map((r, i) => "<tr>" + r.replace(/^\||\|$/g, "").split("|")
      .map((c) => (i === 0 ? "<th>" : "<td>") + inline(c.trim()) + (i === 0 ? "</th>" : "</td>")).join("") + "</tr>").join("") + "</table>";
    table = [];
  };
  for (const raw of lines) {
    const l = raw.trimEnd();
    if (/^\s*\|.*\|\s*$/.test(l)) { if (list) { html += "</ul>"; list = false; } table.push(l.trim()); continue; }
    flushTable();
    const b = l.match(/^\s*(?:[-*•]|\d+\.)\s+(.*)$/);
    if (b) { if (!list) { html += "<ul>"; list = true; } html += "<li>" + inline(b[1]) + "</li>"; continue; }
    if (list) { html += "</ul>"; list = false; }
    const h = l.match(/^#{1,4}\s+(.*)$/);
    if (h) html += "<p><strong>" + inline(h[1]) + "</strong></p>";
    else if (l.trim()) html += "<p>" + inline(l) + "</p>";
  }
  flushTable();
  if (list) html += "</ul>";
  return html;
}

function add(role, content, meta) {
  $("welcome")?.remove();
  const div = document.createElement("div");
  div.className = "msg " + (role === "user" ? "user" : "bot");
  div.innerHTML = role === "user" ? "<p>" + esc(content) + "</p>" : '<p class="msg-head">FundLens analysis</p>' + md(content);
  if (meta) div.appendChild(meta);
  $("log").appendChild(div);
  div.scrollIntoView({ block: "end", behavior: "smooth" });
  return div;
}

function metaBlock(r) {
  const m = document.createElement("div");
  m.className = "meta";
  const tools = r.tools_used?.length ? [...new Set(r.tools_used)].map((t) => `<span class="pill">${esc(t)}</span>`).join("")
    : '<span class="pill">no tools</span>';
  const status = r.status && r.status !== "ok" ? `<span class="status">${esc(r.status)}</span>` : "";
  let src = "";
  if (r.sources?.length) {
    src = "<details><summary>Sources (" + r.sources.length + ")</summary><ul>" + r.sources.map((s) => {
      const url = /^https?:\/\//.test(s.url) ? `<a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.title || s.url)}</a>` : esc(s.title || s.url);
      return "<li>" + url + (s.date ? " · " + esc(s.date) : "") + "</li>";
    }).join("") + "</ul></details>";
  }
  m.innerHTML = `<span>Tools</span>${tools}<span>· ${(r.latency_ms / 1000).toFixed(1)} s</span>${status}${src}`;
  return m;
}

function showPrefs(p) {
  const el = $("prefs");
  const keys = Object.keys(p || {});
  if (!keys.length) {
    el.innerHTML = '<p class="empty">Nothing saved. Say “remember my goal is income” to keep a preference.</p>';
    return;
  }
  el.innerHTML = "<ul>" + keys.map((k) => "<li><span>" + esc(k.replace("_", " ")) + ":</span> " + esc(String(p[k])) + "</li>").join("") +
    '</ul><button type="button" id="forget">Forget</button>';
  $("forget").onclick = async () => { await fetch(`/api/preferences/${userId}`, { method: "DELETE" }); showPrefs({}); };
}

// Sidebar: topic filter for suggested questions, and the phone drawer.
function selectTopic(topic) {
  document.querySelectorAll(".topic").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.topic === topic)));
  document.querySelectorAll(".suggest li").forEach((li) => { li.hidden = li.dataset.topic !== topic; });
}
function drawer(open) {
  $("sidebar").classList.toggle("open", open);
  $("scrim").hidden = !open;
  $("menu").setAttribute("aria-expanded", String(open));
  $("menu").setAttribute("aria-label", open ? "Close research menu" : "Open research menu");
}

async function send(text) {
  add("user", text);
  const wait = add("bot", "");
  wait.innerHTML = '<p class="typing">Checking the data…</p>';
  $("send").disabled = true;
  try {
    const res = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, thread_id: threadId, user_id: userId }) });
    const r = await res.json();
    wait.remove();
    if (!res.ok) { add("bot", "Error: " + (r.detail || res.statusText)); return; }
    add("bot", r.answer || "(no answer)", metaBlock(r));
    showPrefs(r.preferences);
  } catch (e) {
    wait.remove();
    add("bot", "Network error: " + e.message + ". The server may be waking up (cold start); please retry.");
  } finally {
    $("send").disabled = false;
  }
}

$("form").addEventListener("submit", (e) => {
  e.preventDefault();
  const t = $("input").value.trim();
  if (!t) return;
  $("input").value = "";
  grow();
  send(t);
});
const grow = () => { const i = $("input"); i.style.height = "auto"; i.style.height = Math.min(i.scrollHeight, 160) + "px"; };
$("input").addEventListener("input", grow);
$("input").addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); $("form").requestSubmit(); } });
document.querySelectorAll(".chip").forEach((c) => c.addEventListener("click", () => { drawer(false); send(c.dataset.q || c.textContent.trim()); }));
document.querySelectorAll(".topic").forEach((b) => b.addEventListener("click", () => selectTopic(b.dataset.topic)));
$("menu").onclick = () => drawer(!$("sidebar").classList.contains("open"));
$("scrim").onclick = () => drawer(false);
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && $("sidebar").classList.contains("open")) { drawer(false); $("menu").focus(); } });
$("newChat").onclick = $("newChatTop").onclick = () => { threadId = newThread(); location.reload(); };
selectTopic("portfolio");
showPrefs({});

(async () => {
  try {
    const h = await (await fetch(`/api/threads/${threadId}`)).json();
    (h.messages || []).forEach((m) => add(m.role, m.content));
    const p = await (await fetch(`/api/preferences/${userId}`)).json();
    showPrefs(p.preferences);
  } catch (_) { /* first load or server waking up */ }
})();
