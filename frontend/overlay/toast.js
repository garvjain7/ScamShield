// overlay/toast.js — non-blocking soft warning for SUSPICIOUS verdict

function ssShowToast(verdict, customMessage) {
  const existing = document.getElementById("__ss_toast_host");
  if (existing) existing.remove();

  const host = document.createElement("div");
  host.id = "__ss_toast_host";
  const shadow = host.attachShadow({ mode: "closed" });

  const link = document.createElement("link");
  link.rel = "stylesheet";
  link.href = chrome.runtime.getURL("overlay/overlay.css");
  shadow.appendChild(link);

  const toast = document.createElement("div");
  toast.className = "ss-toast";
  const msg = customMessage ||
    `${ssEscape(verdict.company_name || "This company")} is flagged as suspicious.`;
  toast.innerHTML = `
    <span class="ss-toast-icon">&#9888;</span>
    <span class="ss-toast-text">${msg}</span>
    <button class="ss-toast-close" id="__ss_toast_close">&#10005;</button>
  `;
  shadow.appendChild(toast);
  document.body.appendChild(host);

  shadow.getElementById("__ss_toast_close").onclick = () => host.remove();
  setTimeout(() => host && host.remove(), 8000);
}
