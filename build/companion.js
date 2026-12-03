const main = document.querySelector("#main");
const storageKey = "bloodtax.build-companion.v1";
const savedViews = new Set(["prepare", "build", "reflect", "takeaway"]);

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function button(label, action, primary = false) {
  const node = element("button", label, primary ? "primary" : undefined);
  node.type = "button";
  node.addEventListener("click", action);
  return node;
}

function referenceLink({ label, url }) {
  const link = element("a", label);
  const destination = new URL(url);
  const atlasLink = destination.origin === "https://bloodtax.info" && destination.pathname === "/";
  link.href = atlasLink ? "../" + destination.hash : destination.href;
  if (!atlasLink) link.referrerPolicy = "no-referrer";
  return link;
}

function linkList(links) {
  const list = element("ul", undefined, "links");
  for (const { label, url } of links) {
    const link = referenceLink({ label, url });
    const item = element("li");
    item.append(link);
    list.append(item);
  }
  return list;
}

function isHttpsUrl(value) {
  if (typeof value !== "string") return false;
  try {
    const url = new URL(value);
    return url.protocol === "https:" && !url.username && !url.password;
  } catch {
    return false;
  }
}

function hasText(record, fields) {
  return record && fields.every(field => typeof record[field] === "string" && record[field].trim());
}

function hasLabels(ids, labels, pattern) {
  return Array.isArray(ids) && ids.length > 0 &&
    ids.every(id => typeof id === "string" && pattern.test(id) &&
      Object.hasOwn(labels, id) && typeof labels[id] === "string" && labels[id].trim());
}

function canRender(content) {
  if (content?.schemaVersion !== "1.3.0" || !Array.isArray(content.missions) ||
      !content.missions.length || !content.sources || !content.activityLabels ||
      !content.activityContexts || !content.hazardLabels || !content.controlLabels) return false;
  const { missions, activityLabels, activityContexts, hazardLabels, controlLabels, sources } = content;
  const validMissions = missions.every(mission =>
    typeof mission?.id === "string" && /^M[0-9]{2,}$/.test(mission.id) &&
    hasLabels([mission.jha?.activityId], activityLabels, /^A[0-9]{2}$/) &&
    hasText(activityContexts, [mission.jha.activityId]) &&
    hasLabels(mission.jha.hazardIds, hazardLabels, /^H[0-9]{2}$/) &&
    hasLabels(mission.debriefControlIds, controlLabels, /^C[0-9]{2}$/) &&
    Array.isArray(mission.jha.controlIds) &&
    mission.debriefControlIds.every(id => mission.jha.controlIds.includes(id)) &&
    hasText(mission, ["title", "label", "intro", "preparePrompt", "setupDecision", "safetyNote", "reflectPrompt", "takeaway", "evidenceNote"]) &&
    hasText(mission.prepareGuide, ["label", "url"]) &&
    Array.isArray(mission.jha.taskIds) && mission.jha.taskIds.some(id =>
      typeof id === "string" && id.startsWith(mission.jha.activityId + "-S") && /^A\d{2}-S\d{2}$/.test(id) &&
      mission.prepareGuide.url === "https://bloodtax.info/#" + id) &&
    ["inference", "context"].includes(mission.evidenceStatus) &&
    (mission.transitionPrompt === null || hasText(mission, ["transitionPrompt"])) &&
    Array.isArray(mission.responses) && mission.responses.length >= 2 && mission.responses.length <= 3 &&
    mission.responses.every(response => hasText(response, ["id", "label", "debrief"]) &&
      /^[a-z][a-z0-9-]*$/.test(response.id)) &&
    new Set(mission.responses.map(response => response.id)).size === mission.responses.length &&
    Array.isArray(mission.atlasLinks) && mission.atlasLinks.length > 0 &&
    mission.atlasLinks.every(link => hasText(link, ["id", "label"]) &&
      /^[AHT][0-9]{2}$/.test(link.id) && link.url === "https://bloodtax.info/#" + link.id) &&
    Array.isArray(mission.sourceIds) && mission.sourceIds.length > 0 &&
    mission.sourceIds.every(id => {
      if (typeof id !== "string" || !/^[EX][0-9]{2}$/.test(id)) return false;
      const source = sources[id];
      return hasText(source, ["title"]) && isHttpsUrl(source.url);
    })
  );
  return validMissions && new Set(missions.map(mission => mission.id)).size === missions.length;
}

