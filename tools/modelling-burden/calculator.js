const $ = id => document.getElementById(id);
const form = $("estimator");
const numericInputs = [...form.querySelectorAll('input[type="number"]')];
const activityInputs = [...document.querySelectorAll('#guidance-title ~ details input')];
const money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
const hours = new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 });
const asMoney = value => money.format(value);
const asHours = value => hours.format(value) + " h";
const totalRows = [
  ["Upfront spending", "upfront", asMoney],
  ["Initial personal hours", "initial", asHours],
  ["Total spending", "spend", asMoney],
  ["Total personal hours", "personal", asHours],
];
const breakdownRows = [
  ["Spending per month", "monthlySpend", asMoney],
  ["Personal hours per month", "monthlyPersonal", asHours],
  ["Extra models", "extra", asMoney],
  ["Extra builds, magnetising and conversion", "extraHours", asHours],
  ["Creative work", "creativeHours", asHours],
  ["Allocated shared cost (included)", "share", asMoney],
  ["Delegated hours (separate)", "delegated", asHours],
  ["Group terrain hours (separate)", "group", asHours],
];
const topics = {
  assembly: [["A01", "Sprue clipping"], ["A02", "Mold-line removal"]],
  resin: [["A06", "Resin preparation and sanding"]],
  glue: [["A04", "Adhesives and plastic cement"]],
  paint: [["A03", "Assembly and painting posture"]],
  spray: [["A05", "Airbrushing and aerosol priming"]],
};
const example = {
  scenario: "Illustrative model project",
  months: 12,
  base: 80,
  extra: 20,
  tools: 10,
  commission: 30,
  other: 5,
  creativecash: 5,
  assembly: 4,
  paint: 8,
  extrahrs: 2,
  modify: 1,
  creativehrs: 3,
  monthlycash: 5,
  monthlyhrs: 1,
  shared: 60,
  people: 3,
  delegated: 6,
  terrainhrs: 9,
};

let saved = null;

function valueOf(input) {
  if (input.validity.badInput) return NaN;
  if (input.value === "") return null;
  const value = input.valueAsNumber;
  return input.validity.valid && Number.isFinite(value) ? value : NaN;
}

function estimate() {
  const values = Object.fromEntries(numericInputs.map(input => [input.id, valueOf(input)]));
  const invalid = new Set(numericInputs.filter(input => Number.isNaN(values[input.id])).map(input => input.id));
  const { months, shared, people } = values;
  if (shared > 0 && people === null) invalid.add("people");
  const partial = { name: $("scenario").value.trim() || "Untitled scenario", months, invalid };

  if ([...invalid].some(id => id !== "months")) return partial;

  const sum = (...ids) => ids.reduce((total, id) => total + (values[id] ?? 0), 0);
  const share = shared > 0 ? shared / people : 0;
  const upfront = sum("base", "extra", "tools", "commission", "other", "creativecash") + share;
  const initial = sum("assembly", "paint", "extrahrs", "modify", "creativehrs");
  const spend = months > 0 ? upfront + sum("monthlycash") * months : null;
  const personal = months > 0 ? initial + sum("monthlyhrs") * months : null;
  const metrics = {
    share, upfront, initial, spend, personal,
    monthlySpend: months > 0 ? spend / months : null,
    monthlyPersonal: months > 0 ? personal / months : null,
    extra: values.extra ?? 0,
    extraHours: sum("extrahrs", "modify"),
    creativeHours: values.creativehrs ?? 0,
    delegated: values.delegated,
    group: values.terrainhrs,
  };
  if (Object.values(metrics).some(value => value !== null && !Number.isFinite(value))) {
    return { ...partial, overflow: true };
  }
  return { ...partial, metrics };
}

function element(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}

function display(value, format) {
  return typeof value === "number" && Number.isFinite(value) ? format(value) : "—";
}

function showMetrics(container, rows, metrics) {
  container.replaceChildren(...rows.map(([label, key, format]) => {
    const item = document.createElement("div");
    const value = element("dd", display(metrics?.[key], format));
    value.id = "metric-" + key;
    item.append(element("dt", label), value);
    return item;
  }));
}

function renderComparison(current) {
  $("compare").hidden = !saved;
  if (!saved) return;
  const sameHorizon = current.months === saved.months;
  const equivalent = $("coverage").checked;
  const comparable = sameHorizon && equivalent && current.metrics;
  $("compare-note").textContent = !sameHorizon
    ? "Set both scenarios to the same positive horizon to compare differences."
    : !current.metrics ? "Correct the current inputs to compare differences."
    : equivalent ? "" : "Confirm equivalent build coverage to see differences.";

  const rows = [
    ["Scenario", saved.name, current.name, "—"],
    ["Horizon (months)", saved.months, display(current.months, String), sameHorizon ? "Same" : "Different"],
    ...[...totalRows, ...breakdownRows.slice(0, 2)].map(([label, key, format]) => {
      const a = saved.metrics[key];
      const b = current.metrics?.[key];
      return [label, display(a, format), display(b, format), comparable ? display(b - a, format) : "—"];
    }),
  ];
  $("comparebody").replaceChildren(...rows.map(([label, ...cells]) => {
    const row = document.createElement("tr");
    const header = element("th", label);
    header.scope = "row";
    row.append(header, ...cells.map(cell => element("td", cell)));
    return row;
  }));
}

