const { createHash } = require("node:crypto");
const assert = require("node:assert/strict");
const { before, after, test } = require("node:test");
const { chromium } = require("playwright");
const axe = require("axe-core");
const snapshot = require("../research/cost-of-keeping-up/snapshot-v0.6.json");

const root = new URL(process.env.ATLAS_URL || "http://127.0.0.1:3000/");
const calculator = new URL("tools/modelling-burden/", root);
const research = new URL("research/cost-of-keeping-up/", root);
const archive = new URL("archive/", research);
const preview = new URL("preview/", research);
const fixture = {
  months: 12, base: 80, extra: 20, tools: 10, commission: 30, other: 5, creativecash: 5,
  assembly: 4, paint: 8, extrahrs: 2, modify: 1, creativehrs: 3,
  monthlycash: 5, monthlyhrs: 1, shared: 60, people: 3, delegated: 6, terrainhrs: 9,
};
let browser;

before(async () => {
  browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
});
after(() => browser?.close());

async function withPage(run, options = {}) {
  const context = await browser.newContext(options);
  try {
    const page = await context.newPage();
    page.setDefaultTimeout(6000);
    await run(page, context);
  } finally {
    await context.close();
  }
}

const button = (page, name) => page.getByRole("button", { name, exact: true });
const heading = (page, name) => page.getByRole("heading", { name, exact: true });
const metric = (page, id) => page.locator("#metric-" + id).textContent();

async function calculatorReady(page) {
  await heading(page, "Your estimate").waitFor();
}

async function archiveReady(page) {
  await heading(page, "Competitive flexibility burden").waitFor();
}

async function openDetails(page, label) {
  await page.locator("summary").filter({ hasText: label }).click();
}

async function populate(page, values) {
  for (const [id, value] of Object.entries(values)) await page.locator("#" + id).fill(String(value));
}

async function downloadText(page, name, expectedFilename) {
  const [download] = await Promise.all([page.waitForEvent("download"), button(page, name).click()]);
  if (expectedFilename) assert.equal(download.suggestedFilename(), expectedFilename);
  const stream = await download.createReadStream();
  const chunks = [];
  for await (const chunk of stream) chunks.push(chunk);
  return Buffer.concat(chunks).toString();
}

test("landing page links reach both standalone resources and existing Atlas and bench checks", async () => {
  await withPage(async page => {
    await page.goto(root.href);
    await heading(page, "Hobby Hazard Atlas").waitFor();
    await page.getByRole("link", { name: "Modelling Burden Calculator", exact: true }).click();
    assert.equal(page.url(), calculator.href);
    await calculatorReady(page);
    await page.getByRole("link", { name: "Hobby Hazard Atlas", exact: true }).click();
    await page.getByRole("link", { name: "The Cost of Keeping Up (research preview)" }).click();
    assert.equal(page.url(), research.href);
    await heading(page, "Material flexibility tier rankings").waitFor();
    await page.goto(new URL("#A01", root).href);
    await page.getByRole("link", { name: "Try a 30-second bench check" }).click();
    await heading(page, "Build Companion").waitFor();
    assert.equal(await page.getByLabel("What are you working on?").inputValue(), "A01");
  });
});

