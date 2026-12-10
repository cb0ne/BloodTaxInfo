"use strict";

const data = JSON.parse(document.querySelector("#dmcc-data").textContent);
const units = { retail: "Retail products", models: "Physical models" };
const evidence = {
  documented_point: ["Documented point", "The released reference reports a point supported by documented evidence in the audit scope."],
  conditional_point: ["Conditional point", "The released reference reports a point that depends on product, rules or assembly assumptions."],
  conditional_lower_bound: ["Conditional lower bound", "A floor applies within the stated scope. The reference may withhold its numerical value."],
  unresolved: ["Unresolved", "The source does not supply a usable estimate or a numerical bound."],
};
const phases = { baseline: "Baseline", additional: "Additional", coverage: "Coverage total" };
const form = document.querySelector("#controls");
const statusSelect = form.elements.status;
const rows = document.querySelector("#rows");
const dialog = document.querySelector("#team-detail");
const details = document.querySelector("#detail-content");
const collator = new Intl.Collator("en", { sensitivity: "base" });
const scales = Object.fromEntries(Object.keys(units).map(unit => [
  unit, Math.max(1, ...data.teams.flatMap(team =>
    Object.values(team.measurements[unit]).map(measure => measure.value ?? 0)
  )),
]));

function node(tag, content, className) {
  const element = document.createElement(tag);
  if (content !== undefined) element.textContent = content;
  if (className) element.className = className;
  return element;
}

function link(title, url) {
  const element = node("a", title);
  element.href = url;
  return element;
}

function hasUnresolved(measure) {
  return measure.value === null && measure.lowerBound === undefined;
}

function fillMeasurement(cell, measure, phase, scale) {
  let text = "Unresolved";
  if (measure.value !== null) text = measure.value.toLocaleString("en");
  else if (measure.lowerBound !== undefined) text = `≥${measure.lowerBound}`;
  cell.append(node("span", text, measure.value === null ? "number uncertain" : "number"));
  const label = evidence[measure.status][0];
  const scope = measure.scope ? ` · ${measure.scope.toLowerCase()}` : "";
  cell.append(node("span", label + scope, `evidence ${measure.status}`));
  if (hasUnresolved(measure) && measure.status === "conditional_lower_bound") {
    cell.append(node("span", "Bound value unavailable", "missing-note"));
  }
  if (scale && measure.value !== null && phase !== "coverage") {
    const track = node("span", undefined, "track");
    const bar = node("span", undefined, phase === "baseline" ? "base" : "extra");
    bar.style.width = `${(100 * measure.value) / scale}%`;
    track.setAttribute("aria-hidden", "true");
    track.append(bar);
    cell.append(track);
  }
}

function updateStatuses(unit) {
  const previous = statusSelect.value;
  const measures = data.teams.flatMap(team => Object.values(team.measurements[unit]));
  const available = new Set(measures.map(measure => measure.status));
  if (measures.some(hasUnresolved)) available.add("unresolved");
  statusSelect.replaceChildren(new Option("All evidence", ""));
  for (const [key, [label]] of Object.entries(evidence)) {
    if (available.has(key)) statusSelect.add(new Option(label, key));
  }
  statusSelect.value = available.has(previous) ? previous : "";
}

function order(unit, sort, a, b) {
  const names = collator.compare(a.name, b.name);
  if (sort === "name") return names;
  const [phase, direction] = sort.split("-");
  const first = a.measurements[unit][phase].value;
  const second = b.measurements[unit][phase].value;
  if (first === null && second === null) return names;
  if (first === null) return 1;
  if (second === null) return -1;
  return (direction === "desc" ? second - first : first - second) || names;
}

