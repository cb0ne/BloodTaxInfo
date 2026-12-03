const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { before, after, test } = require("node:test");
const { chromium } = require("playwright");
const axe = require("axe-core");

const root = new URL(process.env.ATLAS_URL || "http://127.0.0.1:3000/");
const app = new URL("build/", root).href;
const { missions, sources } = require("../build/missions.json");
const atlasHtml = readFileSync(join(__dirname, "../index.html"), "utf8");
const atlas = JSON.parse(atlasHtml.match(/<script type="application\/json" id="core">([\s\S]*?)<\/script>/)[1]);
const key = "bloodtax.build-companion.v1";
let browser;

before(async () => {
  browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || undefined,
  });
});
after(() => browser?.close());

async function withPage(options, run) {
  const context = await browser.newContext(options);
  try {
    const page = await context.newPage();
    page.setDefaultTimeout(7000);
    await run(page, context);
  } finally {
    await context.close();
  }
}

function button(page, name) {
  return page.getByRole("button", { name, exact: true });
}

async function stage(page, name, focused = true) {
  const header = page.getByRole("heading", { name, level: 1, exact: true });
  await header.waitFor();
  if (focused) assert.ok(await header.evaluate(node => node === document.activeElement));
}

async function start(page, mission) {
  await button(page, mission.title).click();
  await stage(page, "Prepare " + mission.title);
}

async function finish(page) {
  await button(page, "Finish").click();
  await stage(page, "Session complete.");
  assert.equal(await page.evaluate(key => sessionStorage.getItem(key), key), null);
  await button(page, "Choose another mission").click();
  await stage(page, "Build Companion");
}

function expectedUrl(url) {
  return url.startsWith("https://bloodtax.info/")
    ? new URL(new URL(url).hash, root).href
    : url;
}

test("five missions: setup, prompt review, every response, skip and sources", async () => {
  await withPage({}, async page => {
    const errors = [];
    const requests = [];
    page.on("pageerror", error => errors.push(error));
    page.on("request", request => requests.push([request.method(), request.url()]));
    await page.goto(app);
    await stage(page, "Build Companion", false);
    const filter = page.getByLabel("What are you working on?");
    for (const [value, count] of [["A01", 2], ["A02", 1], ["A03", 1], ["A04", 1], ["", 5]]) {
      await filter.selectOption(value);
      assert.equal(await page.getByRole("button").count(), count);
    }

    for (const mission of missions) {
      await start(page, mission);
      await page.getByText(mission.intro, { exact: true }).waitFor();
      await page.getByText(mission.preparePrompt, { exact: true }).waitFor();
      await page.getByText(mission.safetyNote, { exact: true }).waitFor();
      await button(page, "Start build").click();
      await stage(page, "Build at your own pace.");
      assert.equal(await page.getByText(mission.preparePrompt, { exact: true }).count(), 0);
      if (mission.transitionPrompt) {
        assert.equal(await page.getByText(mission.transitionPrompt, { exact: true }).count(), 0);
      }
      await button(page, "Review prompt").click();
      await stage(page, "Build Review your prompt");
      await page.getByText(mission.preparePrompt, { exact: true }).waitFor();
      if (mission.transitionPrompt) await page.getByText(mission.transitionPrompt, { exact: true }).waitFor();
      await button(page, "Back to build").click();
      await stage(page, "Build at your own pace.");
      await button(page, "Reflect").click();
      await stage(page, "Reflect " + mission.title);
      await page.getByText(mission.reflectPrompt, { exact: true }).waitFor();

      for (const response of mission.responses) {
        await button(page, response.label).click();
        await stage(page, "Takeaway " + mission.title);
        await page.getByText(response.debrief, { exact: true }).waitFor();
        await page.getByText(mission.takeaway, { exact: true }).waitFor();
        for (const other of mission.responses.filter(item => item !== response)) {
          assert.equal(await page.getByText(other.debrief, { exact: true }).count(), 0);
        }
        await button(page, "Back to reflection").click();
        await stage(page, "Reflect " + mission.title);
      }

      await button(page, "Skip to takeaway").click();
      await stage(page, "Takeaway " + mission.title);
      await page.getByText(mission.takeaway, { exact: true }).waitFor();
      for (const response of mission.responses) {
        assert.equal(await page.getByText(response.debrief, { exact: true }).count(), 0);
      }
      assert.deepEqual(
        await page.locator("main .references > ul a").evaluateAll(links => links.map(link => [link.textContent, link.href])),
        mission.atlasLinks.map(link => [link.label, expectedUrl(link.url)]),
      );
      const disclosure = page.locator("main details");
      assert.equal(await disclosure.evaluate(details => details.open), false);
      await disclosure.locator("summary").click();
      assert.deepEqual(
        await disclosure.getByRole("link").evaluateAll(links => links.map(link => [link.textContent, link.href])),
        mission.sourceIds.map(id => [sources[id].title, expectedUrl(sources[id].url)]),
      );
      await finish(page);
    }
    assert.equal(page.url(), app);
    assert.deepEqual(errors, []);
    assert.deepEqual(requests.sort(), ["", "companion.css", "companion.js", "missions.json"].map(path => ["GET", app + path]).sort());
  });
});

