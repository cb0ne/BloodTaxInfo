const main = document.querySelector("#main");
const storageKey = "bloodtax.build-companion.v1";
const activities = new Map([
  ["A01", "Sprue clipping"],
  ["A02", "Mold-line removal"],
  ["A03", "Assembly or brush painting"],
  ["A04", "Gluing parts"],
]);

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

function linkList(links) {
  const list = element("ul", undefined, "links");
  for (const { label, url } of links) {
    const link = element("a", label);
    const destination = new URL(url);
    link.href = destination.origin === "https://bloodtax.info" && destination.pathname === "/"
      ? "../" + destination.hash
      : destination.href;
    if (destination.origin !== "https://bloodtax.info") link.referrerPolicy = "no-referrer";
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

function canRender(content) {
  if (content?.schemaVersion !== "1.0.0" || !Array.isArray(content.missions) ||
      content.missions.length !== 5 || !content.sources) return false;
  return content.missions.every((mission, index) =>
    mission?.id === "M0" + (index + 1) && activities.has(mission.jha?.activityId) &&
    hasText(mission, ["title", "intro", "preparePrompt", "safetyNote", "reflectPrompt", "takeaway"]) &&
    (mission.transitionPrompt === null || hasText(mission, ["transitionPrompt"])) &&
    Array.isArray(mission.responses) && mission.responses.length === 3 &&
    mission.responses.every(response => hasText(response, ["id", "label", "debrief"])) &&
    new Set(mission.responses.map(response => response.id)).size === mission.responses.length &&
    Array.isArray(mission.atlasLinks) && mission.atlasLinks.length > 0 &&
    mission.atlasLinks.every(link => hasText(link, ["id", "label"]) &&
      /^[AHT]\d{2}$/.test(link.id) && link.url === "https://bloodtax.info/#" + link.id) &&
    Array.isArray(mission.sourceIds) && mission.sourceIds.length > 0 &&
    mission.sourceIds.every(id => {
      if (typeof id !== "string" || !/^[EX]\d{2}$/.test(id)) return false;
      const source = content.sources[id];
      return hasText(source, ["title"]) && isHttpsUrl(source.url);
    })
  );
}

function companion({ missions, sources }) {
  const byId = new Map(missions.map(mission => [mission.id, mission]));
  const savedViews = ["prepare", "build", "reflect", "takeaway"];
  let state = { view: "choose", missionId: null, responseId: null };

  try {
    const saved = JSON.parse(sessionStorage.getItem(storageKey));
    if (saved && savedViews.includes(saved.view) && byId.has(saved.missionId)) {
      state = { view: saved.view, missionId: saved.missionId, responseId: null };
    } else {
      sessionStorage.removeItem(storageKey);
    }
  } catch {
    // The current document can run with storage unavailable.
  }

  function go(view, missionId = state.missionId, responseId = null) {
    state = { view, missionId, responseId };
    try {
      if (view === "choose" || view === "finish") {
        sessionStorage.removeItem(storageKey);
      } else if (view !== "review") {
        sessionStorage.setItem(storageKey, JSON.stringify({ view, missionId }));
      }
    } catch {
      // Navigation does not depend on the browser accepting storage writes.
    }
    render(true);
  }

  const choose = () => go("choose", null);
  const finish = () => go("finish", null);
  const finishButton = () => button("Finish", finish);

  function choosePanel(panel) {
    panel.append(element("p", "Pick a mission that fits your task. Consider one question before you build, then reflect whenever you pause."));
    const label = element("label", "What are you working on?");
    const filter = element("select");
    filter.id = "activity";
    label.htmlFor = filter.id;
    filter.add(new Option("All activities", ""));
    for (const [id, name] of activities) filter.add(new Option(name, id));

    const tasks = element("div", undefined, "tasks");
    for (const [id, name] of activities) {
      const group = element("section", undefined, "task");
      group.dataset.activity = id;
      group.append(element("h2", name));
      const list = element("ul", undefined, "choices");
      for (const mission of missions.filter(item => item.jha.activityId === id)) {
        const item = element("li");
        item.append(button(mission.title, () => go("prepare", mission.id)));
        list.append(item);
      }
      group.append(list);
      tasks.append(group);
    }
    filter.addEventListener("change", () => {
      for (const group of tasks.children) {
        group.hidden = filter.value !== "" && group.dataset.activity !== filter.value;
      }
    });
    panel.append(label, filter, tasks);
  }

  function render(moveFocus = false) {
    const mission = byId.get(state.missionId);
    const headings = {
      choose: ["", "Build Companion"],
      prepare: ["Prepare", mission?.title],
      build: ["Build", "Build at your own pace."],
      review: ["Build", "Review your prompt"],
      reflect: ["Reflect", mission?.title],
      takeaway: ["Takeaway", mission?.title],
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
        panel.append(element("p", mission.intro), element("p", mission.preparePrompt, "prompt"), note);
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
        if (response) panel.append(element("p", response.debrief));
        panel.append(element("p", mission.takeaway, "note"));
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
      case "finish":
        actions.append(button("Choose another mission", choose, true));
        break;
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
