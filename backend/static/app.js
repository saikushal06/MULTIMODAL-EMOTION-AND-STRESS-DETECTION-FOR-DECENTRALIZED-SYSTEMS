const $ = (selector) => document.querySelector(selector);
let modelId = null;

function notify(message, error = false) {
  const target = $("#notice");
  target.textContent = message;
  target.classList.toggle("error", error);
  target.hidden = false;
}

async function api(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try { message = (await response.json()).detail || message; } catch { /* use status */ }
    throw new Error(message);
  }
  return response.status === 204 ? null : response.json();
}

function showTab(name) {
  document.querySelectorAll(".tab").forEach((tab) => tab.classList.toggle("active", tab.dataset.tab === name));
  document.querySelectorAll(".page").forEach((page) => page.hidden = page.id !== `${name}-page`);
}

function textNode(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

function renderModelCard(card) {
  const target = $("#model-card");
  target.replaceChildren();
  target.append(textNode("p", card.intended_use, "card-use"));
  const groups = [
    ["Not for", card.not_for],
    ["Labels and data", [card.labels, card.training_data]],
    ["Limitations", card.limitations],
  ];
  groups.forEach(([title, values]) => {
    const section = document.createElement("section");
    section.append(textNode("h3", title));
    const list = document.createElement("ul");
    values.forEach((value) => list.append(textNode("li", value)));
    section.append(list);
    target.append(section);
  });
}

function renderTraining(data) {
  const target = $("#training-result");
  target.replaceChildren();
  target.hidden = false;
  target.append(textNode("p", `Model ${data.model_id} · ${data.row_count} rows · seed ${data.seed} · holdout ${(data.test_size * 100).toFixed(0)}%`, "model-summary"));
  Object.entries(data.targets).forEach(([name, result]) => {
    target.append(textNode("h3", `${name} target · ${result.train_rows} train / ${result.test_rows} held out`));
    const grid = document.createElement("div");
    grid.className = "evaluation-list";
    Object.entries(result.evaluation).forEach(([modality, evaluation]) => {
      const card = document.createElement("article");
      card.className = "evaluation-card";
      card.append(textNode("strong", modality.replaceAll("_", " ")));
      card.append(textNode("span", `${evaluation.available_test_rows} test samples`));
      if (evaluation.metrics) {
        card.append(textNode("b", `Macro F1 ${(evaluation.metrics.macro_f1 * 100).toFixed(1)}%`));
        const table = document.createElement("table");
        const header = document.createElement("tr");
        ["Class", "Precision", "Recall", "F1"].forEach((label) => header.append(textNode("th", label)));
        table.append(header);
        evaluation.metrics.class_labels.forEach((label) => {
          const metrics = evaluation.metrics.per_class[label];
          const row = document.createElement("tr");
          [label, metrics.precision, metrics.recall, metrics["f1-score"]].forEach((value, index) => row.append(textNode("td", index ? `${(value * 100).toFixed(1)}%` : String(value))));
          table.append(row);
        });
        card.append(table);
        card.append(textNode("small", `Confusion matrix: ${JSON.stringify(evaluation.metrics.confusion_matrix)}`));
      } else card.append(textNode("span", "No held-out samples with this modality."));
      grid.append(card);
    });
    target.append(grid);
  });
  renderModelCard(data.model_card);
  $("#model-indicator").textContent = `Model ${data.model_id.slice(0, 8)} · v${data.model_version}`;
}

$("#train-file").addEventListener("change", () => {
  $("#train-button").disabled = !$("#train-consent").checked || !$("#train-file").files.length;
});
$("#train-consent").addEventListener("change", () => {
  $("#train-button").disabled = !$("#train-consent").checked || !$("#train-file").files.length;
});
$("#train-button").addEventListener("click", async () => {
  const file = $("#train-file").files[0];
  if (!file || !$("#train-consent").checked) return notify("Choose a CSV and confirm public or consented data.", true);
  const form = new FormData();
  form.append("file", file);
  form.append("confirm_consent", "true");
  const button = $("#train-button");
  button.disabled = true;
  button.textContent = "Training and evaluating…";
  try {
    const data = await api("/api/train", { method: "POST", body: form });
    modelId = data.model_id;
    renderTraining(data);
    notify(`Training complete. Data was not retained. Model ${modelId.slice(0, 8)}.`);
  } catch (error) {
    notify(error.message, true);
  } finally {
    button.textContent = "Train & evaluate →";
    button.disabled = !$("#train-consent").checked || !$("#train-file").files.length;
  }
});

$("#predict-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!modelId) return notify("Train a model first.", true);
  if (!$("#prediction-consent").checked) return notify("Explicit consent is required.", true);
  const form = new FormData(event.currentTarget);
  const body = {
    consent: true,
    purpose: form.get("purpose"),
    pseudonymous_user: form.get("pseudonymous_user") || null,
    stress: form.get("stress") === "on",
    emotion: form.get("emotion") === "on",
  };
  for (const [key, value] of form.entries()) {
    if (["purpose", "pseudonymous_user", "stress", "emotion"].includes(key) || !value) continue;
    body[key] = key === "text" ? value : Number(value);
  }
  try {
    const result = await api(`/api/predict/${modelId}`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
    });
    const target = $("#prediction-result");
    target.replaceChildren();
    target.hidden = false;
    target.append(textNode("h3", "Non-diagnostic research estimate"));
    Object.entries(result.estimates).forEach(([name, estimate]) => {
      target.append(textNode("p", `${name}: ${estimate.estimate} · model confidence ${(estimate.confidence * 100).toFixed(1)}%`));
      target.append(textNode("p", `Contributing modalities: ${estimate.modalities_used.join(", ")} · ${estimate.fusion}`, "muted"));
    });
    target.append(textNode("p", result.disclaimer, "disclaimer"));
    notify(`Analyzed one sample. ${result.privacy}`);
  } catch (error) { notify(error.message, true); }
});

