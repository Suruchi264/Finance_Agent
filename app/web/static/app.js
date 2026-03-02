function el(id) { return document.getElementById(id); }

function parseAliases(raw) {
  if (!raw) return [];
  return raw.split(",").map(s => s.trim()).filter(Boolean);
}

function safeJsonParse(text) {
  if (!text || !text.trim()) return [];
  try {
    const v = JSON.parse(text);
    if (!Array.isArray(v)) throw new Error("Transactions must be a JSON array.");
    return v;
  } catch (e) {
    throw new Error("Invalid transactions JSON: " + e.message);
  }
}

function pretty(obj) {
  return JSON.stringify(obj, null, 2);
}

function renderReport(report) {
  const risk = report.risk_level || "n/a";
  const score = report.risk_score ?? "n/a";
  const decision = report.decision || "n/a";
  const traceId = report.trace_id || "n/a";

  const reasons = (report.reasons || []).map(r => `<li>${escapeHtml(r)}</li>`).join("");
  const evidence = (report.evidence || []).map(ev => {
    const title = escapeHtml(ev.title || "article");
    const link = ev.link || "#";
    const src = escapeHtml(ev.source || "");
    const pub = escapeHtml(ev.published || "");
    return `<li><a href="${link}" target="_blank" rel="noreferrer">${title}</a>
      <span class="muted"> ${src ? " • " + src : ""}${pub ? " • " + pub : ""}</span></li>`;
  }).join("");

  return `
  <div class="report">
    <div class="badges">
      <span class="badge risk-${risk.toLowerCase()}">Risk: ${risk}</span>
      <span class="badge">Score: ${score}</span>
      <span class="badge">Decision: ${decision}</span>
      <span class="badge muted">Trace: ${traceId}</span>
    </div>

    <h3>Reasons</h3>
    ${reasons ? `<ul>${reasons}</ul>` : `<div class="muted">No reasons.</div>`}

    <h3>Evidence (Negative News)</h3>
    ${evidence ? `<ul>${evidence}</ul>` : `<div class="muted">No evidence.</div>`}

    <details>
      <summary>Raw JSON</summary>
      <pre>${escapeHtml(pretty(report))}</pre>
    </details>
  </div>`;
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

async function runInvestigation() {
  el("status").textContent = "Running investigation...";
  el("output").classList.add("muted");
  el("output").textContent = "Working...";

  const payload = {
    entity_type: el("entity_type").value,
    name: el("name").value.trim(),
    country: el("country").value.trim() || null,
    dob_or_incorp: el("dob_or_incorp").value.trim() || null,
    aliases: parseAliases(el("aliases").value),
    transactions: safeJsonParse(el("transactions").value),
  };

  if (!payload.name) {
    el("status").textContent = "";
    el("output").textContent = "Name is required.";
    return;
  }

  const res = await fetch("/investigate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const text = await res.text();
    el("status").textContent = "Failed.";
    el("output").classList.remove("muted");
    el("output").textContent = `Error (${res.status}): ${text}`;
    return;
  }

  const report = await res.json();
  el("status").textContent = "Done.";
  el("output").classList.remove("muted");
  el("output").innerHTML = renderReport(report);
}

function resetForm() {
  el("entity_type").value = "person";
  el("name").value = "John Doe";
  el("country").value = "SG";
  el("dob_or_incorp").value = "";
  el("aliases").value = "J. Doe, Jonathan Doe";
  el("transactions").value = `[
  {"amount": 9500, "currency": "USD", "counterparty_country": "SG", "channel": "wire"},
  {"amount": 9800, "currency": "USD", "counterparty_country": "SG", "channel": "wire"},
  {"amount": 9700, "currency": "USD", "counterparty_country": "SG", "channel": "wire"},
  {"amount": 12000, "currency": "USD", "counterparty_country": "IR", "channel": "wire"}
]`;
  el("status").textContent = "";
  el("output").textContent = "No results yet. Click “Run Investigation”.";
  el("output").classList.add("muted");
}

document.addEventListener("DOMContentLoaded", () => {
  el("runBtn").addEventListener("click", () => runInvestigation().catch(e => {
    el("status").textContent = "Failed.";
    el("output").classList.remove("muted");
    el("output").textContent = e.message;
  }));

  el("resetBtn").addEventListener("click", resetForm);
});
