"use strict";

const data = JSON.parse(document.querySelector("#dmcc-data").textContent);
const units = { retail: "Retail products", models: "Physical models" };
const evidence = {
  documented_point: ["Documented point", "The original audit reports a point supported by documented evidence in the audit scope."],
  conditional_point: ["Conditional point", "The original audit reports a point that depends on product, rules or assembly assumptions."],
  conditional_lower_bound: ["Conditional lower bound", "A floor applies within the stated scope. The team profile describes the assumptions behind the floor."],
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
  const target = new URL(url, location.href);
  if (target.protocol === "https:") element.href = target.href;
  return element;
}

function hasUnresolved(measure) {
  return measure.value === null && measure.lowerBound === null && measure.upperBound === null;
}

function fillMeasurement(cell, measure, phase, scale) {
  let text = "Unresolved";
  if (measure.value !== null) text = measure.value.toLocaleString("en");
  else if (measure.lowerBound !== null && measure.upperBound !== null) {
    text = `${measure.lowerBound}–${measure.upperBound}`;
  } else if (measure.lowerBound !== null) text = `≥${measure.lowerBound}`;
  else if (measure.upperBound !== null) text = `≤${measure.upperBound}`;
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
  const tier = placement(team);
  if (tier) {
    const caption = isBound(team)
      ? "Provisional D placement · Conditional bound under the audit acquisition assumptions. Exact product requirements remain unresolved."
      : `Tier ${tier} · Provisional placement from the original audit.`;
    details.append(node("p", caption, "profile-tier"));
  }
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
  details.append(node("p", team.audit.team_rationale_and_uncertainty));
  if (team.audit.reconciliation_note) {
    const qualifications = node("details");
    qualifications.open = isBound(team);
    qualifications.append(node("summary", "Audit qualifications"), node("p", team.audit.reconciliation_note));
    details.append(qualifications);
  }
  details.append(node("h3", "Team sources"));
  const sources = node("ul");
  const entries = [
    ["Team selection rules", team.sources.rules],
    ["Product or assembly evidence", team.sources.productOrBuild],
    ...team.sources.additional.map(url => [new URL(url).hostname, url]),
  ];
  for (const [title, url] of entries) {
    if (!url) continue;
    const item = node("li");
    item.append(link(title, url));
    sources.append(item);
  }
  details.append(sources, node("h3", "Eligibility context"));
  const timing = team.eligibility.status === "effective_event_period_unconfirmed"
    ? "The effective event period is unconfirmed."
    : "Application at individual events was unverified.";
  const eligibility = node("p", `Listed in the December Classified companion · ${team.observationDate}. ${timing} `);
  eligibility.append(link("Tournament companion", team.eligibility.source));
  details.append(eligibility);
  if (team.audit.competitive_context) details.append(node("p", team.audit.competitive_context));
  dialog.showModal();
  dialog.scrollTop = 0;
}

const guide = document.querySelector("#evidence-guide");
for (const [title, definition] of Object.values(evidence)) {
  guide.append(node("dt", title), node("dd", definition));
}
for (const [title, key] of [
  ["Retrospective reference and team crosswalk", "reference"],
  ["Distinct coverage method", "method"], ["Final retrospective research notes", "findings"],
]) {
  const item = node("li");
  item.append(link(title, data.provenance[key]));
  document.querySelector("#source-list").append(item);
}
document.querySelector("#revision").textContent =
  `Source: ${data.provenance.auditFile} · ${data.teams.length} Classified candidates from ${data.provenance.auditRowCount} audit rows.`;

form.addEventListener("submit", event => event.preventDefault());
form.addEventListener("input", event => {
  if (event.target.name === "unit") updateStatuses(form.elements.unit.value);
  render();
});
updateStatuses(form.elements.unit.value);
render();

const tierDescriptions = {
  S: "No extra products or models",
  A: "Extra models, no extra products",
  B: "One extra retail product",
  C: "Two extra retail products",
  D: "Three or more extra retail products",
};
function isBound(team) {
  return team.audit.tier_bound === "D_if_bound_holds";
}

function placement(team) {
  return isBound(team) ? "D" : team.audit.provisional_tier;
}

const monograms = {
  battleclade: "BC", chaos_cult: "CH", deathwatch: "DW", goremonger: "GM",
  mandrake: "MD", murderwing: "MW", ratling: "RT", ravener: "RV",
  sanctifier: "SF", scout_squad: "SC", spectre_squad: "SP", xv26_stealth_suit: "XV",
};
const board = document.querySelector("#tier-board");
const orderedTeams = [...data.teams].sort((a, b) => collator.compare(a.name, b.name));
for (const [tier, description] of Object.entries(tierDescriptions)) {
  const row = node("section", undefined, "tier-row");
  row.dataset.tier = tier;
  const title = node("h3", tier, "tier-letter");
  title.id = `tier-${tier}`;
  title.setAttribute("aria-label", `Tier ${tier}: ${description}`);
  row.setAttribute("aria-labelledby", title.id);
  const body = node("div", undefined, "tier-body");
  body.append(node("p", description, "tier-description"));
  const tiles = node("ul", undefined, "tiles");
  for (const team of orderedTeams.filter(team => placement(team) === tier)) {
    const item = node("li");
    const button = node("button", undefined, "team-tile");
    button.type = "button";
    button.setAttribute("aria-haspopup", "dialog");
    const initials = team.name.split(" ").filter(word => word !== "of").map(word => word[0]).join("").slice(0, 3);
    const badge = node("span", monograms[team.id] ?? initials, "team-monogram");
    badge.setAttribute("aria-hidden", "true");
    badge.style.setProperty("--hue", (team.ppoTeamId * 137.5) % 360);
    const label = node("span", team.name, "tile-name");
    if (isBound(team)) {
      label.append(node("sup", "†"));
      button.setAttribute("aria-label", `${team.name}, conditional D-tier bound`);
    }
    button.append(badge, label);
    button.addEventListener("click", () => showTeam(team));
    item.append(button);
    tiles.append(item);
  }
  body.append(tiles);
  row.append(title, body);
  board.append(row);
}

const baselineCards = document.querySelector("#baseline-cards");
for (const [unit, title] of Object.entries(units)) {
  const points = orderedTeams.map(team => team.measurements[unit].baseline.value).filter(value => value !== null);
  const card = node("article", undefined, "baseline-card");
  card.append(
    node("h3", title),
    node("p", `${Math.min(...points)}–${Math.max(...points)}`, "baseline-range"),
    node("p", `Range across ${points.length} reported baseline points, including conditional estimates.`),
  );
  baselineCards.append(card);
}
document.querySelector("#open-table").addEventListener("click", () => {
  document.querySelector("#comparison").open = true;
});
document.querySelector("#ppo-findings").href = data.provenance.findings;