function render() {
  const { unit, sort, status, team: query } = Object.fromEntries(new FormData(form));
  const visible = data.teams.filter(team => {
    if (!team.name.toLowerCase().includes(query.trim().toLowerCase())) return false;
    const measures = Object.values(team.measurements[unit]);
    return !status || measures.some(measure =>
      status === "unresolved" ? hasUnresolved(measure) : measure.status === status
    );
  }).sort((a, b) => order(unit, sort, a, b));

  document.querySelector("#results").textContent = `${visible.length} of ${data.teams.length} teams · ${units[unit]}`;
  document.querySelector("#table-caption").textContent = `${units[unit]} by team, with measurement-specific evidence`;
  rows.replaceChildren();
  for (const team of visible) {
    const row = node("tr");
    const header = node("th");
    header.scope = "row";
    const button = node("button", team.name, "team-button");
    button.type = "button";
    button.setAttribute("aria-haspopup", "dialog");
    button.addEventListener("click", () => showTeam(team));
    header.append(button);
    row.append(header);
    for (const phase of Object.keys(phases)) {
      const cell = node("td");
      fillMeasurement(cell, team.measurements[unit][phase], phase, scales[unit]);
      row.append(cell);
    }
    rows.append(row);
  }
  if (!visible.length) {
    const row = node("tr");
    const cell = node("td", "No teams match. Try another name or evidence status.", "empty");
    cell.colSpan = 4;
    row.append(cell);
    rows.append(row);
  }
}

function showTeam(team) {
  const title = node("h2", team.name);
  title.id = "detail-name";
  details.replaceChildren(title);
  const table = node("table", undefined, "detail-table");
  table.append(node("caption", "Baseline and coverage by unit", "visually-hidden"));
  const header = table.createTHead().insertRow();
  for (const label of ["Measure", ...Object.values(units)]) {
    const cell = node("th", label);
    cell.scope = "col";
    header.append(cell);
  }
  const body = table.createTBody();
  for (const [phase, label] of Object.entries(phases)) {
    const row = body.insertRow();
    const name = node("th", label);
    name.scope = "row";
    row.append(name);
    for (const unit of Object.keys(units)) {
      fillMeasurement(row.insertCell(), team.measurements[unit][phase], phase);
    }
  }
  details.append(table, node("h3", "Product and assembly constraints"));
  if (team.constraint) {
    details.append(node("p", team.constraint.text), link("Constraint evidence", team.constraint.source));
  } else {
    details.append(node("p", "The selection rules define the legal inventory. The linked product or build source shows the kit contents and available build choices. The released comparison tables provide the counts and evidence labels."));
  }
  details.append(node("h3", "Team sources"));
  const sources = node("ul");
  for (const [title, url] of [
    ["Team selection rules", team.sources.rules],
    ["Product or assembly evidence", team.sources.productOrBuild],
    ["Audit reference and counts", data.provenance.reference],
    ["Measurement evidence labels", data.provenance.evidence],
  ]) {
    const item = node("li");
    item.append(link(title, url));
    sources.append(item);
  }
  details.append(sources, node("h3", "Eligibility context"));
  const eligibility = node("p", `${team.eligibility.label} · ${team.observationDate}. `);
  eligibility.append(link("Tournament companion", team.eligibility.source));
  details.append(eligibility);
  dialog.showModal();
  dialog.scrollTop = 0;
}

const guide = document.querySelector("#evidence-guide");
for (const [title, definition] of Object.values(evidence)) {
  guide.append(node("dt", title), node("dd", definition));
}
for (const [title, key] of [
  ["DMCC audit reference", "reference"], ["Measurement evidence labels", "evidence"],
  ["Distinct coverage method", "method"], ["Final retrospective research notes", "findings"],
]) {
  const item = node("li");
  item.append(link(title, data.provenance[key]));
  document.querySelector("#source-list").append(item);
}
document.querySelector("#revision").textContent =
  `Dataset ${data.datasetVersion} · Research commit ${data.provenance.commit.slice(0, 12)}`;

form.addEventListener("submit", event => event.preventDefault());
form.addEventListener("input", event => {
  if (event.target.name === "unit") updateStatuses(form.elements.unit.value);
  render();
});
updateStatuses(form.elements.unit.value);
render();
