// null means results are unavailable. An empty array means a scan found nothing.
let findings = null;
let completedAt = null;
const connection = document.querySelector(".connection");
const lastScan = document.querySelector("#last-scan");
const severity = document.querySelector("#severity");
const body = document.querySelector("tbody");
const empty = document.querySelector("#empty");

const notice = document.querySelector("#action-result");
const pending = new Set();
const supportedStyles = new Set(["paragraph", "h1", "h2", "h3", "code"]);

function targetIds(item) {
  if (isUnusedDocument(item)) return [item.doc_id];
  return item.source === "table"
    ? [item.doc_id, item.table_id, item.row_id, item.column_id]
    : [item.doc_id, item.page_id, item.content_id];
}

function targetKey(item) {
  return JSON.stringify([item.source, ...targetIds(item)]);
}

function canRemediate(item) {
  if (isUnusedDocument(item)) {
    return item.status === "OPEN" && typeof item.doc_id === "string" && !!item.doc_id.trim();
  }
  const supported = item.source === "table" ||
    (item.source === "page" && supportedStyles.has(item.style));
  return supported && item.status === "OPEN" &&
    [...targetIds(item), item.redacted_text]
      .every(value => typeof value === "string" && value.trim());
}

function isUnusedDocument(item) {
  return item.source === "metadata" && item.type === "unused_document";
}

async function submitRedaction(item) {
  const { doc_id, page_id, content_id, style, table_id, row_id, column_id, redacted_text } = item;
  const table = item.source === "table";
  const payload = table
    ? { doc_id, table_id, row_id, column_id, redacted_text }
    : { doc_id, page_id, content_id, redacted_text, style };
  const response = await fetch(table ? "/remediate/table" : "/remediate/page", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error("Submission failed");
  const result = await response.json();
  if (result.status !== "PENDING") throw new Error("Unexpected response");
}

async function remediate(item) {
  if (!findings?.includes(item) || connection.dataset.state === "failed") return;
  const key = targetKey(item);
  if (!canRemediate(item) || pending.has(key)) return;
  const deleting = isUnusedDocument(item);
  const message = deleting
    ? `Delete the entire Coda document "${item.doc_id}", including all pages and tables? This affects everyone with access.`
    : `Redact this ${item.source === "table" ? "cell" : "line"} at ${targetIds(item).join(" / ")}? This may overwrite newer edits.`;
  if (!window.confirm(message)) return;

  const operation = deleting ? "deletion" : "redaction";
  pending.add(key);
  notice.textContent = `Submitting ${operation}…`;
  renderFindings();
  try {
    if (deleting) {
      const response = await fetch(`/remediate/document/${encodeURIComponent(item.doc_id)}`, {
        method: "DELETE",
      });
      if (!response.ok || (await response.json()).status !== "PENDING") {
        throw new Error("Deletion was not acknowledged");
      }
    } else {
      await submitRedaction(item);
    }
    notice.textContent = `Document ${item.doc_id}: ${operation} requested. Check the next scan for confirmation.`;
  } catch {
    pending.delete(key);
    notice.textContent = `Could not confirm ${operation} for ${item.doc_id}. Check Coda before retrying.`;
    renderFindings();
  }
}

function renderFindings() {
  if (findings === null) {
    severity.disabled = true;
    return;
  }

  severity.disabled = false;
  document.querySelector("#total").textContent = findings.length;
  for (const level of ["High", "Medium"]) {
    document.getElementById(level.toLowerCase()).textContent =
      findings.filter(item => item.severity === level.toUpperCase()).length;
  }

  body.replaceChildren();
  for (const item of findings) {
    if (severity.value && item.severity !== severity.value.toUpperCase()) continue;

    const row = body.insertRow();
    const submitted = pending.has(targetKey(item));
    for (const field of ["type", "severity", "source", "message"]) {
      row.insertCell().textContent = item[field] ?? "—";
    }
    row.insertCell().textContent = submitted ? "PENDING" : item.status;
    const action = document.createElement("button");
    const deleting = isUnusedDocument(item);
    action.textContent = submitted ? "Pending" : deleting ? "Delete document" : "Redact";
    if (deleting) action.className = "delete-document";
    action.disabled = submitted || !canRemediate(item) || connection.dataset.state === "failed";
    action.addEventListener("click", () => remediate(item));
    row.insertCell().append(action);
  }

  empty.hidden = body.rows.length > 0;
  empty.querySelector("h3").textContent = findings.length ? "No matching findings" : "No findings";
  empty.querySelector("p").textContent = findings.length
    ? "Try a different severity."
    : "The scan returned no findings.";
}

const states = {
  waiting: "Waiting for scan",
  running: "Scanning…",
  completed: "Connected",
  failed: "Scan failed",
};

async function refresh() {
  try {
    const response = await fetch("/findings", { cache: "no-store" });
    if (!response.ok) throw new Error("Scan results unavailable");
    const data = await response.json();
    const previousState = connection.dataset.state;
    connection.textContent = states[data.state];
    connection.dataset.state = data.state;
    if (data.last_scan_at !== completedAt || previousState !== data.state) {
      completedAt = data.last_scan_at;
      findings = completedAt ? data.findings : null;
      const targets = new Set(data.findings.map(targetKey));
      for (const key of pending) {
        if (!targets.has(key)) pending.delete(key);
      }
      if (findings === null) {
        // The server restarted and has no results yet.
        body.replaceChildren();
        for (const card of document.querySelectorAll(".cards strong")) {
          card.textContent = "—";
        }
        empty.hidden = false;
      }
      renderFindings();
    }
    lastScan.textContent = completedAt
      ? "Last successful scan: " + new Date(completedAt).toLocaleString()
      : "No completed scans yet";
    if (findings === null) {
      empty.querySelector("h3").textContent = data.state === "failed"
        ? "Scheduled scan failed" : "Waiting for findings";
      empty.querySelector("p").textContent = data.state === "failed"
        ? "Check the server logs. The scheduler will retry at the next interval."
        : "Results will appear after the first successful scheduled scan.";
    }
  } catch {
    connection.textContent = "Disconnected";
    connection.dataset.state = "failed";
    renderFindings();
    lastScan.textContent = completedAt
      ? "Showing saved results from " + new Date(completedAt).toLocaleString()
      : "Cannot reach the dashboard API. Retrying…";
  } finally {
    window.setTimeout(refresh, 5000);
  }
}

severity.addEventListener("change", renderFindings);
refresh();
