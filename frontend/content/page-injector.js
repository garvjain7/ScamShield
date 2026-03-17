// content/page-injector.js
// Injects a <script> into the PAGE world to intercept fetch/XHR calls.
// Only used on known SPA sites. The CustomEvent is the bridge back.

function ssInjectPageWorldScript() {
  const script = document.createElement("script");
  script.textContent = `(function() {
    const _origFetch = window.fetch;
    window.fetch = function(input, init) {
      const url = typeof input === "string" ? input : (input && input.url) || "";
      if (/apply|register|submit|internship/i.test(url)) {
        document.dispatchEvent(new CustomEvent("__ss_fetch", { detail: { url } }));
      }
      return _origFetch.apply(this, arguments);
    };

    const _origOpen = XMLHttpRequest.prototype.open;
    XMLHttpRequest.prototype.open = function(method, url) {
      if (/apply|register|submit/i.test(url)) {
        document.dispatchEvent(new CustomEvent("__ss_xhr", { detail: { url } }));
      }
      return _origOpen.apply(this, arguments);
    };
  })();`;
  document.documentElement.appendChild(script);
  script.remove();

  document.addEventListener("__ss_fetch", e => _onNet(e.detail));
  document.addEventListener("__ss_xhr",   e => _onNet(e.detail));
}

function _onNet(detail) {
  const v = window.__ssVerdict;
  if (v && (v.level === "SCAM" || v.level === "SUSPICIOUS")) {
    ssShowToast(v, `Network request intercepted: ${ssEscape(detail.url)}`);
  }
}
