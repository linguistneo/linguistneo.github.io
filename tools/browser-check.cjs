const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const url = "http://127.0.0.1:4173";
const width = Number(process.argv[2] || 320);
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  const context = await browser.newContext({ viewport: { width, height: 860 }, reducedMotion: "reduce" });
  const queue = [
    "/",
    ...["lingwrite", "acousticslab", "lingsheets"].flatMap((app) =>
      fs.readdirSync(app, { recursive: true })
        .filter((f) => f.endsWith("index.html"))
        .map((f) => "/" + app + "/" + f.slice(0, -10).replaceAll("\\", "/")),
    ),
  ];
  const errors = [],
    plots = new Set();
  const count = queue.length;
  async function checkGuide(p, app, query, destination) {
    const chapters = p.locator(".show-nav");
    if (await chapters.isVisible()) {
      await chapters.click();
      assert(await p.locator("#chapters").isVisible());
      await p.keyboard.press("Escape");
      assert.equal(await chapters.getAttribute("aria-expanded"), "false");
    }
    await p.keyboard.press("/");
    await p.locator("#searchbox input").fill(query);
    const links = p.locator("#matches a");
    await links.first().waitFor();
    assert.equal(await links.first().getAttribute("href"), destination);
    for (const href of await links.evaluateAll((nodes) => nodes.map((node) => node.pathname))) {
      assert(href.startsWith("/" + app + "/"), href);
    }
    await p.keyboard.press("Enter");
    await p.waitForURL(url + destination);
  }
  async function checkComparison(p) {
    const box = p.locator(".comparison");
    const controls = box.locator("select");
    const rows = box.locator("tbody tr");
    await box.locator("summary").click();
    assert.equal(await controls.first().locator("option").count(), 30);
    assert.equal(await controls.last().locator("option").count(), 6);
    const at60 = await rows.nth(5).locator("td").allTextContents();
    assert.equal(at60[0], "60%");
    assert.equal(Number(at60[1]).toFixed(2), "126.72");
    assert.equal(Number(at60[2]).toFixed(2), "126.72");
    assert(Math.abs(Number(at60[3])) < 0.0001);
    assert.match(await box.locator(".track-summary").innerText(), /8 of 9 positions paired/);
    assert.equal(await box.locator("circle").count(), 16);
    await controls.first().selectOption("vowels_1 · a");
    assert.equal(await box.locator("circle").count(), 18);
    await controls.last().selectOption("Intensity (dB)");
    assert.equal(await rows.count(), 10);
    // Neither tool has an intensity estimate for the first two bins in this recording.
    assert.equal(await box.locator(".lab circle").count(), 8);
    assert.equal(await box.locator(".pma circle").count(), 8);
    assert.deepEqual((await rows.first().locator("td").allTextContents()).slice(1), ["—", "—", "—"]);
    await controls.first().selectOption("vowels_2 · i");
    assert.equal(await box.locator("circle").count(), 20);
  }
  async function worker() {
    const p = await context.newPage();
    let path;
    p.setDefaultTimeout(12000);
    p.on("pageerror", (e) => errors.push([path, "Page error", e.message]));
    p.on("console", (m) => {
      if (["warning", "error"].includes(m.type())) errors.push([path, m.text()]);
    });
    p.on("response", (r) => {
      if (r.status() >= 400) errors.push([path, r.status(), r.url()]);
    });
    while (queue.length) {
      path = queue.shift();
      try {
        await p.goto(url + path, { waitUntil: "load" });
        if (path === "/lingwrite/") {
          const panel = p.locator(".writing .feature");
          assert.equal(await panel.evaluate((el) => getComputedStyle(el).backgroundColor), "rgb(0, 62, 184)");
          assert.deepEqual((await p.locator(".showcase h2").allTextContents()).slice(0, 3), [
            "Write interlinear glosses with ease.",
            "Draw professional syntax trees",
            "Which candidate wins?",
          ]);
          assert.equal(await p.locator('[data-demo="lw-rank"]').count(), 1);
        }
        if (path.startsWith("/lingwrite/")) {
          const tabs = p.locator('.sub nav[aria-label="LingWrite"] a');
          assert.deepEqual(await tabs.allTextContents(), ["Overview", "Documentation"]);
          if (path !== "/lingwrite/") {
            assert.equal(await p.locator('#chapters a[href="/lingwrite/shortcuts/"]').count(), 1);
            assert.equal(await p.locator('.sub nav a[aria-current="page"]').innerText(), "Documentation");
          }
          const sizes = await p.locator('img[src^="/assets/interface/lw-"]').evaluateAll((images) =>
            Promise.all(images.map(async (image) => {
              image.loading = "eager";
              await image.decode();
              return [image.naturalWidth, image.naturalHeight];
            })),
          );
          for (const dimensions of sizes) assert.deepEqual(dimensions, [2460, 1640]);
        }
        if (path === "/lingwrite/documentation/") {
          const shortcuts = p.locator('.sectionlist a[href="/lingwrite/shortcuts/"]');
          assert.equal(await shortcuts.locator("strong").innerText(), "Keyboard shortcuts");
          await shortcuts.click();
          await p.waitForURL(url + "/lingwrite/shortcuts/");
          assert.equal(await p.locator("h1").innerText(), "Keyboard shortcuts");
          await p.goBack();
          await checkGuide(p, "lingwrite", "gloss", path + "linguistic-notation/glosses/");
          await p.goBack();
        }
        if (path.startsWith("/acousticslab/")) {
          const tabs = p.locator('nav[aria-label="AcousticsLab"]');
          assert.deepEqual(await tabs.locator("a").allTextContents(), [
            "Overview", "Documentation", "Performance", "Validation",
          ]);
          assert(await tabs.evaluate((el) => el.scrollWidth <= el.clientWidth + 1));
        }
        if (path === "/acousticslab/") {
          const panel = p.locator(".acoustics .feature");
          assert.equal(await panel.evaluate((el) => getComputedStyle(el).backgroundColor), "rgb(237, 169, 17)");
          assert(await p.locator(".report").evaluate((el) => el.scrollWidth <= el.clientWidth));
          assert.deepEqual(await p.locator(".showcase h2").allTextContents(), [
            "Measure millions of sounds at unprecedented speed",
            "Turn transcripts into force-aligned TextGrids",
            "Prepare your data for sharing and publication",
            "Numerical accuracy for comparison with Praat-based phonetics",
          ]);
          assert.equal(await p.locator(".showcase h2 + p").count(), 3);
          assert.equal(await p.locator(".showcase h2 + a").getAttribute("href"), "/acousticslab/validation/");
          assert.equal(await p.locator(".widecopy .lab-timing tbody tr").count(), 2);
          assert(await p.locator(".widecopy .lab-timing").evaluate((el) => el.scrollWidth <= el.clientWidth + 1));
          assert.equal(await p.locator(".widecopy .button").getAttribute("href"), "/acousticslab/performance/");
        }
        if (path.startsWith("/acousticslab/performance/")) {
          assert.equal(await p.locator('.sub nav a[aria-current="page"]').innerText(), "Performance");
          assert.equal(await p.locator('#chapters a[aria-current="page"]').getAttribute("href"), path);
          assert.equal(await p.locator('article a[download]').count(), 2);
          if (path.endsWith("/benchmarks/")) {
            assert.equal(await p.locator("article .tablewrap").count(), 6);
          } else {
            assert.equal(await p.locator("article .lab-timing tbody tr").count(), 6);
            assert.equal(await p.locator(".lessons a").getAttribute("href"), path + "benchmarks/");
          }
        }
        if (path === "/acousticslab/documentation/data-wrangling/") {
          assert.equal(await p.locator('.prose a[href="/lingsheets/"]').count(), 1);
          assert.equal(await p.locator(".prose .lessons a").count(), 4);
        }
        if (path === "/acousticslab/documentation/") {
          await checkGuide(p, "acousticslab", "numerical validation", "/acousticslab/validation/");
          await p.goBack();
        }
        if (path === "/acousticslab/validation/") await checkComparison(p);
        const n = await p.locator("figure.chart").count();
        for (let j = 0; j < n; j++) {
          const fig = p.locator("figure.chart").nth(j);
          await fig.scrollIntoViewIfNeeded();
          await fig.locator(".chartview.active svg").waitFor();
          plots.add(await fig.getAttribute("data-plot"));
          const views = await fig.evaluate((el) => {
            const svg = () => el.querySelector(".chartview svg").outerHTML;
            for (const field of el.querySelectorAll(".plot-options input,.plot-options select")) {
              const before = svg();
              const select = field.tagName === "SELECT";
              const start = field.selectedIndex;
              const set = (i) => {
                if (select) {
                  field.selectedIndex = i;
                  field.dispatchEvent(new Event("change", { bubbles: true }));
                } else field.click();
              };
              set(0);
              if (before === svg()) throw Error("Unchanged plot after " + field.tagName);
              set(start);
              if (before !== svg()) throw Error("Failed to restore plot after " + field.tagName);
            }
            const view = () => el.querySelector(".chartview svg").getAttribute("viewBox");
            let a = view();
            const click = (op) => el.querySelector('[data-cmd="' + op + '"]').click();
            click("in");
            let b = view();
            click("reset");
            let c = view();
            if (el.dataset.space === "1") {
              const initial = svg();
              click("left");
              if (svg() === initial) throw Error("No rotation");
              click("right");
              click("orbit");
              click("orbit");
            }
            if (el.dataset.plot === "g66") {
              const initial = svg();
              click("next");
              if (svg() === initial) throw Error("No next page");
              click("previous");
            }
            return [a, b, c];
          });
          if (views[0] === views[1] || views[0] !== views[2]) errors.push([path, "zoom", views]);
        }
        const check = await p.evaluate(() => {
          if (document.body.scrollWidth > innerWidth + 1)
            return [
              document.body.scrollWidth,
              ...[...document.querySelectorAll("body *")]
                .filter((el) => el.getBoundingClientRect().right > innerWidth + 2)
                .slice(0, 6)
                .map((el) => el.tagName + "." + el.className),
            ];
          return false;
        });
        if (check) errors.push([path, check]);
      } catch (e) {
        errors.push([path, e.message.slice(0, 200)]);
      }
      if (queue.length && queue.length % 50 === 0)
        console.log(queue.length + " remaining, " + errors.length + " issues");
    }
    await p.close();
  }
  await Promise.all([0, 1, 2, 3].map(worker));
  console.log(count, "pages", plots.size, "plots", errors.length, "issues");
  if (errors.length || plots.size !== 139) {
    console.error(errors);
    process.exitCode = 1;
  }
  await browser.close();
})();