test("calculator uses the reference formulas and copies only entered amounts", async () => {
  await withPage(async (page, context) => {
    await context.grantPermissions(["clipboard-read", "clipboard-write"], { origin: root.origin });
    await page.goto(calculator.href);
    await calculatorReady(page);
    assert.equal(await metric(page, "upfront"), "$0.00");
    assert.equal(await metric(page, "spend"), "—");
    assert.ok(await button(page, "Save as comparison A").isDisabled());
    await openDetails(page, "Shared terrain or infrastructure");
    await populate(page, fixture);
    for (const [key, expected] of Object.entries({
      upfront: "$170.00", initial: "18 h", spend: "$230.00", personal: "30 h",
      monthlySpend: "$19.17", monthlyPersonal: "2.5 h", extra: "$20.00", extraHours: "3 h",
      creativeHours: "3 h", share: "$20.00", delegated: "6 h", group: "9 h",
    })) assert.equal(await metric(page, key), expected, key);
    await button(page, "Copy estimate").click();
    await page.getByText("Estimate copied.", { exact: true }).waitFor();
    const clipboard = await page.evaluate(() => navigator.clipboard.readText());
    assert.match(clipboard, /Total spending: \$230\.00/);
    assert.match(clipboard, /Delegated hours \(separate\): 6 h/);
    assert.match(clipboard, /Group terrain hours \(separate\): 9 h/);
    await button(page, "Clear inputs").click();
    assert.equal(await page.locator("#base").inputValue(), "");
    assert.equal(await metric(page, "delegated"), "—");
    assert.equal(await metric(page, "group"), "—");
    await populate(page, { months: 1, base: 0, delegated: 0 });
    assert.equal(await metric(page, "spend"), "$0.00");
    assert.equal(await metric(page, "delegated"), "0 h");
    await button(page, "Load illustrative example").click();
    assert.equal(await page.locator("#scenario").inputValue(), "Illustrative model project");
    assert.equal(await metric(page, "spend"), "$230.00");
  });
});

test("invalid fields and incompatible comparisons withhold affected results", async () => {
  await withPage(async page => {
    await page.goto(calculator.href);
    await calculatorReady(page);
    await populate(page, { months: 0 });
    assert.equal(await page.locator("#months").getAttribute("aria-invalid"), "true");
    assert.match(await page.locator("#errors").textContent(), /positive whole-month/);
    assert.equal(await metric(page, "spend"), "—");
    await populate(page, { months: 1.5, base: -5 });
    assert.equal(await page.locator("#base").getAttribute("aria-invalid"), "true");
    assert.equal(await metric(page, "upfront"), "—");
    await button(page, "Load illustrative example").click();
    for (const divisor of ["", "0", "-2", "1.2"]) {
      await page.locator("#people").fill(divisor);
      assert.match(await page.locator("#errors").textContent(), /people to split/);
      assert.equal(await metric(page, "upfront"), "—");
      assert.ok(await button(page, "Copy estimate").isDisabled());
    }
    await populate(page, { people: 3 });
    await button(page, "Save as comparison A").click();
    await populate(page, { base: 90 });
    const difference = page.getByRole("row").filter({ hasText: "Total spending" }).locator("td").last();
    assert.equal(await difference.textContent(), "—");
    await page.getByLabel("Both scenarios cover the same build options").check();
    assert.equal(await difference.textContent(), "$10.00");
    await populate(page, { months: 24 });
    await page.getByLabel("Both scenarios cover the same build options").check();
    assert.match(await page.locator("#compare-note").textContent(), /same positive horizon/);
    assert.equal(await difference.textContent(), "—");
    await button(page, "Clear inputs").click();
    await heading(page, "Compare saved A with current B").waitFor();
    await button(page, "Clear comparison").click();
    assert.ok(await page.locator("#compare").isHidden());
    await button(page, "Load illustrative example").click();
    await populate(page, { base: "1e308", extra: "1e308" });
    assert.match(await page.locator("#errors").textContent(), /too large/);
    assert.equal(await metric(page, "upfront"), "—");
  });
});

