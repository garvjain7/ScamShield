// utils/normalize.js

function ssNormalize(name) {
  if (!name) return "";
  return name
    .toLowerCase()
    .replace(/\b(pvt|ltd|private|limited|solutions|services|technologies|tech|india|global)\b/g, "")
    .replace(/[^a-z0-9\s]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

function ssExtractCompanyName(text) {
  const patterns = [
    /(?:internship\s+at|working\s+at|join\s+us\s+at|company\s*[:\-]\s*)([A-Z][A-Za-z\s&.]{2,40})/i,
    /^([A-Z][A-Za-z\s&.]{2,40}(?:Pvt|Ltd|Limited|Solutions|Technologies))/m
  ];
  for (const p of patterns) {
    const m = text.match(p);
    if (m) return m[1].trim();
  }
  return null;
}
