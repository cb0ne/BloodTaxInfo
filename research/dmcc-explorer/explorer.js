"use strict";

const data = JSON.parse(document.querySelector("#dmcc-data").textContent);
const presentation = JSON.parse(document.querySelector("#presentation-data").textContent);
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
      : `Tier ${tier} · Provisional ${team.audit.audit_evidence_status === "conditional_point" ? "conditional point" : "documented point"} from the original audit.`;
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
  const audit = team.audit;
  const reconciled = audit.reconciliation_note && audit.audit_evidence_status !== "documented_point";
  details.append(node("p", reconciled ? audit.reconciliation_note : audit.team_rationale_and_uncertainty));
  if (reconciled && audit.team_rationale_and_uncertainty) {
    const original = node("details");
    original.append(
      node("summary", "Original audit notes before reconciliation"),
      node("p", team.audit.team_rationale_and_uncertainty),
    );
    details.append(original);
  }
  if (overlay.elements.enabled.checked) {
    const observation = overlayObservation(team, overlaySelection());
    details.append(node("h3", "PPO overlay"), node("p", observation.detail));
  }
  const photo = presentation.photos[team.id];
  if (photo) {
    const credit = node("p", `Team photograph by ${photo.credit} · ${photo.rights}. `, "photo-credit");
    if (photo.source) credit.append(link("Photo source", photo.source));
    details.append(credit);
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
const silhouettes = {
  battleclade: "machine", canoptek: "machine", xv26_stealth_suit: "machine",
  angel_of_death: "armour", deathwatch: "armour", plague_marine: "armour",
  nemesis_claw: "armour", wolf_scout: "armour", murderwing: "armour", wrecka_krew: "armour",
  ravener: "creature", vespid_stingwing: "creature", exodite: "creature",
  mandrake: "creature", goremonger: "creature",
};
function tilePortrait(team, initials) {
  const portrait = node("span", undefined, "tile-portrait");
  portrait.dataset.shape = silhouettes[team.id] ?? "operative";
  portrait.style.setProperty("--hue", (team.ppoTeamId * 137.5) % 360);
  portrait.append(node("span", monograms[team.id] ?? initials, "portrait-code"));
  const photo = presentation.photos[team.id];
  if (photo) {
    const image = node("img");
    image.src = photo.image;
    image.alt = photo.alt;
    portrait.append(image);
  } else {
    portrait.setAttribute("aria-hidden", "true");
  }
  return portrait;
}

const overlay = document.querySelector("#overlay");
const tilesByTeam = new Map();
const history = new Map(presentation.ppo.rows.map(row => [
  [row.specification, row.slate, row.ppo_team_id].join("/"), row,
]));
const percent = new Intl.NumberFormat("en", {
  style: "percent", maximumFractionDigits: 2,
});
const rateNames = {
  ppo_pick_rate: "Pick rate", raw_win_rate: "Raw win rate", placing_rate: "Placing rate",
};

function overlaySelection() {
  return Object.fromEntries(new FormData(overlay));
}

function overlayObservation(team, { screen, slate, measure, rate }) {
  const row = history.get([screen, slate, team.ppoTeamId].join("/"));
  const broad = history.get(["broad", slate, team.ppoTeamId].join("/"));
  const attribution = (row ?? broad)?.[measure + "_historical_attribution"];
  const prefix = `${rateNames[rate]} · Q${slate.at(-1)} 2026 · GT+ Classified. `;
  if (attribution === "material_incompatibility") {
    return { label: "Incompatible", detail: prefix + "The audit identified a historical material incompatibility." };
  }
  if (attribution === "unresolved_conflict") {
    return { label: "Unresolved", detail: prefix + "Historical attribution remains unresolved for this measure." };
  }
  if (!row?.[measure]) {
    return { label: "Unavailable", detail: prefix + "The selected screen has no included DMCC point for this measure." };
  }
  if (!row[rate]) {
    return { label: "Unavailable", detail: prefix + "The selected PPO rate is missing." };
  }
  const label = percent.format(Number(row[rate]));
  const origin = attribution.replaceAll("_", " ");
  return {
    label,
    available: true,
    detail: prefix + `${label}. Historical attribution: ${origin}. PPO recorded ${row.games} games and ${row.picks} picks, with ${row.ppo_entry_denominator} player entries across the original cohort.`,
  };
}

function updateOverlay() {
  const enabled = overlay.elements.enabled.checked;
  document.querySelector("#overlay-options").hidden = !enabled;
  const selection = overlaySelection();
  let count = 0;
  for (const team of data.teams) {
    const badge = tilesByTeam.get(team.id);
    badge.hidden = !enabled;
    if (!enabled) continue;
    const observation = overlayObservation(team, selection);
    badge.textContent = observation.label;
    badge.title = observation.detail;
    badge.setAttribute("aria-label", observation.detail);
    badge.classList.toggle("available", Boolean(observation.available));
    if (observation.available) count += 1;
  }
  document.querySelector("#overlay-status").textContent = enabled
    ? `${count} of ${data.teams.length} teams have an included rate for this measure and screen.` : "";
}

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
    const portrait = tilePortrait(team, initials);
    const rate = node("span", undefined, "tile-rate");
    tilesByTeam.set(team.id, rate);
    const label = node("span", team.name, "tile-name");
    if (isBound(team)) {
      label.append(node("sup", "†"));
      label.append(node("span", ", conditional D-tier bound", "visually-hidden"));
      label.querySelector("sup").setAttribute("aria-hidden", "true");
    }
    button.append(portrait, label, rate);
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

overlay.addEventListener("submit", event => event.preventDefault());
overlay.addEventListener("change", updateOverlay);
updateOverlay();
document.querySelector("#ppo-results").href = presentation.ppo.results;
document.querySelector("#ppo-screened").href = presentation.ppo.screened;
