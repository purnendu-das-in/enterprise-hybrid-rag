const userSelect = document.querySelector("#userSelect");
const accessList = document.querySelector("#accessList");
const messages = document.querySelector("#messages");
const form = document.querySelector("#queryForm");
const input = document.querySelector("#queryInput");
const traceOutput = document.querySelector("#traceOutput");
const evalOutput = document.querySelector("#evalOutput");
const runEval = document.querySelector("#runEval");

let lastResponse = null;

async function loadUsers() {
  const users = await fetch("/api/v1/users").then((response) => response.json());
  userSelect.innerHTML = users
    .map((user) => `<option value="${user.user_id}">${user.display_name} - ${user.role}</option>`)
    .join("");
  userSelect.value = "finance-manager";
  await loadAccess();
}

async function loadAccess() {
  const data = await fetch(`/api/v1/security/access/${userSelect.value}`).then((response) =>
    response.json(),
  );
  accessList.innerHTML = data.documents
    .map(
      (doc) =>
        `<div class="doc-row"><strong>${doc.title}</strong><br>${doc.department} / ${doc.classification}</div>`,
    )
    .join("");
}

function addMessage(text, type = "assistant", meta = "") {
  const node = document.createElement("div");
  node.className = `message ${type}`;
  node.innerHTML = `${text.replaceAll("\n", "<br>")}${meta ? `<small>${meta}</small>` : ""}`;
  messages.appendChild(node);
}

function updateTrace(response) {
  lastResponse = response;
  const trace = response.retrieval_trace || {};
  document.querySelector("#bm25Count").textContent = trace.bm25_count || 0;
  document.querySelector("#vectorCount").textContent = trace.vector_count || 0;
  document.querySelector("#fusedCount").textContent = trace.fused_count || 0;
  document.querySelector("#aclCount").textContent = trace.acl_filtered_count || 0;
  traceOutput.textContent = JSON.stringify(response, null, 2);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const query = input.value.trim();
  if (!query) return;
  addMessage(query, "user");
  const response = await fetch("/api/v1/query", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-User-Id": userSelect.value,
    },
    body: JSON.stringify({ query }),
  }).then((result) => result.json());
  const citationText = response.citations
    .map((citation) => `${citation.source_id}: ${citation.title} v${citation.version}`)
    .join(" | ");
  addMessage(response.answer, "assistant", `${response.confidence} confidence | ${Math.round(response.latency_ms)} ms | ${citationText}`);
  updateTrace(response);
});

runEval.addEventListener("click", async () => {
  evalOutput.textContent = "Running evaluation...";
  const response = await fetch("/api/v1/evaluations", { method: "POST" }).then((result) =>
    result.json(),
  );
  evalOutput.textContent = JSON.stringify(response, null, 2);
});

document.querySelectorAll(".tabs button").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".tabs button").forEach((item) => item.classList.remove("active"));
    document.querySelectorAll(".tab").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    document.querySelector(`#${button.dataset.tab}`).classList.add("active");
    if (button.dataset.tab === "retrieval" && lastResponse) updateTrace(lastResponse);
  });
});

userSelect.addEventListener("change", loadAccess);
loadUsers();