test("direct Finish, choose another mission, and accessible Atlas entry", async () => {
  await withPage({}, async page => {
    await page.goto(root.href);
    await page.getByRole("link", { name: "Build Companion", exact: true }).click();
    await stage(page, "Build Companion", false);
    const mission = missions[0];
    await start(page, mission);
    await button(page, "Choose another mission").click();
    await stage(page, "Build Companion");
    await start(page, mission);
    await finish(page);
    await start(page, mission);
    await button(page, "Start build").click();
    await finish(page);
    await start(page, mission);
    await button(page, "Start build").click();
    await button(page, "Reflect").click();
    await finish(page);
  });
});

test("tab-local stage restoration, response privacy and no background requests", async () => {
  await withPage({}, async (page, context) => {
    const requests = [];
    page.on("request", request => requests.push([request.method(), request.url()]));
    await page.goto(app);
    const mission = missions[2];
    await start(page, mission);
    await page.reload();
    await stage(page, "Prepare " + mission.title, false);
    await button(page, "Start build").click();

    const otherTab = await context.newPage();
    await otherTab.goto(app);
    await stage(otherTab, "Build Companion", false);
    // Leave Build open in the background without touching the original tab.
    const count = requests.length;
    await new Promise(resolve => setTimeout(resolve, 15000));
    await page.bringToFront();
    await stage(page, "Build at your own pace.", false);
    assert.equal(requests.length, count);
    await otherTab.close();

    await page.reload();
    await stage(page, "Build at your own pace.", false);
    await button(page, "Review prompt").click();
    await page.reload();
    await stage(page, "Build at your own pace.", false);
    await button(page, "Reflect").click();
    await page.reload();
    await stage(page, "Reflect " + mission.title, false);
    await button(page, mission.responses[0].label).click();
    const storage = await page.evaluate(key => ({
      active: JSON.parse(sessionStorage.getItem(key)),
      sessionEntries: sessionStorage.length,
      localEntries: localStorage.length,
    }), key);
    assert.deepEqual(storage, { active: { view: "takeaway", missionId: "M03" }, sessionEntries: 1, localEntries: 0 });
    assert.deepEqual(await context.cookies(), []);
    assert.equal(page.url(), app);

    const atlasLink = page.getByRole("link", { name: mission.atlasLinks[0].label, exact: true });
    await atlasLink.click();
    await page.getByRole("heading", { name: "Mold-line removal", level: 1 }).waitFor();
    await page.goBack();
    await stage(page, "Takeaway " + mission.title, false);
    await page.reload();
    await stage(page, "Takeaway " + mission.title, false);
    assert.equal(await page.getByText(mission.responses[0].debrief, { exact: true }).count(), 0);
    await page.getByText(mission.takeaway, { exact: true }).waitFor();
    await finish(page);
    await page.reload();
    await stage(page, "Build Companion", false);
  });
});

test("missing script, missing data, invalid data and blocked storage", async () => {
  await withPage({ javaScriptEnabled: false }, async page => {
    await page.goto(app);
    await page.getByRole("link", { name: "Open Hobby Hazard Atlas" }).click();
    assert.equal(page.url(), root.href);
  });
  for (const [asset, fail] of [
    ["companion.js", route => route.abort()],
    ["missions.json", route => route.abort()],
    ["missions.json", route => route.fulfill({
      json: {
        schemaVersion: "1.0.0", sources,
        missions: missions.map(mission => mission.id === "M05"
          ? { ...mission, reflectPrompt: null }
          : mission),
      },
    })],
  ]) {
    await withPage({}, async page => {
      await page.route("**/" + asset, fail);
      await page.goto(app);
      await page.getByText("The Companion needs JavaScript and its mission file to load.", { exact: true }).waitFor();
      await page.getByRole("link", { name: "Open Hobby Hazard Atlas" }).click();
      assert.equal(page.url(), root.href);
    });
  }
  await withPage({}, async page => {
    await page.addInitScript(() => {
      Object.defineProperty(window, "sessionStorage", {
        get() { throw new DOMException("Storage blocked", "SecurityError"); },
      });
    });
    await page.goto(app);
    await start(page, missions[0]);
    await button(page, "Start build").click();
    await button(page, "Reflect").click();
    await button(page, "Skip to takeaway").click();
    await button(page, "Finish").click();
    await stage(page, "Session complete.");
  });
  await withPage({}, async page => {
    await page.goto(app);
    await stage(page, "Build Companion", false);
    await page.evaluate(key => sessionStorage.setItem(key, '{"view":"prepare","missionId":"M99"}'), key);
    await page.reload();
    await stage(page, "Build Companion", false);
    assert.equal(await page.evaluate(key => sessionStorage.getItem(key), key), null);
  });
});