function restore(byId) {
  try {
    const saved = JSON.parse(sessionStorage.getItem(storageKey));
    const mission = byId.get(saved?.missionId);
    if (mission && savedViews.has(saved.view)) {
      const response = saved.view === "takeaway"
        ? mission.responses.find(item => item.id === saved.responseId)
        : null;
      return { view: saved.view, missionId: mission.id, responseId: response?.id ?? null };
    }
  } catch {
    // An unreadable record has the same starting screen as an empty tab.
  }
  save({ view: "choose" });
  return { view: "choose", missionId: null, responseId: null };
}

function save({ view, missionId, responseId }) {
  try {
    if (savedViews.has(view)) {
      sessionStorage.setItem(storageKey, JSON.stringify({ view, missionId, responseId }));
    } else if (view !== "review") {
      sessionStorage.removeItem(storageKey);
    }
  } catch {
    // The current document works when storage is unavailable.
  }
}

function pixelArt(name, width, height) {
  const image = element("img", undefined, "pixel-art");
  image.src = "./" + name + ".png";
  image.alt = "";
  image.width = width;
  image.height = height;
  return image;
}

function debriefList(heading, ids, labels) {
  const section = element("section", undefined, "debrief-card");
  const list = element("ul");
  for (const id of ids) list.append(element("li", labels[id]));
  section.append(element("h2", heading), list);
  return section;
}