test("calculator stays local and maps only selected or directly indicated Atlas activities", async () => {
  await withPage(async (page, context) => {
    const requests = [];
    page.on("request", request => requests.push([request.method(), request.url()]));
    await page.goto(calculator.href);
    await calculatorReady(page);
    assert.equal(await page.locator("#guidance a").count(), 0);
    await populate(page, { tools: 30, modify: 5, paint: 4, assembly: 2, months: 12 });
    assert.deepEqual(await page.locator("#guidance a").allTextContents(),
      ["Sprue clipping", "Mold-line removal", "Assembly and painting posture"]);
    await openDetails(page, "Choose activities for more guidance");
    for (const label of ["Resin preparation or sanding", "Gluing or adhesive use when magnetising", "Aerosol priming or airbrushing", "Drilling"]) {
      await page.getByLabel(label, { exact: true }).check();
    }
    await page.getByText("The Atlas has no dedicated drilling guide.", { exact: true }).waitFor();
    const links = await page.locator("#guidance a").evaluateAll(items => items.map(item => item.href));
    assert.deepEqual(new Set(links), new Set(["A01", "A02", "A03", "A04", "A05", "A06"].map(id => new URL("#" + id, root).href)));
    await button(page, "Save as comparison A").click();
    assert.deepEqual(await page.evaluate(() => [localStorage.length, sessionStorage.length]), [0, 0]);
    assert.deepEqual(await context.cookies(), []);
    assert.equal(page.url(), calculator.href);
    const assets = ["", "calculator.js", "calculator.css", "../../assets/resources.css"];
    assert.deepEqual(new Set(requests.map(([method, url]) => method + " " + url)),
      new Set(assets.map(path => "GET " + new URL(path, calculator).href)));
    await page.reload();
    await calculatorReady(page);
    assert.equal(await page.locator("#tools").inputValue(), "");
    assert.ok(await page.locator("#compare").isHidden());
    const atlas = await context.newPage();
    const activityTitles = ["Sprue clipping", "Mold-line removal", "Assembly & painting posture", "Adhesives & plastic cement",
      "Airbrushing & aerosol priming", "Resin preparation & sanding"];
    for (const link of links) {
      await atlas.goto(link);
      await heading(atlas, activityTitles[Number(link.slice(-2)) - 1]).waitFor();
    }
  });
});

test("frozen research records preserve population, dates, missingness and source attribution", () => {
  const { teams, worlds, q3, armageddon, sources } = snapshot;
  assert.deepEqual([snapshot.version, snapshot.date, worlds.startDate, worlds.endDate, q3.date, armageddon.projectedLaunch],
    ["0.6", "2026-12-08", "2026-12-03", "2026-12-06", "2026-10-08", "2026-12-19"]);
  const teamIds = Object.keys(teams);
  assert.equal(teamIds.length, 36);
  assert.equal(new Set(Object.values(teams).map(team => team.name)).size, 36);
  assert.deepEqual(Object.keys(armageddon.records), teamIds);
  assert.deepEqual(teamIds.filter(id => !worlds.records[id]), ["kasrkin", "legion-of-the-damned", "ork-nobz-mob"]);
  assert.deepEqual(Object.keys(q3.overallTiers), Object.keys(worlds.records));
  const records = Object.values(worlds.records);
  assert.equal(records.length, 33);
  assert.equal(records.reduce((sum, row) => sum + row.entrants, 0), 296);
  assert.equal(records.reduce((sum, row) => sum + row.bracket, 0), 32);
  assert.deepEqual([..."SABCD"].map(tier => Object.values(teams).filter(t => t.buildTier === tier).length), [7, 5, 8, 10, 6]);
  assert.equal(Object.keys(sources).length, 21);
  for (const team of Object.values(teams)) {
    assert.ok(["Moderate", "Low"].includes(team.evidence.confidence));
    assert.ok(team.rationale && team.evidence.origin);
  }
  const urls = [...Object.values(sources), ...Object.values(teams).flatMap(t => t.evidence.sources)];
  assert.equal(new Set(urls).size, 43);
  assert.ok(urls.every(url => new URL(url).protocol === "https:"));
});

