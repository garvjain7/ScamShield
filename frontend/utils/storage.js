// utils/storage.js — thin wrapper used by content scripts only
// background.js has its own inline storage helpers to avoid import issues.

const SS_STORAGE = {
  get(key) {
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
  },

  set(key, value, ttlMs) {
    return new Promise(resolve => {
      chrome.storage.local.set({
        [key]: { value, expiresAt: Date.now() + ttlMs }
      }, resolve);
    });
  },

  remove(key) {
    return new Promise(resolve => chrome.storage.local.remove(key, resolve));
  }
};
