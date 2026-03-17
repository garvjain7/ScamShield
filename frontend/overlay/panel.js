// overlay/panel.js — persistent verdict badge (bottom-right corner)

function ssPanelUpdate(verdict) {
  let host = document.getElementById("__ss_panel_host");

  if (!host) {
    host = document.createElement("div");
    host.id = "__ss_panel_host";
    document.body.appendChild(host);
    host._shadow = host.attachShadow({ mode: "closed" });
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = chrome.runtime.getURL("overlay/overlay.css");
    host._shadow.appendChild(link);
    const root = document.createElement("div");
    root.className = "ss-panel";
    root.id = "__ss_panel_root";
    host._shadow.appendChild(root);
    host._root = root;
  }

  const colors = { SCAM: "#c0392b", SUSPICIOUS: "#e67e22",
                   LEGIT: "#27ae60", UNKNOWN: "#7f8c8d" };
  const color = colors[verdict.level] || "#7f8c8d";

  host._root.innerHTML = `
    <div class="ss-badge" style="background:${color}">${ssEscape(verdict.level)}</div>
    <div class="ss-company">${ssEscape(verdict.company_name || "Unknown company")}</div>

    ${verdict.mca21_registered === false
      ? '<div class="ss-fact ss-fact--bad">Not registered on MCA21</div>' : ""}
    ${(verdict.domain_age_days !== null && verdict.domain_age_days !== undefined && verdict.domain_age_days < 180)
      ? `<div class="ss-fact ss-fact--bad">Domain only ${verdict.domain_age_days} days old</div>` : ""}

    ${verdict.sources && verdict.sources.length > 0 ? `
      <div class="ss-section">Reported on</div>
      <div class="ss-sources">
        ${verdict.sources.slice(0, 3).map(s => `
          <div class="ss-source">
            <span class="ss-source-name">${ssEscape(s.source || "")}</span>
            <span class="ss-source-snippet">${ssEscape((s.snippet || "").substring(0, 90))}</span>
            <a class="ss-source-link" href="${ssEscape(s.url || "")}"
               target="_blank" rel="noopener">Verify &#8594;</a>
          </div>`).join("")}
      </div>` : ""}

    ${verdict.nlp_signals && verdict.nlp_signals.length > 0 ? `
      <div class="ss-section">Detected in form</div>
      ${verdict.nlp_signals.slice(0, 3).map(s => `
        <div class="ss-signal">
          <span class="ss-signal-type">${ssEscape(s.type || "")}</span>
          <span class="ss-signal-quote">"${ssEscape((s.context || "").substring(0, 80))}"</span>
        </div>`).join("")}` : ""}

    <div class="ss-feedback-row">
      <button class="ss-btn-scam"  id="__ss_btn_scam">Scam &#10003;</button>
      <button class="ss-btn-legit" id="__ss_btn_legit">Legit &#10003;</button>
    </div>
  `;

  host._shadow.getElementById("__ss_btn_scam").onclick  = () => _feedback("CONFIRM_SCAM", verdict);
  host._shadow.getElementById("__ss_btn_legit").onclick = () => _feedback("FALSE_POSITIVE", verdict);
}

function _feedback(userVerdict, verdict) {
  chrome.runtime.sendMessage({
    type: "FEEDBACK",
    payload: {
      company_name:   verdict.company_name || "",
      system_verdict: verdict.level,
      user_verdict:   userVerdict,
      action_taken:   "PANEL_FEEDBACK",
      form_hash:      verdict.form_hash || ""
    }
  });
  const host = document.getElementById("__ss_panel_host");
  if (host && host._root) {
    const row = host._shadow.querySelector(".ss-feedback-row");
    if (row) row.innerHTML = "<em style='color:#888;font-size:12px;padding:4px 0'>Thanks for your feedback</em>";
  }
}
