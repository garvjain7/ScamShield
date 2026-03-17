// utils/sanitize.js

function ssEscape(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#x27;");
}

// Strip personal fill-in values before sending form text to backend.
// We analyze the STRUCTURE of the form, not the user's private data.
function ssStripPII(text) {
  return text
    .replace(/\b\d{10,12}\b/g, "[PHONE]")
    .replace(/[\w.+-]+@[\w-]+\.[a-z]{2,}/gi, "[EMAIL]")
    .replace(/\b\d{4}\s?\d{4}\s?\d{4}\b/g, "[AADHAR]")
    .replace(/\b[A-Z]{5}\d{4}[A-Z]\b/g, "[PAN]");
}
