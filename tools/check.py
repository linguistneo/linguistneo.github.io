"""Check the generated site offline, including anchors, data links and chart payloads."""

import csv
import gzip
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from lxml import etree, html

root = Path(__file__).resolve().parents[1]
pages = {"/": root / "index.html"}
for section in ["lingsheets", "lingwrite", "acousticslab"]:
    for file in (root / section).rglob("index.html"):
        pages["/" + file.parent.relative_to(root).as_posix() + "/"] = file
ids = {}
problems = []
seen_links = defaultdict(set)
charts = set()
methods = set()
recordings = set()
motions = json.loads((root / "tools/capture/motion.json").read_text())
math = 0
for path, file in pages.items():
    raw = file.read_text()
    doc = html.fromstring(raw)
    names = Counter(doc.xpath("//*[@id]/@id"))
    ids[path] = set(names)
    for name, n in names.items():
        if n > 1:
            problems.append((path, "duplicate id", name))
    if doc.xpath("//article/pre | //article/table | //article/h2 | //article//table[@style]"):
        problems.append((path, "unwrapped content"))
    if len(doc.xpath("//h1")) != 1 or not doc.xpath("//title"):
        problems.append((path, "heading or title"))
    if doc.xpath("//img[not(@alt)]"):
        problems.append((path, "missing alt text"))
    if re.search(r'<!--component|class="math (?:inline|display)"|<p>\||\$\$', raw):
        problems.append((path, "unprocessed Markdown"))
    math += len(doc.xpath("//math"))
    if doc.xpath("//video|//audio"):
        problems.append((path, "unexpected media player"))
    for url in doc.xpath("//@href[starts-with(.,'https://github.com/linguistneo')]"):
        if url != "https://github.com/linguistneo/releases":
            problems.append((path, "outdated product link", url))
    for key in doc.xpath("//@data-view"):
        seen_links["/assets/interface/" + key + ".webp", ""].add(path)
    for key in doc.xpath("//@data-demo"):
        recordings.add(key)
        w, h, steps = motions[key]
        for n, (_, action, x, y, count) in enumerate(steps):
            if not (0 <= x < w and 0 <= y < h):
                problems.append((path, key, "pointer outside window", n))
            stem = f"/assets/interface/{key}-{n}"
            for frame in range(1, count + 1) if count else [0]:
                seen_links[stem + (f"-{frame}" if frame else "") + ".webp", ""].add(path)
    if "/methods/" in path and not path.endswith("/count-regression-poisson-and-negative-binomial/"):
        methods.add(path)
        if doc.xpath("//article//h2/text()") != ["Inputs", "Output", "Calculation"] or not doc.xpath(
            "//article//math"
        ):
            problems.append((path, "missing method details"))
        if not doc.xpath(
            '//article//img[starts-with(@src,"/assets/interface/s") or starts-with(@src,"/assets/interface/variables")]'
        ) or not doc.xpath('//article//img[starts-with(@src,"/assets/interface/o")]'):
            problems.append((path, "missing method interface"))
    for plot in doc.xpath("//article//@data-plot"):
        if any(p in path for p in ["/graphs/", "/layers/"]) and not doc.xpath(
            f'//article//img[@src="/assets/interface/{plot}.webp"]'
        ):
            problems.append((path, "missing native graph editor"))
    for href in doc.xpath("//@href | //@src"):
        parts = urlsplit(href)
        if parts.scheme in ("https", "http", "mailto"):
            continue
        dest = unquote(parts.path) or path
        seen_links[dest, unquote(parts.fragment)].add(path)
    charts.update(doc.xpath("//@data-plot"))

for app, index in [("lingsheets", "search.json"), ("lingwrite", "lingwrite-search.json"),
                   ("acousticslab", "acousticslab-search.json")]:
    urls = [entry[0] for entry in json.loads((root / "assets" / index).read_text())]
    prefix = f"/{app}/"
    expected = {p for p in pages if p.startswith(prefix)}
    expected.discard("/lingsheets/documentation/statistics/methods/count-regression-poisson-and-negative-binomial/")
    if len(urls) != len(set(urls)) or set(urls) != expected:
        problems.append((index, "duplicate, missing or extra search entries", set(urls) ^ expected))
    for path in urls:
        seen_links[path, ""].add(index)
    for path in (prefix, prefix + "documentation/"):
        seen_links[path, ""].add(index)