test("research filters, profiles, CSV exports and calculator scenarios preserve the historical boundary", async () => {
  await withPage(async page => {
    await page.goto(archive.href);
    await archiveReady(page);
    await page.getByText("Exploratory research preview · December 2026", { exact: true }).waitFor();
    await heading(page, "Research update · v0.7").waitFor();
    await heading(page, "Historical explorer · v0.6").waitFor();
    assert.ok(await page.locator("#update-title").evaluate(el =>
      Boolean(el.compareDocumentPosition(document.querySelector("#historical-title")) & Node.DOCUMENT_POSITION_FOLLOWING)));
    const audit = page.getByRole("region", { name: "DMCC audit medians and denominators" });
    assert.deepEqual(await audit.locator("tbody tr").evaluateAll(rows =>
      rows.map(row => Array.from(row.cells, cell => cell.textContent))), [
      ["Baseline retail products", "1", "26 of 26"],
      ["Additional retail products", "1", "23 of 26"],
      ["Baseline physical models", "8.5", "26 of 26"],
      ["Additional physical models", "2", "25 of 26"],
    ]);
    await page.getByLabel("Study frame").selectOption("worlds");
    assert.equal(await page.locator("#tierlist button").count(), 33);
    await page.getByLabel("Study frame").selectOption("out");
    assert.equal(await page.locator("#tierlist button").count(), 8);
    await button(page, "Reset").click();
    await page.getByLabel("Figurine family").selectOption("Loyalist Astartes");
    assert.ok(await page.locator("#tierlist button").count() < 36);
    await button(page, "Reset").click();
    await page.locator("#search").fill("Deathwatch");
    assert.equal(await page.locator("#tierlist button").count(), 1);
    const filtered = await downloadText(page, "Download displayed teams (CSV)", "kill_team_build_tiers_v0.6.csv");
    assert.equal(filtered.split("\r\n").length, 2);
    assert.match(filtered, /"Deathwatch","D","Moderate"/);
    assert.match(filtered, /"2026-12-08","deathwatch"/);

    await button(page, "Competitive results").click();
    assert.equal(await page.locator("#resultsbody tr").count(), 33);
    assert.deepEqual(await Promise.all(["entrants", "represented", "qualifiers"].map(id => page.locator("#" + id).textContent())), ["296", "33", "32"]);
    await page.getByLabel("Sort results").selectOption("name");
    assert.equal(await page.locator("#resultsbody button").first().textContent(), "Angels of Death");
    assert.equal((await downloadText(page, "Download results CSV", "kill_team_worlds_results_v0.6.csv")).split("\r\n").length, 34);

    await button(page, "Armageddon outlook").click();
    assert.deepEqual(await Promise.all(["eligible", "outgoing", "announced"].map(id => page.locator("#" + id).textContent())), ["28", "8", "2"]);
    await page.getByText(/pre-release snapshot recorded a scheduled 19 December launch/).waitFor();
    const outlook = await downloadText(page, "Download season dataset (CSV)", "kill_team_armageddon_outlook_v0.6.csv");
    assert.equal(outlook.split("\r\n").length, 37);
    assert.match(outlook, /"Ork Nobz Mob","D","Low"/);

    await button(page, "Methods & sources").click();
    await openDetails(page, "Source ledger");
    const links = await page.locator("#sources a").evaluateAll(items => items.map(item => [item.textContent, item.href]));
    assert.deepEqual(links, Object.entries(snapshot.sources));

    await button(page, "Armageddon outlook").click();
    await button(page, "View projected field in tier list").click();
    assert.equal(await page.locator("#tierlist button").count(), 28);
    await button(page, "Ork Nobz Mob").click();
    const dialog = page.getByRole("dialog", { name: "Ork Nobz Mob" });
    await dialog.getByText("No Worlds record in this snapshot.", { exact: true }).waitFor();
    await dialog.getByText(/48 months projected eligibility/).waitFor();
    await dialog.locator("summary").click();
    assert.deepEqual(await dialog.locator("#team-sources a").evaluateAll(links => links.map(link => link.href)),
      snapshot.teams["ork-nobz-mob"].evidence.sources);
    const scenario = dialog.getByRole("link", { name: "Estimate your build for Ork Nobz Mob" });
    const target = new URL(await scenario.evaluate(link => link.href));
    assert.deepEqual([...target.searchParams], [["team", "Ork Nobz Mob"], ["horizon", "48"]]);
    await scenario.click();
    await calculatorReady(page);
    assert.equal(await page.locator("#scenario").inputValue(), "Ork Nobz Mob");
    assert.equal(await page.locator("#months").inputValue(), "");
    assert.equal(await page.locator("#base").inputValue(), "");
    await page.getByText(/projected Classified eligibility/).waitFor();
  });
});

async function accessibleLayout(page) {
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "no page overflow");
  await page.evaluate(axe.source);
  const violations = await page.evaluate(async () => (await axe.run({
    runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] },
  })).violations.map(({ id, nodes }) => [id, nodes.map(node => node.target)]));
  assert.deepEqual(violations, []);
}

