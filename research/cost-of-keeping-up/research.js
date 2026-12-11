const $ = id => document.getElementById(id);
const escape = value => String(value ?? "").replace(/[&<>"']/g, char => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[char]);
const format = (value, digits = 1) => value == null ? "—" : value.toFixed(digits);
const total = (records, key) => records.reduce((sum, record) => sum + (record[key] ?? 0), 0);
const percent = (part, whole) => whole ? format(100 * part / whole) + "%" : "—";
const byName = (a, b) => a.name.localeCompare(b.name);
const calculator = new URL("../../tools/modelling-burden/", import.meta.url).href;

function sourceLink(label, url) {
  const link = document.createElement("a");
  link.textContent = label;
  if (new URL(url).protocol !== "https:") return link;
  link.href = url;
  link.referrerPolicy = "no-referrer";
  link.target = "_blank";
  link.rel = "noopener";
  return link;
}

function listSources(container, links) {
  for (const [label, url] of links) {
    const item = document.createElement("li");
    item.append(sourceLink(label, url));
    container.append(item);
  }
}

function tableRow(cells, header = null) {
  const headings = header === null ? "" : '<th scope="row">' + escape(header) + "</th>";
  return "<tr>" + headings + cells.map(cell => "<td>" + cell + "</td>").join("") + "</tr>";
}

function downloadCsv(rows, filename) {
  const csv = rows.map(row => row.map(value => '"' + String(value ?? "").replaceAll('"', '""') + '"').join(","))
    .join("\r\n");
  const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function explorer(snapshot) {
  const { buildTiers, armageddon, worlds, q3 } = snapshot;
  const teams = Object.entries(snapshot.teams).map(([id, team]) => {
    const outlook = armageddon.records[id];
    const historical = worlds.records[id];
    const q3Tier = q3.overallTiers[id] ?? null;
    return {
      ...team, id, outlook, historical, q3Tier,
      horizon: armageddon.cohorts[outlook.cohort],
      conversion: historical ? historical.bracket / historical.entrants : null,
    };
  });
  const byId = new Map(teams.map(team => [team.id, team]));
  const worldsTeams = teams.filter(team => team.historical);
  const entrants = total(Object.values(worlds.records), "entrants");
  const qualifiers = total(Object.values(worlds.records), "bracket");
  const cohortNames = Object.keys(armageddon.cohorts);
  const resultSort = {
    wr: team => team.historical.winPercent,
    n: team => team.historical.entrants,
    conv: team => team.conversion,
    qscore: team => "DCBAS".indexOf(team.q3Tier),
  };

  function tierTag(tier) {
    return '<span class="tag" style="--tier-color:' + escape(buildTiers[tier].color) + '">' + escape(tier) + "</span>";
  }

  function teamButton(team, style = "") {
    return '<button type="button" class="' + style + '" data-team="' + escape(team.id) + '">' + escape(team.name) + "</button>";
  }

  function showView(id, focus = true) {
    for (const panel of document.querySelectorAll(".research-panel")) panel.hidden = panel.id !== id;
    for (const button of $("research").querySelectorAll("button")) {
      button.setAttribute("aria-pressed", String(button.dataset.nav === id));
    }
    if (focus) $(id + "-title").focus();
  }

  function filtered() {
    const query = $("search").value.trim().toLowerCase();
    const scope = $("scope").value;
    const family = $("family").value;
    return teams.filter(team =>
      team.name.toLowerCase().includes(query) &&
      (scope === "all" || (scope === "worlds" && team.historical) ||
        (scope === "active" && team.horizon > 0) || (scope === "out" && team.horizon === 0)) &&
      (family === "all" || team.family === family)
    ).sort(byName);
  }

  function renderTiers() {
    const matches = filtered();
    $("count").textContent = matches.length + " of " + teams.length + " teams";
    $("tierlist").innerHTML = Object.entries(buildTiers).map(([tier, { color, title }]) => {
      const items = matches.filter(team => team.buildTier === tier);
      if (!items.length) return "";
      return '<section class="tier"><h3 style="--tier-color:' + escape(color) + '">' +
        escape(tier + " · " + title + " (" + items.length + ")") +
        '</h3><div class="tierbody">' + items.map(team => teamButton(team, "team")).join("") + "</div></section>";
    }).join("") || "<p>No matching teams. Try resetting filters.</p>";
  }

  function renderResults() {
    const query = $("rq").value.trim().toLowerCase();
    const sort = $("rs").value;
    const rows = worldsTeams.filter(team => team.name.toLowerCase().includes(query));
    if (sort === "name") rows.sort(byName);
    else if (sort === "t") rows.sort((a, b) => "SABCD".indexOf(a.buildTier) - "SABCD".indexOf(b.buildTier) || byName(a, b));
    else rows.sort((a, b) => resultSort[sort](b) - resultSort[sort](a) || byName(a, b));
    $("resultsbody").innerHTML = rows.map(team => {
      const { winPercent, entrants, bracket, placement } = team.historical;
      return tableRow([
        teamButton(team),
        tierTag(team.buildTier), escape(team.q3Tier), format(winPercent) + "%",
        entrants, bracket, percent(bracket, entrants), placement ?? "—",
      ]);
    }).join("") || '<tr><td colspan="8">No matching teams.</td></tr>';
    return rows;
  }

  function showProfile(id) {
    const team = byId.get(id);
    if (!team) return;
    const { name, evidence, outlook, historical, horizon } = team;
    const projected = horizon ? "About " + horizon + " months projected eligibility" : "Expected outgoing";
    const scenario = new URLSearchParams({ team: name, horizon: String(horizon) });
    $("detailbody").innerHTML = `
      <p class="eyebrow">Historical v0.6 team profile · ${escape(evidence.confidence)} confidence</p>
      <h2 id="detailtitle">${escape(name)}</h2>
      <p>${tierTag(team.buildTier)} <strong>${escape(buildTiers[team.buildTier].title)}</strong></p>
      <p>${escape(team.rationale)}</p>
      <h3>Historical competitive context</h3>
      <dl class="metrics">
        <div><dt>Q3 overall tier</dt><dd>${escape(team.q3Tier ?? "—")}</dd></div>
        <div><dt>Worlds win rate</dt><dd>${historical ? format(historical.winPercent) + "%" : "—"}</dd></div>
        <div><dt>Worlds bracket / entrants</dt><dd>${historical ? historical.bracket + "/" + historical.entrants : "—"}</dd></div>
      </dl>
      ${historical?.placement ? "<p>Worlds placement: #" + historical.placement + "</p>" : ""}
      ${historical ? "" : "<p>No Worlds record in this snapshot.</p>"}
      <h3>Projected access and dated availability</h3>
      <p>${escape(outlook.cohort)} · ${projected} at Armageddon launch, per the 8 December 2026 pre-release snapshot.</p>
      <p>${escape(outlook.acquisitionObservation)}</p>
      <p><a href="${calculator}?${escape(scenario)}">Estimate your build for ${escape(name)}</a></p>
      <details>
        <summary>Evidence and limitations</summary>
        <p>${escape(evidence.origin)}. No measured modelling time or injury risk.</p>
        <ul id="team-sources" class="links" ${evidence.sources.length ? "" : "hidden"}></ul>
        ${evidence.sources.length ? "" : "<p>No team-specific link recorded. See the general source ledger.</p>"}
      </details>`;
    listSources($("team-sources"), evidence.sources.map((url, index) =>
      ["Team evidence " + (index + 1) + " · " + new URL(url).hostname, url]));
    $("detail").showModal();
  }

  function exportTeams(records, filename) {
    const headers = ["team", "build_tier", "confidence", "rationale", "evidence_urls", "family",
      "q3_overall_tier", "worlds_entrants", "worlds_win_pct", "worlds_bracket", "worlds_conversion_pct",
      "win_differential_pp", "bracket_index", "worlds_top9_rank", "cohort", "projected_months",
      "acquisition_observation", "snapshot_date", "team_id"];
    const rows = records.map(team => {
      const { name, buildTier, family, evidence, rationale, q3Tier, horizon, outlook, historical, conversion, id } = team;
      return [
        name, buildTier, evidence.confidence, rationale, evidence.sources.join(" | "), family, q3Tier,
        historical?.entrants, historical?.winPercent, historical?.bracket,
        historical && format(100 * conversion, 2), historical && format(historical.winPercent - 50),
        historical && format(conversion / (qualifiers / entrants), 3), historical?.placement,
        outlook.cohort, horizon, outlook.acquisitionObservation, snapshot.date, id,
      ];
    });
    downloadCsv([headers, ...rows], filename);
  }

  $("entrants").textContent = entrants;
  $("represented").textContent = worldsTeams.length;
  $("qualifiers").textContent = qualifiers;
  $("eligible").textContent = teams.filter(team => team.horizon > 0).length;
  $("outgoing").textContent = teams.filter(team => team.horizon === 0).length;
  $("announced").textContent = teams.filter(team => team.outlook.cohort === "Armageddon").length;
  $("qsummary").innerHTML = ["S", "A", "B", "C", "D"].map(tier => {
    const records = worldsTeams.filter(team => team.q3Tier === tier).map(team => team.historical);
    if (!records.length) return "";
    const count = total(records, "entrants");
    const bracket = total(records, "bracket");
    return tableRow([records.length, count, format(total(records, "winPercent") / records.length) + "%",
      bracket, percent(bracket, count)], tier);
  }).join("");
  $("familysummary").replaceChildren(...["Loyalist Astartes", "Heretic Astartes", "Other"].map(family => {
    const members = worldsTeams.filter(team => team.family === family);
    const constrained = members.filter(team => "CD".includes(team.buildTier)).length;
    const row = document.createElement("p");
    row.textContent = family + ": " + constrained + "/" + members.length + " (" + percent(constrained, members.length) + ") in C–D";
    return row;
  }));
  $("cohorts").innerHTML = cohortNames.map(cohort => {
    const members = teams.filter(team => team.outlook.cohort === cohort);
    const records = members.flatMap(team => team.historical ? [team.historical] : []);
    const horizon = armageddon.cohorts[cohort];
    return tableRow([members.length, total(records, "entrants"), total(records, "bracket"),
      horizon ? "~" + horizon + " months" : "Expected outgoing"], cohort);
  }).join("");
  $("rubric").innerHTML = Object.entries(buildTiers).map(([tier, values]) =>
    tableRow([tierTag(tier), escape(values.rule)])).join("");
  listSources($("sources"), Object.entries(snapshot.sources));

  document.addEventListener("click", event => {
    const button = event.target.closest("button[data-nav], button[data-team]");
    if (button?.dataset.nav) showView(button.dataset.nav);
    if (button?.dataset.team) showProfile(button.dataset.team);
  });
  $("close").addEventListener("click", () => $("detail").close());
  $("search").addEventListener("input", renderTiers);
  $("scope").addEventListener("change", renderTiers);
  $("family").addEventListener("change", renderTiers);
  $("rq").addEventListener("input", renderResults);
  $("rs").addEventListener("change", renderResults);
  function resetFilters(scope) {
    $("search").value = "";
    $("scope").value = scope;
    $("family").value = "all";
    renderTiers();
  }
  $("reset").addEventListener("click", () => resetFilters("all"));
  $("seasonlist").addEventListener("click", () => {
    resetFilters("active");
    showView("tiers");
  });
  $("export").addEventListener("click", () => exportTeams(filtered(), "kill_team_build_tiers_v0.6.csv"));
  $("rexport").addEventListener("click", () => exportTeams(renderResults(), "kill_team_worlds_results_v0.6.csv"));
  $("sexport").addEventListener("click", () => exportTeams(teams, "kill_team_armageddon_outlook_v0.6.csv"));
  renderTiers();
  renderResults();
  $("research").hidden = false;
  showView("tiers", false);
}

try {
  const response = await fetch(new URL("./snapshot-v0.6.json", import.meta.url));
  if (!response.ok) throw new Error("Research data unavailable");
  explorer(await response.json());
} catch {
  $("research-error").hidden = false;
}
