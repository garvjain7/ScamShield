// content/interceptor.js — capture-phase event interception

function ssStartInterceptor() {
  document.addEventListener("click",  _onInteraction, { capture: true, passive: false });
  document.addEventListener("submit", _onSubmit,      { capture: true, passive: false });
  document.addEventListener("change", _onFileChange,  { capture: true, passive: false });
}

function _onInteraction(event) {
  const el = event.target.closest('button, a, input[type="submit"], [role="button"]');
  if (!el) return;

  const text = (el.innerText || el.value || el.getAttribute("aria-label") || "").trim();
  const href = el.getAttribute("href") || "";

  const isAction  = SS_CONFIG.DANGEROUS_PATTERNS.some(p => p.test(text));
  const isDangLink = SS_CONFIG.DANGEROUS_LINK_PATTERNS.some(p => p.test(href));
  if (!isAction && !isDangLink) return;

  _handle(event, el);
}

function _onSubmit(event) {
  _handle(event, event.target);
}

function _onFileChange(event) {
  if (event.target.type !== "file") return;
  const v = window.__ssVerdict;
  if (v && (v.level === "SCAM" || v.level === "SUSPICIOUS")) {
    ssShowToast(v, "Uploading a document to a flagged company.");
  }
}

function _handle(event, el) {
  const v = window.__ssVerdict;
  if (!v || v.level === "UNKNOWN" || v.level === "LEGIT") return;

  if (v.level === "SCAM") {
    event.preventDefault();
    event.stopImmediatePropagation();
    ssShowBlocker(v, () => {
      // User explicitly chose to proceed — log it, then re-fire
      chrome.runtime.sendMessage({
        type: "FEEDBACK",
        payload: {
          company_name:   v.company_name || "",
          system_verdict: v.level,
          user_verdict:   "CONFIRMED_PROCEED",
          action_taken:   "USER_OVERRIDE",
          form_hash:      v.form_hash || ""
        }
      });
      el.dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true }));
    });
    return;
  }

  if (v.level === "SUSPICIOUS" && !window.__ssWarnedThisSession) {
    window.__ssWarnedThisSession = true;
    ssShowToast(v);
  }
}
