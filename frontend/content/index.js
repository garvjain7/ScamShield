// content/index.js — boots all content modules and wires messages

(function () {
  // Skip iframes
  if (window !== window.top) return;

  // Skip pages with no job/internship relevance
  const probe = document.title + " " + window.location.href +
                " " + document.body?.innerText?.substring(0, 500);
  if (!/intern|job|apply|career|placement|hiring/i.test(probe)) return;

  // ── Boot ──────────────────────────────────────────────────────────────────
  ssStartObserver();
  ssStartInterceptor();

  const host = window.location.hostname;
  if (Object.keys(SS_CONFIG.KNOWN_SITES).some(d => host.includes(d))) {
    ssInjectPageWorldScript();
  }

  // ── Listen for verdict pushed from background.js ──────────────────────────
  chrome.runtime.onMessage.addListener((message) => {
    if (message.type === "VERDICT") {
      window.__ssVerdict = message.verdict;
      ssPanelUpdate(message.verdict);
    }
  });
})();

// Called by observer.js after debounce
function ssTriggerAnalysis(text, hash) {
  chrome.runtime.sendMessage(
    { type: "ANALYZE", text, hash },
    (verdict) => {
      if (!verdict) return;
      window.__ssVerdict = verdict;
      ssPanelUpdate(verdict);
    }
  );
}
