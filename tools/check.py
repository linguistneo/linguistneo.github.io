"""Check the generated site offline, including anchors, data links and chart payloads."""

import gzip
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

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
    if doc.xpath("//audio|//video[not(@muted)]|//img[not(@alt)]"):
        problems.append((path, "unexpected audio or missing alt text"))
    if re.search(r'<!--component|class="math (?:inline|display)"|<p>\||\$\$', raw):
        problems.append((path, "unprocessed Markdown"))
    math += len(doc.xpath("//math"))
    for href in doc.xpath("//@href | //@src"):
        parts = urlsplit(href)
        if parts.scheme in ("https", "http", "mailto"):
            continue
        dest = unquote(parts.path) or path
        seen_links[dest, unquote(parts.fragment)].add(path)
    charts.update(doc.xpath("//@data-plot"))

for path, *_ in json.loads((root / "assets/search.json").read_text()):
    seen_links[path, ""].add("search index")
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

for group, n in [("graphs", 117), ("layers", 22), ("methods", 82)]:
    actual = sum(f"/{group}/" in p for p in pages)
    if actual != n:
        problems.append((group, actual, "expected", n))
if charts != set(json.loads((root / "tools/plots.json").read_text())):
    problems.append(("charts and manifest disagree",))
for key in charts:
    payload = json.loads(gzip.decompress((root / f"assets/charts/{key}.gz").read_bytes()))
    if not payload or not (root / f"assets/charts/{key}.webp").is_file():
        problems.append((key, "missing plot or preview"))
if not gzip.decompress((root / "assets/charts/viewer.gz").read_bytes()).startswith(b"\0asm"):
    problems.append(("bad viewer",))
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
