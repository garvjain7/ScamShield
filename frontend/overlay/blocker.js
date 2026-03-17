// overlay/blocker.js — hard-block modal for SCAM verdict

function ssShowBlocker(verdict, onProceedAnyway) {
  const existing = document.getElementById("__ss_blocker_host");
  if (existing) existing.remove();

  const host = document.createElement("div");
  host.id = "__ss_blocker_host";
  const shadow = host.attachShadow({ mode: "closed" });

  const link = document.createElement("link");
  link.rel = "stylesheet";
  link.href = chrome.runtime.getURL("overlay/overlay.css");
  shadow.appendChild(link);

  const backdrop = document.createElement("div");
  backdrop.className = "ss-blocker-backdrop";
  backdrop.innerHTML = `
    <div class="ss-blocker-modal">
      <div class="ss-blocker-header">&#9888; Scam Detected</div>
      <div class="ss-blocker-company">${ssEscape(verdict.company_name || "Unknown company")}</div>
      <div class="ss-blocker-reason">
        ${(verdict.sources || []).slice(0, 2).map(s => `
          <div class="ss-blocker-source">
            Reported on <strong>${ssEscape(s.source || "")}</strong>:
            "${ssEscape((s.snippet || "").substring(0, 100))}"
            <a href="${ssEscape(s.url || "")}" target="_blank" rel="noopener">Verify &#8594;</a>
          </div>`).join("")}
        ${(verdict.nlp_signals || []).slice(0, 2).map(s => `
          <div class="ss-blocker-source">
            <strong>${ssEscape(s.type || "")}</strong>:
            "${ssEscape((s.context || "").substring(0, 100))}"
          </div>`).join("")}
      </div>
      <div class="ss-blocker-actions">
        <button class="ss-btn-go-back"      id="__ss_back">&#8592; Go back (safe)</button>
        <button class="ss-btn-proceed-risk" id="__ss_proceed">I understand the risk, proceed</button>
      </div>
    </div>
  `;
  shadow.appendChild(backdrop);
  document.body.appendChild(host);

  shadow.getElementById("__ss_back").onclick    = () => host.remove();
  shadow.getElementById("__ss_proceed").onclick = () => { host.remove(); onProceedAnyway(); };
}
