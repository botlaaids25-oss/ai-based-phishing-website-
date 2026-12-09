const API = "http://127.0.0.1:5000/api/scan";
const cache = new Map(), pending = new Map();
const TTL = 5 * 60 * 1000;
const isWeb = u => /^https?:\/\//i.test(u || "");
const isOwn = u => u.startsWith("http://127.0.0.1:5000");

async function enabled() { const { on = true } = await chrome.storage.local.get("on"); return on; }

async function check(url, force = false) {
  const c = cache.get(url);
  if (!force && c && Date.now() - c.t < TTL) return c.r;            // avoid duplicate scans
  if (pending.has(url)) return pending.get(url);
  const p = (async () => {
    const ctl = new AbortController(), to = setTimeout(() => ctl.abort(), 4000);
    try {
      const r = await fetch(API, { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url, source: "extension" }), signal: ctl.signal });
      if (!r.ok) throw new Error("bad status");
      const d = await r.json();
      cache.set(url, { t: Date.now(), r: d });
      const { count = 0 } = await chrome.storage.local.get("count");
      await chrome.storage.local.set({ count: count + 1, last: { url, prediction: d.prediction, risk: d.risk, time: Date.now() } });
      return d;
    } catch (e) { return { error: "Unable to verify this website" }; }   // never treated as legitimate
    finally { clearTimeout(to); pending.delete(url); }
  })();
  pending.set(url, p);
  return p;
}

function warn(tabId, url, d) {
  const q = new URLSearchParams({ url, risk: d.risk, p: d.phishing_probability, reasons: JSON.stringify(d.reasons || []) });
  chrome.tabs.update(tabId, { url: chrome.runtime.getURL("warning.html") + "?" + q });
}

chrome.runtime.onMessage.addListener((m, sender, send) => {
  (async () => {
    if (m.type === "checkLink") {
      if (!(await enabled())) return send({ verdict: "off" });
      const d = await check(m.url);
      if (d.error) return send({ verdict: "unknown" });
      if (d.prediction === "phishing") { warn(sender.tab.id, m.url, d); return send({ verdict: "phishing" }); }
      return send({ verdict: "legitimate" });
    }
    if (m.type === "scanCurrent") return send(await check(m.url, true));
  })();
  return true; // async response
});

// Direct navigation, address bar, redirects, external links: scanned AFTER the page commits.
// (Chrome/Edge do not let an async ML request cancel a navigation, so this is reactive protection.)
chrome.webNavigation.onCommitted.addListener(async d => {
  if (d.frameId !== 0 || !isWeb(d.url) || isOwn(d.url) || !(await enabled())) return;
  const r = await check(d.url);
  if (r.error) return chrome.action.setBadgeText({ tabId: d.tabId, text: "?" });
  if (r.prediction === "phishing") warn(d.tabId, d.url, r);
  else { chrome.action.setBadgeText({ tabId: d.tabId, text: "OK" }); chrome.action.setBadgeBackgroundColor({ tabId: d.tabId, color: "#16a34a" }); }
});
