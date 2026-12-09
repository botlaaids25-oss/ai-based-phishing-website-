const q = new URLSearchParams(location.search);
document.getElementById("url").textContent = q.get("url") || "(unknown)";   // textContent: never rendered as HTML
document.getElementById("risk").textContent = q.get("risk") || "High";
let reasons = []; try { reasons = JSON.parse(q.get("reasons") || "[]"); } catch (_) {}
const d = document.getElementById("details");
const ul = document.createElement("ul");
(reasons.length ? reasons : ["The overall pattern of the URL matches known phishing URLs."]).forEach(r => { const li = document.createElement("li"); li.textContent = r; ul.appendChild(li); });
const h = document.createElement("p"); h.textContent = "Model phishing probability: " + (parseFloat(q.get("p") || 0) * 100).toFixed(1) + "%";
d.append(h, ul);
document.getElementById("more").onclick = () => { d.hidden = !d.hidden; };
document.getElementById("safe").onclick = () => chrome.tabs.getCurrent(t => chrome.tabs.update(t.id, { url: "about:blank" }));
