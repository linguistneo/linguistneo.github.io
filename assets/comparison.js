"use strict";

// Both traces use the same axis and the same phone. Missing points break the line.
(() => {
  const box = document.querySelector("[data-tracks]");
  const tracks = JSON.parse(box.dataset.tracks);
  const [phone, measure] = box.querySelectorAll("select");
  const svg = box.querySelector("svg");
  const rows = box.querySelector("tbody");
  const summary = box.querySelector(".track-summary");
  for (const name of Object.keys(tracks)) phone.add(new Option(name));
  phone.value = "audio2_8 · UW1";
  for (const name of Object.keys(tracks[phone.value])) measure.add(new Option(name));
  const format = (v) => (v === null ? "—" : v.toFixed(6));

  function draw() {
    const pair = tracks[phone.value][measure.value];
    const [lab, praat] = pair;
    const values = pair.flat().filter((v) => v !== null);
    let total = 0, count = 0;
    rows.replaceChildren();
    lab.forEach((a, i) => {
      const b = praat[i];
      const difference = a === null || b === null ? null : a - b;
      if (difference !== null) {
        total += Math.abs(difference);
        count++;
      }
      const tr = rows.insertRow();
      for (const text of [
        (i + 1) * 10 + "%",
        format(a),
        format(b),
        format(difference),
      ]) tr.insertCell().textContent = text;
    });

    const unit = measure.value.includes("Hz") ? "Hz" : "dB";
    const mean = count ? total / count : null;
    const result = mean > 0 && mean < 0.000001 ? "< 0.000001" : format(mean);
    summary.textContent = count
      ? `${count} of ${lab.length} positions paired · Mean absolute difference ${result} ${unit}`
      : "No paired values for this interval.";

    const width = Math.max(250, svg.clientWidth);
    const height = width < 480 ? 208 : 255;
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    svg.setAttribute("aria-label", `${phone.value}, ${measure.value} over the phone. Values follow the chart.`);
    if (!values.length) {
      svg.innerHTML = '<text x="50%" y="50%" text-anchor="middle">No estimates for this interval</text>';
      return;
    }
    const min = Math.min(...values), max = Math.max(...values);
    const scale = Math.max(max - min, measure.value.includes("Hz") ? 10 : 1);
    const step = Math.pow(10, Math.floor(Math.log10(scale)) - 1);
    const top = Math.ceil((max + scale * 0.08) / step) * step;
    const bottom = Math.floor((min - scale * 0.08) / step) * step;
    const x = (i) => 49 + ((width - 72) * i) / (lab.length - 1);
    const y = (v) => 14 + ((height - 48) * (top - v)) / (top - bottom);
    const parts = [];
    for (let i = 0; i <= 4; i++) {
      const v = bottom + (i * (top - bottom)) / 4;
      parts.push(`<path d="M49 ${y(v)} H${width - 23}" stroke="#dce6e2"/>
        <text x="41" y="${y(v) + 4}" text-anchor="end">${+v.toFixed(2)}</text>`);
    }
    for (let i = 0; i < lab.length; i++) {
      if (width < 400 && i % 2 === lab.length % 2) continue;
      parts.push(`<text x="${x(i)}" y="${height - 9}" text-anchor="middle">${(i + 1) * 10}%</text>`);
    }
    pair.forEach((points, series) => {
      const path = points.map((v, i) =>
        v === null ? "" : `${i && points[i - 1] !== null ? "L" : "M"}${x(i)} ${y(v)}`,
      ).join(" ");
      parts.push(`<g class="${series ? "pma" : "lab"}" stroke="currentColor">
        <path d="${path}" fill="none" stroke-width="2" stroke-dasharray="${series ? "5 4" : "none"}"/>`);
      points.forEach((v, i) => {
        if (v === null) return;
        const title = `${series ? "Praat Mass Analyzer" : "AcousticsLab"} · ${(i + 1) * 10}% · ${format(v)}`;
        parts.push(`<circle cx="${x(i)}" cy="${y(v)}" r="${series ? 5.5 : 3.5}"
          fill="${series ? "none" : "currentColor"}" stroke-width="1.7"><title>${title}</title></circle>`);
      });
      parts.push("</g>");
    });
    svg.innerHTML = parts.join("");
  }
  box.hidden = false;
  phone.onchange = measure.onchange = draw;
  new ResizeObserver(draw).observe(svg);
  draw();
})();
