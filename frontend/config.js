// config.js — loaded first in every content script context
// Change API_BASE_URL when you deploy. Nowhere else.

const SS_CONFIG = {
  API_BASE_URL: "http://localhost:8000",   // swap to https://your-api.com in prod

  SCORE_THRESHOLDS: {
    SCAM:       75,
    SUSPICIOUS: 35
  },

  CACHE_TTL_MS: 24 * 60 * 60 * 1000,   // 24 hours

  DANGEROUS_PATTERNS: [
    /apply(\s+now)?/i,
    /submit(\s+application)?/i,
    /proceed/i,
    /confirm(\s+selection)?/i,
    /pay(\s+now)?/i,
    /register(\s+now)?/i,
    /upload(\s+document)?/i,
    /next\s+step/i,
    /complete\s+(form|application)/i
  ],

  DANGEROUS_LINK_PATTERNS: [
    /wa\.me\//i,
    /t\.me\//i,
    /bit\.ly|tinyurl|ow\.ly|shorte\.st/i
  ],

  KNOWN_SITES: {
    "docs.google.com": "google_form",
    "internshala.com": "internshala",
    "unstop.com":      "unstop",
    "linkedin.com":    "linkedin"
  }
};