function renderGuidance() {
  const activities = new Set(activityInputs.filter(input => input.checked).map(input => input.value));
  if (valueOf($("assembly")) > 0) activities.add("assembly");
  if (valueOf($("paint")) > 0) activities.add("paint");
  const links = [...activities].flatMap(id => topics[id] ?? []);
  $("guidance").replaceChildren(...links.map(([id, title]) => {
    const link = element("a", title);
    link.href = "../../#" + id;
    const item = document.createElement("li");
    item.append(link);
    return item;
  }));
  $("drill-note").hidden = !activities.has("drill");
  $("guidance-empty").hidden = Boolean(links.length || activities.has("drill"));
}

function render() {
  const current = estimate();
  const { invalid, overflow, months, metrics } = current;
  for (const input of numericInputs) {
    if (invalid.has(input.id)) {
      input.setAttribute("aria-invalid", "true");
      input.setAttribute("aria-errormessage", "errors");
    } else {
      input.removeAttribute("aria-invalid");
      input.removeAttribute("aria-errormessage");
    }
  }

  const messages = [];
  if (invalid.has("months")) messages.push("Enter a positive whole-month horizon.");
  if (invalid.has("people")) messages.push("Enter a positive whole number of people to split the shared cost.");
  if ([...invalid].some(id => id !== "months" && id !== "people")) {
    messages.push("Correct the marked cost or time fields. Enter nonnegative finite numbers or leave them blank.");
  }
  if (overflow) messages.push("The totals are too large to calculate. Use smaller values.");
  $("errors").textContent = messages.join(" ");
  $("errors").hidden = !messages.length;
  $("save").disabled = !metrics || !(months > 0);
  $("copy").disabled = !metrics || Boolean(invalid.size);
  showMetrics($("totals"), totalRows, metrics);
  showMetrics($("breakdown"), breakdownRows, metrics);
  renderComparison(current);
  renderGuidance();
}

function applyInputs(values) {
  form.reset();
  for (const [id, value] of Object.entries(values)) $(id).value = value;
  $("shared-inputs").open = Boolean(values.shared);
  $("coverage").checked = false;
  $("copy-fallback").hidden = true;
  render();
}

form.addEventListener("submit", event => event.preventDefault());
form.addEventListener("input", () => {
  $("coverage").checked = false;
  $("copy-fallback").hidden = true;
  $("status").textContent = "";
  render();
});
for (const input of activityInputs) input.addEventListener("change", renderGuidance);
$("coverage").addEventListener("change", () => renderComparison(estimate()));
$("example").addEventListener("click", () => {
  applyInputs(example);
  $("status").textContent = "Illustrative assumptions loaded. Replace them with your own estimates.";
});
$("reset").addEventListener("click", () => {
  for (const input of activityInputs) input.checked = false;
  applyInputs({});
  $("status").textContent = saved ? "Inputs cleared. Comparison A is still available." : "Inputs cleared.";
});
$("save").addEventListener("click", () => {
  const current = estimate();
  if (!current.metrics || !(current.months > 0)) return;
  saved = current;
  $("coverage").checked = false;
  $("status").textContent = "Comparison A saved in this page. Edit the inputs to compare.";
  render();
});
$("cleara").addEventListener("click", () => {
  saved = null;
  render();
  ($("save").disabled ? $("months") : $("save")).focus();
  $("status").textContent = "Comparison cleared.";
});
$("copy").addEventListener("click", async () => {
  const current = estimate();
  if (!current.metrics || current.invalid.size) return;
  const lines = [
    current.name,
    "Intended months: " + (current.months ?? "not entered"),
    ...[...totalRows, ...breakdownRows].map(([label, key, format]) => label + ": " + display(current.metrics[key], format)),
    "Planning estimate based on your entries.",
  ];
  const text = lines.join("\n");
  try {
    await navigator.clipboard.writeText(text);
    $("copy-fallback").hidden = true;
    $("status").textContent = "Estimate copied.";
  } catch {
    $("copy-text").value = text;
    $("copy-fallback").hidden = false;
    $("copy-text").focus();
    $("copy-text").select();
    $("status").textContent = "Clipboard unavailable. Copy the selected estimate text.";
  }
});

const params = new URLSearchParams(location.search);
const team = params.get("team")?.trim().slice(0, 80);
if (team) {
  const horizon = params.get("horizon");
  let context = "Enter your own intended period, costs and hours.";
  if (horizon === "0") {
    context = "Expected outgoing in the 8 December 2026 snapshot. Enter your own intended period.";
  } else if (["12", "24", "36", "48"].includes(horizon)) {
    context = "About " + horizon + " months of projected Classified eligibility at Armageddon launch, per the 8 December 2026 snapshot. Confirm your own intended period.";
  }
  $("scenario").value = team;
  $("teamcontext").textContent = "Kill Team scenario · " + team + ". " + context;
  $("teamcontext").hidden = false;
}
render();
$("calculator").hidden = false;
$("input-actions").hidden = false;
