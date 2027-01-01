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
    if (!ranking.length) list.textContent = "No matches. Try a chapter name or menu command.";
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
        pages = await (await fetch(search.dataset.index || "/assets/search.json")).json();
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
// A capture keeps the full window at its native aspect ratio. Moving the figure
// preserves the current demonstration frame and playback state in the dialog.
for (const fig of $$(".demo,.capture")) {
  const screen = $(".screen", fig),
    button = $(".expand", fig);
  const open = () => {
    if (fig.closest("dialog")) return;
    const box = document.createElement("dialog"),
      placeholder = document.createElement("div");
    box.className = "enlarged";
    box.setAttribute("aria-label", $("img", fig).alt);
    box.innerHTML =
      '<div><button type="button" class="scale">Actual size</button><button type="button" class="close">Close ×</button></div><div class="viewport"></div>';
    placeholder.style.height = fig.offsetHeight + "px";
    fig.replaceWith(placeholder);
    $(".viewport", box).append(fig);
    document.body.append(box);
    $(".scale", box).onclick = (e) => {
      e.target.textContent = box.classList.toggle("native") ? "Fit view" : "Actual size";
    };
    $(".close", box).onclick = () => box.close();
    box.onclick = (e) => {
      if (e.target === box) box.close();
    };
    box.onclose = () => {
      placeholder.replaceWith(fig);
      box.remove();
      button.focus({ preventScroll: true });
    };
    box.showModal();
    if (innerWidth < 700) $(".scale", box).click();
  };
  button.onclick = open;
  screen.onclick = () => {
    if (!fig.closest("dialog")) open();
  };
}
for (const gallery of $$(".gallery-view")) {
  const choices = $$("button[data-view]", gallery);
  for (const choice of choices)
    choice.onclick = () => {
      choices.forEach((b) => b.setAttribute("aria-pressed", String(b === choice)));
      const img = $("img", gallery);
      img.src = `/assets/interface/${choice.dataset.view}.webp`;
      img.alt = $("figcaption span", gallery).textContent = choice.dataset.caption;
    };
}
for (const el of $$(".demo")) {
  const steps = JSON.parse(el.dataset.steps),
    img = $("img", el),
    cursor = $(".pointer", el);
  const play = $("[data-play]", el),
    caption = $(".demobar span", el),
    count = $("small", el);
  const w = +img.getAttribute("width"),
    h = +img.getAttribute("height");
  const frame = (i, j = 0) => "/assets/interface/" + el.dataset.demo + "-" + i + (j ? "-" + j : "") + ".webp";
  const cache = new Map();
  let visible = false,
    paused = reduced.matches,
    current = 0,
    animation,
    lastTime = 0,
    elapsed = 0,
    part = 0;
  function preload(index) {
    const n = steps[index][4];
    for (let j = n ? 1 : 0; j <= n; j++) {
      const url = frame(index, j);
      if (cache.has(url)) continue;
      const image = new Image();
      cache.set(url, image);
      image.src = url;
    }
  }
  function point(x, y) {
    cursor.style.left = (x / w) * 100 + "%";
    cursor.style.top = (y / h) * 100 + "%";
  }
  function show(index, j = 0) {
    const [text, action, x, y, n] = steps[index];
    current = index;
    const url = frame(index, j || n);
    if (img.getAttribute("src") !== url) img.src = url;
    el.dataset.step = String(index);
    count.textContent = index + 1 + " / " + steps.length;
    caption.textContent = text;
    img.alt = steps[0][0] + (index ? " " + text : "");
    point(x, y);
    cursor.dataset.action = action;
    cursor.classList.toggle("down", action === "hold");
    if (["click", "right", "hold"].includes(action) && !reduced.matches) {
      cursor.animate(
        [{ transform: "scale(1)" }, { transform: "scale(.79)", offset: 0.22 }, { transform: "scale(1)" }],
        { duration: 300 },
      );
      cursor.animate(
        [
          { opacity: 1, transform: "scale(.35)" },
          { opacity: 0, transform: "scale(1.75)" },
        ],
        { duration: 550, pseudoElement: "::after", easing: "ease-out" },
      );
    }
  }
  // Move to the egui hit point, then show the result. Drag frames follow
  // the actual capture sequence, including LingBlocks' spring settling time.
  function tick(now) {
    animation = requestAnimationFrame(tick);
    elapsed += Math.min(60, now - (lastTime || now));
    lastTime = now;
    const [, , x, y] = steps[current],
      next = (current + 1) % steps.length;
    const [text, action, tx, ty, n] = steps[next];
    const hold =
      current === steps.length - 1
        ? 3050
        : current === 0
          ? 1350
          : action === "drag"
            ? 260
            : action === "pause"
              ? 200
              : 1680;
    if (elapsed < hold) return;
    const url = frame(next, n ? 1 : 0);
    const ready = cache.get(url);
    if (!ready?.complete) {
      preload(next);
      elapsed = hold;
      return;
    }
    const ms =
      action === "drag"
        ? n * 36
        : action === "start" || action === "pause"
          ? 0
          : action === "key" || action === "type"
            ? 220
            : 660;
    const t = ms ? Math.min(1, (elapsed - hold) / ms) : 1;
    if (n) {
      const j = Math.max(1, Math.ceil(t * n));
      if (!cache.get(frame(next, j))?.complete) {
        elapsed = hold + (ms * (j - 1)) / n;
        return;
      }
      if (j !== part) {
        img.src = frame(next, j);
        part = j;
      }
      const k = Math.min(1, j / (el.dataset.demo === "blocks" ? 25 : n));
      point(x + (tx - x) * k, y + (ty - y) * k);
    } else if (t < 1) {
      const k = t * t * (3 - 2 * t);
      point(x + (tx - x) * k, y + (ty - y) * k);
      caption.textContent = text;
    }
    if (t === 1) {
      show(next);
      elapsed = part = 0;
      preload((next + 1) % steps.length);
      if (steps[(next + 2) % steps.length][4]) preload((next + 2) % steps.length);
    }
  }
  function update() {
    cancelAnimationFrame(animation);
    lastTime = 0;
    const active = visible && !paused && !document.hidden;
    el.classList.toggle("playing", active);
    play.setAttribute("aria-label", active ? "Pause demonstration" : "Play demonstration");
    if (active) {
      preload((current + 1) % steps.length);
      animation = requestAnimationFrame(tick);
    } else if (!visible) cache.clear();
  }
  play.onclick = () => {
    paused = !paused;
    update();
  };
  for (const button of $$("[data-delta]", el))
    button.onclick = () => {
      paused = true;
      update();
      elapsed = part = 0;
      show((current + Number(button.dataset.delta) + steps.length) % steps.length);
    };
  point(...steps[0].slice(2, 4));
  document.addEventListener("visibilitychange", update);
  reduced.addEventListener("change", () => {
    paused = reduced.matches;
    update();
  });
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    update();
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