for (dest, anchor), origins in seen_links.items():
    file = root / dest.lstrip("/")
    if dest.endswith(".svg") and file.is_file() and dest not in ids:
        ids[dest] = set(etree.parse(str(file)).xpath("//@id"))
    if (
        not dest.startswith("/")
        or ".." in dest.split("/")
        or not (dest in pages or file.is_file())
        or (anchor and anchor not in ids.get(dest, set()))
    ):
        problems.append((min(origins), "missing link", dest + ("#" + anchor if anchor else "")))

for group, n in [("graphs", 117), ("layers", 22), ("methods", 108)]:
    actual = len(methods) if group == "methods" else sum(f"/{group}/" in p for p in pages)
    if actual != n:
        problems.append((group, actual, "expected", n))
if recordings != motions.keys():
    problems.append(("missing demonstrations", recordings ^ motions.keys()))
if charts != set(json.loads((root / "tools/plots.json").read_text())):
    problems.append(("charts and manifest disagree",))
for key in charts:
    payload = json.loads(gzip.decompress((root / f"assets/charts/{key}.gz").read_bytes()))
    if not payload or not (root / f"assets/charts/{key}.webp").is_file():
        problems.append((key, "missing plot or preview"))
if not gzip.decompress((root / "assets/charts/viewer.gz").read_bytes()).startswith(b"\0asm"):
    problems.append(("bad viewer",))
subprocess.run([sys.executable, root / "tools/validate_acousticslab.py", "--check"], check=True)
subprocess.run([sys.executable, root / "tools/benchmark_data.py"], check=True)

# Keep the accuracy statements tied to the archived finite pairs, including
# shared unvoiced positions. A reproducible archive can still be the wrong build.
data = root / "assets/data/acousticslab"
with (data / "comparison.csv").open() as stream:
    measures = {(row["dataset"], row["measure"]): row for row in csv.DictReader(stream)}
with ZipFile(data / "validation.zip") as archive:
    for row in csv.DictReader(archive.read("recorded-midpoints.csv").decode().splitlines()):
        measures[row["dataset"], row["measure"]] = row
for dataset, key, n, pairs, limit in [
    ("recorded", "f0", 162, 81, 0.01),
    *(("recorded", f"f{i}", 162, 162, 0.01) for i in range(1, 4)),
    *(("synthetic", f"f{i}", 108, 108, 0.00005) for i in range(6)),
    *(("recorded_vowels", f"f{i}_50", 9, 9, 0.0002) for i in range(1, 4)),
]:
    row = measures[dataset, key]
    counts = tuple(int(row[k]) for k in ("total", "paired", "lab_only", "pma_only"))
    if counts != (n, pairs, 0, 0) or not float(row["max_absolute"]) < limit:
        problems.append(("AcousticsLab", dataset, key, "review accuracy statement and paired counts"))
    if dataset == "recorded" and not float(row["mean_absolute"]) < 0.0002:
        problems.append(("AcousticsLab", dataset, key, "review mean absolute difference"))

# A lossy encode at this resolution still makes thin IPA marks hard to read.
for shot in (root / "assets/interface").glob("lw-*.webp"):
    with shot.open("rb") as stream:
        if stream.read(16)[8:] != b"WEBPVP8L":
            problems.append((shot.name, "expected lossless LingWrite window capture"))

for video in (root / "assets/media").glob("*.mp4"):
    streams = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", str(video)]
    )
    if streams.strip():
        problems.append((video.name, "contains audio"))
print(
    f"Checked {len(pages)} pages, {len(seen_links)} link destinations, {len(charts)} plots and {math} formulas."
)
for problem in problems:
    print(*problem)
if problems:
    raise SystemExit(f"{len(problems)} issues")
