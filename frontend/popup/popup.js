// popup/popup.js — reads cached verdict from storage, shows in toolbar popup

chrome.storage.local.get(null, (all) => {
  const el = document.getElementById("content");

  const entries = Object.values(all)
    .filter(v => v && v.value && v.value.level)
    .sort((a, b) => (b.expiresAt || 0) - (a.expiresAt || 0));

  if (!entries.length) return;   // leave placeholder

  const v = entries[0].value;
  const colors = { SCAM: "#c0392b", SUSPICIOUS: "#e67e22",
                   LEGIT: "#27ae60", UNKNOWN: "#7f8c8d" };
  const color = colors[v.level] || "#7f8c8d";

  el.innerHTML = `
    <div class="verdict" style="color:${color}">${v.level || "UNKNOWN"}</div>
    <div class="company">${(v.company_name || "Unknown company").substring(0, 50)}</div>
    <div class="row"><span>Risk score</span><span>${v.risk_score ?? "—"}</span></div>
    <div class="row">
      <span>MCA21 registered</span>
      <span class="${v.mca21_registered ? "good" : "bad"}">
        ${v.mca21_registered === true ? "&#10003; Yes" :
          v.mca21_registered === false ? "&#10007; No" : "—"}
      </span>
    </div>
    <div class="row">
      <span>Domain age</span>
      <span class="${v.domain_age_days != null && v.domain_age_days < 180 ? "bad" : "good"}">
        ${v.domain_age_days != null ? v.domain_age_days + " days" : "—"}
      </span>
    </div>
    <div class="row">
      <span>Reports found</span>
      <span class="${(v.sources || []).length > 0 ? "bad" : "good"}">
        ${(v.sources || []).length}
      </span>
    </div>
    <div class="row">
      <span>NLP signals</span>
      <span class="${(v.nlp_signals || []).length > 0 ? "bad" : "muted"}">
        ${(v.nlp_signals || []).length}
      </span>
    </div>
  `;
});
