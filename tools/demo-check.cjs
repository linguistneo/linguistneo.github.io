// Run against the built static site on localhost:4173.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const timeline = JSON.parse(fs.readFileSync("tools/capture/motion.json"));
const base = "http://127.0.0.1:4173";
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  const page = await browser.newPage({ viewport: { width: 1232, height: 960 }, reducedMotion: "reduce" });
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("response", (r) => {
    if (r.status() >= 400) errors.push(r.url());
  });
  const checked = new Set();
  const all = ["lingwrite", "acousticslab", "lingsheets"].flatMap((app) =>
    fs.readdirSync(app, { recursive: true })
      .filter((f) => f.endsWith("index.html"))
      .map((f) => app + "/" + f),
  );
  for (const file of all) {
    if (!fs.readFileSync(file, "utf8").includes("data-demo=")) continue;
    await page.goto(base + "/" + file);
    for (const fig of await page.locator(".demo").all()) {
      const name = await fig.getAttribute("data-demo");
      if (checked.has(name)) continue;
      await fig.evaluate((el) => {
        if (el.closest("details")) el.closest("details").open = true;
      });
      await fig.scrollIntoViewIfNeeded();
      const [w, h, steps] = timeline[name];
      assert.equal(await fig.getAttribute("class"), "demo");
      const image = fig.locator("img");
      for (let i = 1; i <= steps.length; i++) {
        await fig.locator('[data-delta="1"]').click();
        await image.evaluate((img) => img.decode());
        assert.deepEqual(await image.evaluate((img) => [img.naturalWidth, img.naturalHeight]), [w, h], name);
        assert.equal(await fig.locator(".demobar span").textContent(), steps[i % steps.length][0]);
      }
      await fig.locator('[data-delta="-1"]').click();
      assert.equal(+(await fig.getAttribute("data-step")), steps.length - 1);
      await fig.locator(".expand").click();
      await page.locator(".enlarged .scale").click();
      await page.keyboard.press("Escape");
      await page.locator(".enlarged").waitFor({ state: "detached" });
      checked.add(name);
    }
  }
  console.log("Passed step, wraparound and expand controls on", checked.size, "recordings");
  assert.deepEqual(
    [...Object.keys(timeline)].filter((k) => !checked.has(k)),
    [],
  );
  await page.setViewportSize({ width: 375, height: 810 });
  await page.goto(base + "/lingsheets/documentation/configuration/appearance/");
  for (const button of await page.locator("[data-view]").all()) {
    await button.click();
    const img = button.locator("../..").locator("img");
    await img.evaluate((img) => img.decode());
    assert((await img.getAttribute("src")).endsWith((await button.getAttribute("data-view")) + ".webp"));
  }
  await page.locator(".gallery-view .expand").first().click();
  const modal = page.locator(".enlarged");
  assert(await modal.evaluate((el) => el.querySelector("img").clientWidth >= 950));
  await modal.locator(".scale").click();
  assert(await modal.evaluate((el) => el.querySelector("img").clientWidth < 375));
  await modal.locator(".close").click();
  await page.setViewportSize({ width: 1150, height: 960 });
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto(base + "/lingsheets/");
  for (const name of ["filter", "blocks"]) {
    const figure = page.locator('[data-demo="' + name + '"]');
    await figure.scrollIntoViewIfNeeded();
    await figure.evaluate(async (el) => {
      const seen = new Set();
      const start = performance.now();
      const frames = JSON.parse(el.dataset.steps);
      while (+el.dataset.step !== frames.length - 1) {
        if (performance.now() - start > 29000) throw Error("Playback did not finish");
        seen.add(el.querySelector("img").src);
        await new Promise(requestAnimationFrame);
      }
      if (seen.size < (el.dataset.demo === "blocks" ? 17 : 4))
        throw Error("Missing intermediate frames: " + seen.size);
    });
    await figure.locator("[data-play]").click();
    assert.equal(await figure.locator("[data-play]").getAttribute("aria-label"), "Play demonstration");
  }
  assert.deepEqual(errors, []);
  console.log(
    "Passed palette and pane switches, mobile full size, filter clicks and LingBlocks drag playback",
  );
  await browser.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
