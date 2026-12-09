// Intercepts plain left-clicks on links to OTHER sites, asks the background script to scan first.
document.addEventListener("click", async e => {
  if (e.defaultPrevented || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  const a = e.target.closest && e.target.closest("a[href]");
  if (!a || a.hasAttribute("download")) return;
  let u; try { u = new URL(a.href); } catch { return; }
  if (!/^https?:$/.test(u.protocol) || u.origin === location.origin) return;
  e.preventDefault(); e.stopImmediatePropagation();
  let res = { verdict: "unknown" };
  try { res = await chrome.runtime.sendMessage({ type: "checkLink", url: u.href }); } catch (_) {}
  if (res.verdict === "phishing") return;               // background shows the warning page
  if (res.verdict === "unknown" &&
      !confirm("PhishShield AI: Unable to verify this website.\n\n" + u.href + "\n\nContinue anyway?")) return;
  if (a.target && a.target !== "_self") window.open(u.href, a.target, "noopener"); else location.href = u.href;
}, true);
