// background.js — service worker
// Single place that talks to the backend. All tabs share this.

const API_BASE = "http://localhost:8000";   // must match frontend/config.js

// ── Message router ──────────────────────────────────────────────────────────
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type === "ANALYZE") {
    handleAnalyze(message.text, message.hash, sender.tab?.id)
      .then(sendResponse)
      .catch(() => sendResponse({ level: "UNKNOWN", error: true }));
    return true;  // keep channel open for async response
  }

  if (message.type === "FEEDBACK") {
    handleFeedback(message.payload)
      .then(() => sendResponse({ ok: true }))
      .catch(() => sendResponse({ ok: false }));
    return true;
  }
});

// ── Analysis ────────────────────────────────────────────────────────────────
async function handleAnalyze(text, hash, tabId) {
  const cacheKey = `verdict_${hash}`;

  // 1. Check chrome.storage.local (device-side cache, instant)
  const cached = await storageGet(cacheKey);
  if (cached) {
    pushVerdictToTab(tabId, cached);
    return cached;
  }

  // 2. Call FastAPI backend
  let verdict;
  try {
    const res = await fetch(`${API_BASE}/analyze`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ text, hash })
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    verdict = await res.json();
  } catch (err) {
    // Backend unreachable — fail open, never block the user
    verdict = { level: "UNKNOWN", error: true, company_name: null, sources: [], nlp_signals: [] };
  }

  // 3. Cache locally for 24 h
  await storageSet(cacheKey, verdict, 24 * 60 * 60 * 1000);

  // 4. Push verdict to the tab's content script
  pushVerdictToTab(tabId, verdict);

  return verdict;
}

function pushVerdictToTab(tabId, verdict) {
  if (!tabId) return;
  chrome.tabs.sendMessage(tabId, { type: "VERDICT", verdict }).catch(() => {});
}

// ── Feedback ────────────────────────────────────────────────────────────────
async function handleFeedback(payload) {
  try {
    await fetch(`${API_BASE}/feedback`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify(payload)
    });
  } catch (_) {
    // Feedback failures are silent — never interrupt the user
  }
}

// ── Storage helpers (Promise wrappers around chrome.storage.local) ───────────
function storageGet(key) {
  return new Promise(resolve => {
    chrome.storage.local.get(key, result => {
      const item = result[key];
      if (!item) return resolve(null);
      if (item.expiresAt && Date.now() > item.expiresAt) {
        chrome.storage.local.remove(key);
        return resolve(null);
      }
      resolve(item.value);
    });
  });
}

function storageSet(key, value, ttlMs) {
  return new Promise(resolve => {
    chrome.storage.local.set({
      [key]: { value, expiresAt: Date.now() + ttlMs }
    }, resolve);
  });
}