test("mobile resources, views, dialog and comparison reflow at 320 CSS pixels", async () => {
  await withPage(async page => {
    await page.goto(calculator.href);
    await calculatorReady(page);
    await page.keyboard.press("Tab");
    assert.equal(await page.evaluate(() => document.activeElement.textContent), "Skip to content");
    assert.equal(await page.evaluate(() => getComputedStyle(document.activeElement).outlineStyle), "solid");
    await button(page, "Load illustrative example").tap();
    await page.getByRole("link", { name: "View estimate" }).tap();
    assert.equal(await page.evaluate(() => document.activeElement.id), "estimate-title");
    await button(page, "Save as comparison A").tap();
    await accessibleLayout(page);
    await page.addStyleTag({ content: "html { font-size: 200%; }" });
    await accessibleLayout(page);

    await page.goto(archive.href);
    await archiveReady(page);
    await heading(page, "Research update · v0.7").waitFor();
    await accessibleLayout(page);
    await button(page, "Competitive results").tap();
    assert.equal(await page.evaluate(() => document.activeElement.id), "results-title");
    await accessibleLayout(page);
    await button(page, "Build tiers").tap();
    await button(page, "Deathwatch").tap();
    await page.getByRole("dialog", { name: "Deathwatch" }).waitFor();
    await accessibleLayout(page);
    await page.keyboard.press("Escape");
    assert.equal(await page.evaluate(() => document.activeElement.textContent), "Deathwatch");
  }, { viewport: { width: 320, height: 740 }, isMobile: true, hasTouch: true });
});

test("promoted research keeps the approved tier data, archive links and preview redirect", async () => {
  await withPage(async page => {
    await page.goto(preview.href);
    await page.waitForURL(research.href);
    await heading(page, "Material flexibility tier rankings").waitFor();
    assert.equal(await page.locator('meta[name="robots"]').count(), 0);
    assert.equal(await page.getByText("Exploratory research · Kill Team · DMCC v1.0.0", { exact: true }).count(), 1);
    assert.equal(await page.locator("#feedback ol li").count(), 3);
    assert.equal(await page.locator("#overlay").count(), 0);
    assert.deepEqual(JSON.parse(await page.locator("#presentation-data").textContent()), { photos: {} });

    const dataset = await page.locator("#dmcc-data").textContent();
    assert.equal(createHash("sha256").update(dataset).digest("hex"), "656494af34b9858fb7fbcd3a449ffdd868b5f76f55fa5f4b6d1dc6e567b64400");
    const placements = await page.locator(".tier-row").evaluateAll(rows =>
      rows.map(row => [row.dataset.tier, row.querySelectorAll(".team-tile").length]));
    assert.deepEqual(placements, [["S", 8], ["A", 1], ["B", 10], ["C", 2], ["D", 5]]);
    assert.equal(await page.locator('[data-tier="D"] sup').count(), 3);

    for (const width of [1440, 320]) {
      await page.setViewportSize({ width, height: 900 });
      await accessibleLayout(page);
      const tile = page.getByRole("button", { name: /Blades of Khaine/ });
      await tile.focus();
      await page.keyboard.press("Enter");
      const dialog = page.getByRole("dialog", { name: "Blades of Khaine" });
      await dialog.waitFor();
      assert.match(await dialog.innerText(), /≥12.*≥13.*≥21/s);
      await accessibleLayout(page);
      await page.keyboard.press("Escape");
      assert.equal(await tile.evaluate(el => el === document.activeElement), true);
    }

    const selectors = [
      ["Blood Tax homepage", root],
      ["Modelling Burden Calculator", calculator],
      ["Research archive · v0.7 and v0.6", archive],
    ];
    for (const [name, target] of selectors) {
      const url = await page.getByRole("link", { name, exact: true }).evaluate(link => link.href);
      assert.equal(url, target.href);
      assert.equal((await page.request.get(url)).status(), 200);
    }
    await page.getByRole("link", { name: "Research archive · v0.7 and v0.6" }).click();
    await archiveReady(page);
    await heading(page, "Historical explorer · v0.6").waitFor();
    await page.getByRole("link", { name: "Current DMCC explorer" }).click();
    await page.waitForURL(research.href);
  });
});
