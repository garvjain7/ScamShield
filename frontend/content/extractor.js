// content/extractor.js — pulls clean text from the current page

function ssExtractFormText() {
  const host = window.location.hostname;
  const siteType = Object.entries(SS_CONFIG.KNOWN_SITES)
    .find(([domain]) => host.includes(domain))?.[1];

  switch (siteType) {
    case "google_form":  return _extractGoogleForm();
    case "internshala":  return _extractInternshala();
    default:             return _extractGeneric();
  }
}

function _extractGoogleForm() {
  const title       = document.querySelector('[role="heading"]')?.innerText || "";
  const description = document.querySelector(".freebirdFormviewerViewDescriptionText")?.innerText || "";
  const questions   = Array.from(document.querySelectorAll('[role="listitem"]'))
    .map(el => el.innerText).join("\n");
  return ssStripPII(`${title}\n${description}\n${questions}`).substring(0, 4000);
}

function _extractInternshala() {
  const sel = [".internship_meta", ".about_company", ".job_description", "h1", ".company-name"];
  return ssStripPII(sel.map(s => document.querySelector(s)?.innerText || "").join("\n"))
    .substring(0, 4000);
}

function _extractGeneric() {
  const candidates = document.querySelectorAll(
    'form, [class*="job"], [class*="intern"], [class*="apply"], [class*="career"]'
  );
  const source = candidates.length
    ? Array.from(candidates).map(el => el.innerText).join("\n")
    : document.body.innerText;
  return ssStripPII(source.substring(0, 4000));
}