$("#calibrate-button").addEventListener("click", async () => {
  try {
    const samples = JSON.parse($("#calibration-samples").value);
    const data = await api("/api/calibration", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        consent: $("#calibration-consent").checked,
        opt_in: $("#calibration-consent").checked,
        pseudonymous_user: $("#calibration-user").value,
        samples,
      }),
    });
    $("#calibration-result").textContent = `Opt-in completeness profile saved in memory for ${data.pseudonymous_user}: ${JSON.stringify(data.modality_quality_weights)}. ${data.stored_data}`;
    $("#calibration-result").hidden = false;
    notify("Calibration stored in process memory only.");
  } catch (error) { notify(error.message, true); }
});

$("#reset-calibration").addEventListener("click", async () => {
  try {
    const user = encodeURIComponent($("#calibration-user").value);
    const result = await api(`/api/calibration/${user}`, { method: "DELETE" });
    $("#calibration-result").textContent = `Calibration deleted for ${result.pseudonymous_user}.`;
    $("#calibration-result").hidden = false;
    notify("Calibration deleted.");
  } catch (error) { notify(error.message, true); }
});

document.querySelectorAll(".tab").forEach((tab) => tab.addEventListener("click", () => showTab(tab.dataset.tab)));
api("/health").then((health) => { $("#health").textContent = `Local research demo · ${health.status}`; }).catch((error) => notify(error.message, true));
api("/api/model-card").then(renderModelCard).catch(() => {
  renderModelCard({
    intended_use: "Consent-based research and educational demonstrations only.",
    not_for: ["medical diagnosis", "employment decisions", "covert monitoring", "automated intervention"],
    labels: "Learned only from public or explicitly consented examples.",
    training_data: "Uploaded data is not persisted.",
    limitations: ["Context-dependent signals; not validated clinically.", "Confidence is not calibrated clinical certainty."],
  });
});