async function checkLayout(page) {
  // Window width of 320 CSS px is the reflow equivalent of 1280 px at 400% zoom.
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  for (const target of await page.locator("main :is(button, select, summary, a):visible").all()) {
    const box = await target.boundingBox();
    assert.ok(box.width >= 44 && box.height >= 44, await target.innerText());
  }
}

async function checkAxe(page) {
  await page.evaluate(axe.source);
  const violations = await page.evaluate(async () => (await window.axe.run({
    runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] },
  })).violations.map(({ id, nodes }) => [id, nodes.map(node => node.target)]));
  assert.deepEqual(violations, []);
}

test("keyboard focus, accessible output, phone touch and enlarged text at 320 CSS px", async () => {
  await withPage({ viewport: { width: 320, height: 740 }, isMobile: true, hasTouch: true }, async page => {
    await page.goto(app);
    await stage(page, "Build Companion", false);
    await checkLayout(page);
    await checkAxe(page);
    const selected = missions[2];
    await page.getByLabel("What are you working on?").focus();
    await page.keyboard.press("ArrowDown");
    await page.keyboard.press("ArrowDown");
    await page.keyboard.press("Tab");
    assert.ok(await button(page, selected.title).evaluate(node => node === document.activeElement));
    assert.ok(await button(page, selected.title).evaluate(node => getComputedStyle(node).outlineStyle === "solid"));
    await page.keyboard.press("Enter");
    await stage(page, "Prepare " + selected.title);
    const output = await page.locator("main").ariaSnapshot();
    assert.ok(output.includes(selected.preparePrompt));
    assert.ok(output.includes(selected.safetyNote));
    assert.ok(output.indexOf(selected.preparePrompt) < output.indexOf(selected.safetyNote));
    assert.ok(output.indexOf(selected.safetyNote) < output.indexOf("Start build"));

    await page.addStyleTag({ content: "html { font-size: 200%; }" });
    await checkLayout(page);
    await checkAxe(page);
    await page.keyboard.press("Tab");
    assert.ok(await button(page, "Start build").evaluate(node => node === document.activeElement));
    await page.keyboard.press("Enter");
    await checkLayout(page);
    await checkAxe(page);
    await button(page, "Review prompt").tap();
    await checkLayout(page);
    await checkAxe(page);
    await button(page, "Back to build").tap();
    await button(page, "Reflect").tap();
    await stage(page, "Reflect " + selected.title);
    await checkLayout(page);
    await checkAxe(page);
    await button(page, selected.responses[1].label).tap();
    await page.locator("summary").tap();
    await checkLayout(page);
    await checkAxe(page);
    await finish(page);
    await checkLayout(page);
    await checkAxe(page);
  });
});

test("Atlas activity, hazard, tool and evidence routes resolve in Chromium", async () => {
  await withPage({}, async page => {
    const errors = [];
    page.on("pageerror", error => errors.push(error));
    await page.goto(root.href);
    await stage(page, "Hobby Hazard Atlas", false);
    const ids = new Set([
      ...atlas.activities.map(activity => activity.id),
      ...missions.flatMap(mission => mission.atlasLinks.map(link => link.id)),
      ...Object.keys(sources).filter(id => id.startsWith("E")),
    ]);
    const records = new Map(
      [...atlas.activities, ...atlas.hazards, ...atlas.tools, ...atlas.evidence].map(record => [record.id, record]),
    );
    for (const id of ids) {
      await page.goto(new URL("#" + id, root).href);
      const record = records.get(id);
      await stage(page, record.name || record.title, false);
    }
    for (const id of ["activities", "hazards", "tools", "methods", "about", "worksheet", "print-A01"]) {
      await page.goto(new URL("#" + id, root).href);
      assert.notEqual(await page.locator("main h1").first().innerText(), "Entry unavailable");
    }
    assert.deepEqual(errors, []);
  });
});
