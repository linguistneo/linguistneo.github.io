// Pre-render silent, script-free fallbacks with the same Rust viewer used in the browser.
const fs = require("node:fs"),
  { gunzipSync } = require("node:zlib"),
  sharp = require("sharp");
const dir = "assets/charts/";
const engine = new WebAssembly.Module(gunzipSync(fs.readFileSync(dir + "viewer.gz")));
const meta = require("./plots.json");
(async () => {
  for (const id of Object.keys(meta)) {
    try {
      const wasm = new WebAssembly.Instance(engine).exports;
      const read = (p) => Buffer.from(wasm.memory.buffer, p, wasm.length()).toString();
      const input = gunzipSync(fs.readFileSync(dir + id + ".gz"));
      const plot = JSON.parse(input)[0];
      const ptr = wasm.allocate(input.length);
      new Uint8Array(wasm.memory.buffer, ptr, input.length).set(input);
      let s = read(wasm.init());
      if (s[0] == "!") throw new Error(s);
      s = read(wasm.event(plot.filters.length ? 4 : 0, 1, 0, 0));
      if (s[0] == "!") throw new Error(s);
      const svg = s.slice(s.indexOf("\n") + 1);
      if (!svg.includes("<svg") || /NaN|Infinity/.test(svg)) throw new Error(svg.slice(0, 120));
      await sharp(Buffer.from(svg))
        .resize(960, 600)
        .webp({ quality: 90 })
        .toFile(dir + id + ".webp");
    } catch (e) {
      console.log(id, e.message);
      process.exitCode = 1;
    }
  }
})();