function companion({ missions, sources, activityLabels, activityContexts, hazardLabels, controlLabels }) {
  const byId = new Map(missions.map(mission => [mission.id, mission]));
  const groups = new Map();
  for (const mission of missions) {
    const id = mission.jha.activityId;
    if (!groups.has(id)) groups.set(id, []);
    groups.get(id).push(mission);
  }
  const activity = new URLSearchParams(location.search).get("activity");
  let activityFilter = groups.has(activity) ? activity : "";
  let state = restore(byId);
  if (activityFilter) {
    state = { view: "choose", missionId: null, responseId: null };
    save(state);
  }

  function go(view, missionId = state.missionId, responseId = null) {
    state = { view, missionId, responseId };
    if (activity) {
      const url = new URL(location.href);
      url.searchParams.delete("activity");
      if (url.href !== location.href) history.replaceState(history.state, "", url);
    }
    save(state);
    render(true);
  }

  const choose = () => go("choose", null);
  const finish = () => go("finish", null);
  const finishButton = () => button("Finish", finish);

  function choosePanel(panel) {
    const intro = element("div", undefined, "chooser-intro");
    intro.append(element("p", "Pick a mission that fits your task. Consider one question before you build, then reflect whenever you pause."),
      pixelArt("bench", 96, 56));
    panel.append(intro);
    const label = element("label", "What are you working on?");
    const filter = element("select");
    filter.id = "activity";
    label.htmlFor = filter.id;
    filter.add(new Option("All activities", ""));
    for (const id of groups.keys()) filter.add(new Option(activityLabels[id], id));

    const tasks = element("div", undefined, "tasks");
    for (const [id, matchingMissions] of groups) {
      const group = element("section", undefined, "task");
      group.dataset.activity = id;
      group.append(element("h2", activityLabels[id]));
      const list = element("ul", undefined, "choices");
      for (const mission of matchingMissions) {
        const item = element("li");
        item.append(button(mission.label, () => go("prepare", mission.id)),
          element("p", mission.title, "mission-title"));
        list.append(item);
      }
      group.append(list);
      tasks.append(group);
    }
    function applyFilter() {
      activityFilter = filter.value;
      for (const group of tasks.children) {
        group.hidden = activityFilter !== "" && group.dataset.activity !== activityFilter;
      }
    }
    filter.value = activityFilter;
    filter.addEventListener("change", applyFilter);
    applyFilter();
    const more = element("section", undefined, "references");
    more.append(element("h2", "More task guides in the Atlas"), linkList([
      { label: "Resin preparation and sanding", url: "https://bloodtax.info/#A06" },
      { label: "Airbrushing and aerosol priming", url: "https://bloodtax.info/#A05" },
    ]));
    panel.append(label, filter, tasks, more);
  }

  function render(moveFocus = false) {
    const mission = byId.get(state.missionId);
    const headings = {
      choose: ["", "Build Companion"],
      prepare: ["Prepare", mission?.label],
      build: ["Build", "Build at your own pace."],
      review: ["Build", "Review your prompt"],
      reflect: ["Reflect", mission?.label],
      takeaway: ["Takeaway", mission?.label],
      finish: ["", "Session complete."],
    };
    const [stage, title] = headings[state.view];
    const panel = element("section", undefined, "panel");
    const heading = element("h1", title);
    heading.tabIndex = -1;
    if (stage) {
      const stageLabel = element("p", stage, "stage");
      if (!title.startsWith(stage + " ")) {
        stageLabel.id = "stage";
        heading.id = "stage-title";
        heading.setAttribute("aria-labelledby", "stage stage-title");
      }
      panel.append(stageLabel);
    }
    panel.append(heading);

    const actions = element("div", undefined, "actions");
    switch (state.view) {
      case "choose":
        choosePanel(panel);
        break;
      case "prepare": {
        const note = element("section", undefined, "note");
        note.append(element("h2", "Safety note"), element("p", mission.safetyNote));
        const context = element("section", undefined, "activity-context");
        context.append(element("h2", "What you are doing"),
          element("p", activityContexts[mission.jha.activityId]));
        const setup = element("section", undefined, "activity-context");
        setup.append(element("h2", "Decide before you start"), element("p", mission.setupDecision),
          referenceLink(mission.prepareGuide));
        panel.append(note, setup, element("p", mission.preparePrompt, "prompt"), context);
        actions.append(button("Start build", () => go("build"), true),
          button("Choose another mission", choose), finishButton());
        break;
      }
      case "build":
        panel.append(element("p", "Set this aside while you work."));
        actions.append(button("Reflect", () => go("reflect"), true),
          button("Review prompt", () => go("review")), finishButton());
        break;
      case "review":
        panel.append(element("p", "Set down your tools and close any open adhesive before reviewing."),
          element("p", mission.preparePrompt, "prompt"));
        if (mission.transitionPrompt) panel.append(element("p", mission.transitionPrompt));
        actions.append(button("Back to build", () => go("build"), true));
        break;
      case "reflect": {
        panel.append(element("p", mission.reflectPrompt, "prompt"));
        const choices = element("ul", undefined, "choices");
        for (const response of mission.responses) {
          const item = element("li");
          item.append(button(response.label, () => go("takeaway", mission.id, response.id)));
          choices.append(item);
        }
        panel.append(choices);
        actions.append(button("Skip to takeaway", () => go("takeaway")), finishButton());
        break;
      }
      case "takeaway": {
        const response = mission.responses.find(item => item.id === state.responseId);
        if (response) {
          const observation = element("section", undefined, "note observation");
          observation.append(element("h2", "Your reflection"),
            element("p", response.label, "response-label"), element("p", response.debrief));
          panel.append(observation);
        }
        const takeaway = element("section", undefined, "takeaway");
        takeaway.append(element("h2", "Bench takeaway"), element("p", mission.takeaway));
        const debrief = element("div", undefined, "debrief-grid");
        debrief.append(debriefList("Task hazards", mission.jha.hazardIds, hazardLabels),
          debriefList("Controls to consider", mission.debriefControlIds, controlLabels));
        const evidence = element("section", undefined, "activity-context");
        const evidenceHeading = mission.evidenceStatus === "inference"
          ? "What we infer from the evidence" : "Where the evidence applies";
        evidence.append(element("h2", evidenceHeading), element("p", mission.evidenceNote));
        panel.append(takeaway, evidence, debrief);
        const references = element("section", undefined, "references");
        references.append(element("h2", "Hobby Hazard Atlas"), linkList(mission.atlasLinks));
        const details = element("details");
        details.append(element("summary", "Sources"), linkList(mission.sourceIds.map(id => ({
          label: sources[id].title,
          url: sources[id].url,
        }))));
        references.append(details);
        panel.append(references);
        actions.append(button("Back to reflection", () => go("reflect")), finishButton());
        break;
      }
      case "finish": {
        const receipt = element("div", undefined, "bench-receipt");
        receipt.append(pixelArt("filed", 32, 32), element("p", "Bench paperwork filed."));
        panel.append(receipt);
        actions.append(button("Choose another mission", choose, true));
        break;
      }
    }
    if (actions.childElementCount) panel.append(actions);
    main.replaceChildren(panel);
    if (moveFocus) {
      heading.focus({ preventScroll: true });
      window.scrollTo(0, 0);
    }
  }

  render();
}

async function start() {
  try {
    const response = await fetch("./missions.json");
    if (!response.ok) return;
    const content = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(await response.arrayBuffer()));
    if (canRender(content)) companion(content);
  } catch {
    // The static page includes an Atlas link if the Companion cannot start.
  }
}

start();
