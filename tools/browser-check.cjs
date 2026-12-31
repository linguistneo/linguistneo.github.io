const { chromium } = require("playwright");
const fs = require("node:fs");
const url = "http://127.0.0.1:4173";
const width = Number(process.argv[2] || 320);
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  const context = await browser.newContext({ viewport: { width, height: 860 }, reducedMotion: "reduce" });
  const queue = [
    "/",
    "/lingwrite/",
    "/acousticslab/",
    ...fs
      .readdirSync("lingsheets", { recursive: true })
      .filter((f) => f.endsWith("index.html"))
      .map((f) => "/lingsheets/" + f.slice(0, -10).replaceAll("\\", "/")),
  ];
  const errors = [],
    plots = new Set();
  const count = queue.length;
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
