// content/observer.js — MutationObserver, re-triggers analysis on SPA navigation

let _lastHash = null;

function ssStartObserver() {
  // Run once on initial load
  setTimeout(_check, 1200);

  // Watch for DOM mutations (SPA route changes, lazy-loaded forms)
  const obs = new MutationObserver(() => {
    clearTimeout(window._ssDebounce);
    window._ssDebounce = setTimeout(_check, 800);
  });
  obs.observe(document.body, { childList: true, subtree: true, attributes: false });
}

function _check() {
  const text = ssExtractFormText();
  if (text.length < 100) return;

  const hash = ssHash(text);
  if (hash === _lastHash) return;   // content unchanged, skip
  _lastHash = hash;

  ssTriggerAnalysis(text, hash);
}
