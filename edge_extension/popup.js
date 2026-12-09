const $ = id => document.getElementById(id);
const esc = t => String(t).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const SH = '<svg viewBox="0 0 24 24"><path d="M12 2 4 5v6c0 5 3.4 9.3 8 11 4.6-1.7 8-6 8-11V5l-8-3Z" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>';
let tabUrl = "";

function show(d) {
  if (d.error) { $("out").innerHTML = `<div class="res unk"><h3>⚠ Unable to verify this website</h3><p>${esc(d.error)}. Make sure the PhishShield backend is running. This is NOT a safe result.</p></div>`; return; }
  const bad = d.prediction === "phishing", pct = (d.phishing_probability * 100).toFixed(1);
  $("out").innerHTML = bad
    ? `<div class="res bad"><h3 style="color:#ef4444">${SH}POTENTIAL PHISHING WEBSITE</h3><p>Risk: <b>${d.risk}</b> · Detection: phishing (${pct}%)</p><ul>${(d.reasons || []).map(r => `<li>${esc(r)}</li>`).join("")}</ul><p><b>Avoid entering passwords, banking details or personal information.</b></p></div>`
    : `<div class="res ok"><h3 style="color:#22c55e">${SH}LEGITIMATE WEBSITE</h3><p>Prediction: legitimate · Risk: <b>${d.risk}</b> (${pct}% phishing)</p><p>The URL passed the model’s checks. This is not a guarantee of safety.</p></div>`;
}
async function loadMeta() {
  const { on = true, count = 0, last } = await chrome.storage.local.get(["on", "count", "last"]);
  $("on").checked = on; $("count").textContent = count;
  $("last").textContent = last ? new Date(last.time).toLocaleString() : "never";
}
async function scan() {
  if (!/^https?:\/\//i.test(tabUrl)) { $("out").innerHTML = '<div class="res unk"><h3>Not a web page</h3><p>Only http(s) pages can be scanned.</p></div>'; return; }
  $("scan").disabled = true; $("out").innerHTML = '<div class="spin"></div>';
  const d = await chrome.runtime.sendMessage({ type: "scanCurrent", url: tabUrl });
  show(d); $("scan").disabled = false; loadMeta();
}
$("on").onchange = e => chrome.storage.local.set({ on: e.target.checked });
$("scan").onclick = scan;
(async () => {
  const [t] = await chrome.tabs.query({ active: true, currentWindow: true });
  tabUrl = t?.url || ""; $("url").textContent = tabUrl || "No active tab";
  await loadMeta(); if (/^https?:\/\//i.test(tabUrl)) scan();
})();
