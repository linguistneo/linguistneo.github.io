"use strict";
const $ = (s, root = document) => root.querySelector(s),
  $$ = (s, root = document) => [...root.querySelectorAll(s)];
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
for (const toggle of $$("[aria-controls]")) {
  const target = document.getElementById(toggle.getAttribute("aria-controls"));
  const show = (open) => {
    toggle.setAttribute("aria-expanded", String(open));
    target.classList.toggle("open", open);
  };
  toggle.addEventListener("click", () => show(!target.classList.contains("open")));
  document.addEventListener("click", (e) => {
    if (!toggle.contains(e.target) && !target.contains(e.target)) show(false);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && target.classList.contains("open")) {
      show(false);
      toggle.focus();
    }
  });
}
const search = $("#searchbox");
if (search) {
  let pages;
  const input = $("input", search),
    list = $("#matches", search);
  const fold = (s) =>
    s
      .toLowerCase()
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[-–—]/g, " ");
  function results() {
    if (!pages) return;
    const terms = fold(input.value).trim().split(/\s+/);
    const ranking = pages
      .map(([url, title, chapter, words], i) => {
        const a = fold(title),
          b = fold(chapter),
          c = fold(words);
        return {
          url,
          title,
          chapter,
          i,
          score: terms.reduce(
            (n, q) =>
              n +
              (a === q
                ? 20
                : a.startsWith(q)
                  ? 12
                  : a.includes(q)
                    ? 9
                    : b.includes(q)
                      ? 5
                      : c.includes(q)
                        ? 1
                        : -1000),
            0,
          ),
        };
      })
      .filter((r) => r.score >= 0)
      .sort((a, b) => b.score - a.score || a.i - b.i);
    list.replaceChildren();
    if (!ranking.length) list.textContent = "No matches. Try a test name, chart type or menu command.";
    for (const r of ranking.slice(0, 40)) {
      const a = document.createElement("a"),
        small = document.createElement("small");
      a.href = r.url;
      a.textContent = r.title;
      small.textContent = r.chapter;
      a.append(small);
      list.append(a);
    }
    list.scrollTop = 0;
  }
  async function openSearch() {
    search.showModal();
    input.focus();
    input.select();
    if (!pages) {
      list.textContent = "Loading the index…";
      try {
        pages = await (await fetch("/assets/search.json")).json();
      } catch {
        list.textContent = "Search is unavailable. Browse the chapters from Documentation.";
      }
    }
    results();
  }
  $(".search").onclick = openSearch;
  document.addEventListener("keydown", (e) => {
    if (
      (e.key === "/" || ((e.metaKey || e.ctrlKey) && e.key === "k")) &&
      !search.open &&
      !/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)
    ) {
      e.preventDefault();
      openSearch();
    }
  });
  search.addEventListener("click", (e) => {
    if (e.target === search) search.close();
  });
  input.addEventListener("input", results);
  search.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && e.target === input) {
      e.preventDefault();
      $("a", list)?.click();
    }
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      const links = [input, ...$$("a", list)],
        i = links.indexOf(e.target);
      links[(i + (e.key === "ArrowDown" ? 1 : links.length - 1)) % links.length].focus();
    }
  });
}
for (const el of $$(".demo")) {
  const play = $("[data-play]", el);
  const step = (i) => (el.dataset.step = i);
  let timer,
    paused = reduced.matches;
  function stop() {
    clearInterval(timer);
    el.classList.remove("playing");
    play.setAttribute("aria-label", "Play demonstration");
  }
  function start() {
    stop();
    el.classList.add("playing");
    play.setAttribute("aria-label", "Pause demonstration");
    timer = setInterval(() => step((+el.dataset.step + 1) % 3), 2400);
  }
  play.onclick = () => {
    paused = el.classList.contains("playing");
    paused ? stop() : start();
  };
  $$(".demobar button[data-step]", el).forEach(
    (b) =>
      (b.onclick = () => {
        paused = true;
        stop();
        step(b.dataset.step);
      }),
  );
  new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) stop();
    else if (!paused) start();
  }).observe(el);
}
for (const form of $$(".filterbar")) {
  const input = $("input", form),
    select = $("select", form);
  const groups = $$(".catalogue"),
    count = $("output", form);
  function filter() {
    const q = input.value.toLowerCase().trim().replace(/[-–]/g, " ");
    let total = 0;
    for (const group of groups) {
      let n = 0;
      for (const link of $$(".item", group)) {
        const text = (link.textContent + " " + (link.dataset.hint || "")).toLowerCase().replace(/[-–]/g, " ");
        link.hidden = !!((select.value && select.value !== group.id) || !text.includes(q));
        if (!link.hidden) n++;
      }
      group.hidden = !n;
      total += n;
    }
    count.textContent = total ? total + " results" : "No matches";
  }
  form.onsubmit = (e) => e.preventDefault();
  form.oninput = filter;
  form.onchange = filter;
  form.onreset = () => setTimeout(filter, 1);
  function reveal(hash) {
    const section = groups.find((g) => hash === "#" + g.id);
    if (!section || !section.hidden) return;
    input.value = "";
    select.value = "";
    filter();
    section.scrollIntoView();
  }
  addEventListener("pageshow", () => {
    filter();
    reveal(location.hash);
  });
  addEventListener("hashchange", () => reveal(location.hash));
  document.addEventListener("click", (e) => {
    const link = e.target.closest("a[href]");
    if (link?.pathname === location.pathname) reveal(link.hash);
  });
}
for (const code of $$("pre")) {
  const btn = document.createElement("button");
  btn.className = "copycode";
  btn.textContent = "Copy";
  btn.setAttribute("aria-label", "Copy code");
  code.before(btn);
  btn.onclick = async () => {
    try {
      await navigator.clipboard.writeText(code.textContent);
      btn.textContent = "Copied";
    } catch {
      const range = document.createRange();
      range.selectNodeContents(code);
      getSelection().removeAllRanges();
      getSelection().addRange(range);
      btn.textContent = "Selected";
    }
    setTimeout(() => (btn.textContent = "Copy"), 1700);
  };
}
for (const box of $$(".regex-lab")) {
  const rows = JSON.parse(box.dataset.rows),
    input = $("input", box);
  function match() {
    const out = $("output", box),
      value = input.value;
    try {
      // Fixed short toy tokens only. LingSheets runs the full expression on the desktop.
      const pattern = new RegExp(value.replace(/^\(\?i\)/, ""), value.startsWith("(?i)") ? "iu" : "u");
      const hit = Object.entries(rows).filter(([v]) => pattern.test(v));
      out.textContent = hit.reduce((n, [, f]) => n + f, 0) + " of 757 tokens matched";
      for (const el of $$("span[data-token]", box))
        el.classList.toggle("hit", pattern.test(el.dataset.token));
    } catch {
      out.textContent = "Check the brackets and parentheses.";
      for (const el of $$("span[data-token]", box)) el.classList.remove("hit");
    }
  }
  input.oninput = match;
  $$("button", box).forEach(
    (btn) =>
      (btn.onclick = () => {
        input.value = btn.textContent;
        match();
      }),
  );
  match();
}
// The desktop HTML export viewer emits its own SVG. Inputs are local, build-time toy snapshots.
async function unpack(name) {
  const file = await fetch("/assets/charts/" + name + ".gz");
  if (!file.ok) throw Error("Missing " + name);
  const raw = await file.arrayBuffer();
  if (new Uint8Array(raw)[0] !== 31) return raw;
  return new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
}
let engine;
async function loadChart(fig) {
  const key = fig.dataset.plot,
    el = $(".chartview", fig),
    orbit = fig.dataset.space === "1";
  const [module, input] = await Promise.all([
    (engine ??= unpack("viewer").then((bytes) => WebAssembly.compile(bytes))),
    unpack(key),
  ]);
  let w;
  const decoder = new TextDecoder(),
    result = (ptr) => {
      const s = decoder.decode(new Uint8Array(w.memory.buffer, ptr, w.length()));
      if (s.startsWith("!")) throw Error(s);
      return s;
    };
  function render(buffer) {
    w = new WebAssembly.Instance(module).exports;
    const ptr = w.allocate(buffer.byteLength);
    new Uint8Array(w.memory.buffer, ptr, buffer.byteLength).set(new Uint8Array(buffer));
    result(w.init());
    reset();
  }
  const source = JSON.parse(decoder.decode(input));
  const rebuild = source[0].filters.length > 0;
  const label = $("img", el).alt;
  function event(op, x = 0, y = 0, z = 0) {
    const out = result(w.event(op, x, y, z));
    if (out[0] === "@") {
      $("svg", el).setAttribute("viewBox", out.slice(1));
      return;
    }
    const split = out.indexOf("\n"),
      s = JSON.parse(out.slice(0, split));
    el.innerHTML = out.slice(split + 1);
    const svg = $("svg", el);
    svg.setAttribute("viewBox", s.bounds.join(" "));
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", label);
  }
  function reset() {
    if (rebuild) event(4, 1);
    else event(0);
  }
  render(input);
  el.classList.add("active");
  $(".viewer-tools", fig).hidden = false;
  // Rebuild the plot in the same viewer when a reader changes a teaching example.
  const isLayer = key.startsWith("l") || key === "g0";
  const bins = ["g9", "g13", "g34", "g35", "g36", "g106"].includes(key);
  if (isLayer || bins) {
    const panel = document.createElement("div");
    panel.className = "plot-options";
    let check, select;
    function choice(text, values, initial, percent = false) {
      const label = document.createElement("label");
      select = document.createElement("select");
      for (const v of values) {
        const opt = document.createElement("option");
        opt.value = v;
        opt.selected = v === initial;
        opt.textContent = percent ? Math.round(100 * v) + "%" : v;
        select.append(opt);
      }
      label.append(text, select);
      panel.append(label);
    }
    if (isLayer) {
      const label = document.createElement("label");
      check = document.createElement("input");
      check.type = "checkbox";
      check.checked = true;
      label.append(check, key === "g0" ? "Show ellipses" : "Show layer");
      panel.append(label);
      const layer = source[0].spec.layers[0];
      if (layer.kind === 0) choice("Level", [0.5, 0.67, 0.75, 0.95], layer.level, true);
      if (layer.kind === 9) choice("Confidence", [0.9, 0.95, 0.99], layer.level, true);
      if ([7, 18].includes(layer.kind)) choice("Quantile", [0.25, 0.5, 0.75, 0.9], layer.level, true);
      if ([3, 10].includes(layer.kind)) choice("Span", [0.15, 0.25, 0.5, 0.75], layer.span, true);
    } else {
      const n = source[0].spec.bins;
      choice("Bins", [n / 2, n, 2 * n], n);
    }
    panel.addEventListener("change", () => {
      const example = structuredClone(source);
      const spec = example[0].spec;
      if (bins) spec.bins = +select.value;
      if (check) {
        if (select) {
          select.disabled = !check.checked;
          const layer = spec.layers[0];
          if ([3, 10].includes(layer.kind)) layer.span = +select.value;
          else layer.level = +select.value;
        }
        if (!check.checked) spec.layers = [];
      }
      render(new TextEncoder().encode(JSON.stringify(example)));
      if (!reduced.matches) el.animate([{ opacity: 0.55 }, { opacity: 1 }], { duration: 220 });
    });
    el.after(panel);
  }
  let timer, last;
  const auto = $('[data-cmd="orbit"]', fig);
  function spin(playing) {
    clearInterval(timer);
    if (!auto) return;
    auto.setAttribute("aria-pressed", String(playing));
    const txt = playing ? "Pause rotation" : "Rotate plot";
    auto.title = txt;
    auto.setAttribute("aria-label", txt);
    $("use", auto).setAttribute("href", "/assets/icons/ui.svg#" + (playing ? "pause" : "play"));
    if (playing) timer = setInterval(() => event(11, 0.008), 90);
  }
  const cmd = {
    in: () => event(1, 1.3, 0.5, 0.5),
    out: () => event(1, 1 / 1.3, 0.5, 0.5),
    reset: () => {
      event(0);
      if (rebuild) event(4, 1);
    },
    left: () => event(11, -0.06),
    right: () => event(11, 0.06),
    orbit: () => spin(auto.getAttribute("aria-pressed") !== "true"),
    next: () => event(10, 1),
    previous: () => event(10, -1),
  };
  for (const btn of $$("[data-cmd]", fig))
    btn.onclick = () => {
      if (btn !== auto) spin(false);
      cmd[btn.dataset.cmd]();
    };
  el.onpointerdown = (e) => {
    if (e.button !== 0) return;
    spin(false);
    el.setPointerCapture(e.pointerId);
    last = [e.clientX, e.clientY];
  };
  el.onpointermove = (e) => {
    if (!last || !el.hasPointerCapture(e.pointerId)) return;
    const dx = (e.clientX - last[0]) / el.clientWidth,
      dy = (e.clientY - last[1]) / el.clientHeight;
    last = [e.clientX, e.clientY];
    event(orbit && !e.shiftKey ? 11 : 9, dx, dy);
  };
  el.onlostpointercapture = () => (last = null);
  new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) spin(false);
  }).observe(fig);
  if (orbit && !reduced.matches && key === "g18") {
    spin(true);
    setTimeout(() => spin(false), 4100);
  }
}
const charts = new IntersectionObserver(
  (entries) => {
    for (const e of entries)
      if (e.isIntersecting) {
        charts.unobserve(e.target);
        loadChart(e.target).catch((err) => console.warn("Using the static chart", err));
      }
  },
  { rootMargin: "200px" },
);
$$(".chart").forEach((el) => charts.observe(el));
