"""Compile ordinary, deep-linkable pages. No runtime server or GitHub API needed."""

import hashlib
import html
import json
import re
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from html import escape as esc
from pathlib import Path

from catalog import root, slug
from chapters import gallery, nav, pages, refs, sequence
import acousticslab
import lingwrite
from ui import (
    docs,
    emit,
    git,
    graph,
    home,
    ico,
    lab_perf,
    ls,
    overview,
    perf,
    product_for,
    products,
    references,
    sheets,
    statistics,
)

cache = root / ".cache/pandoc"
cache.mkdir(exist_ok=True, parents=True)


def markdown(s):
    if not s:
        return ""
    s = re.sub(r"\b[A-Z]+ vowels\b", "Vowels", s)
    s = re.sub(r"bundled [A-Z]+ sample", "bundled vowel sample", s)
    # Keep raw visual components independent of Markdown parsing and heading IDs.
    s = re.sub(r"{\\rm ([\w ]+)}", r"{\\mathrm{\1}}", s)
    components = []

    def stash(m):
        components.append(m[0])
        return "\n\n<!--component" + str(len(components) - 1) + "-->\n\n"

    s = re.sub(r"^<(?:div|figure|a)\b.*?(?=\n\s*\n|\Z)", stash, s, flags=re.M | re.S)
    # Markdown math cells can contain literal pipes. Pandoc handles the ordinary tables.
    cmd = [
        "pandoc",
        "--from=markdown+tex_math_dollars+pipe_tables-smart-implicit_figures-markdown_in_html_blocks",
        "--mathml",
        "--no-highlight",
        "--wrap=none",
        "-t",
        "html5",
    ]
    outfile = cache / (hashlib.sha256((s + str(cmd)).encode()).hexdigest() + ".html")
    if not outfile.exists():
        res = subprocess.run(cmd, text=True, input=s, stdout=subprocess.PIPE, check=True)
        outfile.write_text(res.stdout)
    out = outfile.read_text()
    out = re.sub(r"<colgroup>.*?</colgroup>", "", out, flags=re.S)
    out = re.sub(r"<table\b[^>]*>", '<div class="tablewrap"><table>', out).replace(
        "</table>", "</table></div>"
    )
    for i, el in enumerate(components):
        out = out.replace(f"<!--component{i}-->", el)
    return out


def plain(txt):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", txt)).split())


def name(p):
    return pages[p]["title"]


def link(p, cls="", ic=""):
    return f'<a class="{cls}" href="{p}">{ico(ic) if ic else ""}{esc(name(p))}</a>'


def navlinks(path):
    def active(p):
        return 'aria-current="page"' if p == path else ""

    def row(p, ic):
        return f'<a href="{p}" {active(p)}>{ico(ic)}{esc(name(p))}</a>'

    app = product_for(path)
    group = pages[path]["group"]
    b = (
        f'''<button class="show-nav" aria-controls="chapters" aria-expanded="false">{ico("panel-left")} Browse chapters {ico("chevron-down")}</button><aside id="chapters"><nav aria-label="Chapters"><a href="{app.url}">{ico("house")}{app.name} overview</a><div class="navheading">Documentation</div>'''
        + row(app.docs, "book-open")
    )
    for p in nav[app.docs]:
        if p == app.extra:
            continue  # The sidebar already lists the reference below the chapter groups.
        ic = pages[p]["icon"]
        op = p in (path, group)
        b += f'''<details {"open" if op else ""}><summary><a {active(p)} href="{p}">{ico(ic)}{esc(name(p))}</a>{ico("chevron-down")}</summary><div>'''
        if p in gallery:
            label = "Graph gallery" if p == graph else "Method finder"
            b += f'<a href="{p}#catalog">{label}</a>'
            if p == graph:
                b += f'<a href="{graph}#statistical-layers">Statistical layers</a><a href="{graph}#marks-guides">Marks &amp; guides</a>'
        if op and "family" in pages[path]:
            b += link(path, "current")
        for c in [] if p == statistics and path in sequence[statistics] else nav[p]:
            b += f'<a {active(c)} href="{c}">{esc(name(c))}</a>'
        b += "</div></details>"
    b += f'<div class="navheading">{app.reference if app == sheets else "Reference"}</div>'
    for url, _, icon in references(app):
        b += row(url, icon)
        for p in nav.get(url, []):
            b += f'<a class="indent" href="{p}" {active(p)}>{esc(name(p))}</a>'
    b += f'<div class="version">{app.name} {app.version}</div></nav></aside>'
    return b


def entries(p):
    isgraph = p == graph
    labels = (
        ["Graph gallery", "graphs, layers or guides", "Search graphs and layers"]
        if isgraph
        else ["Method finder", "methods", "Search methods and tests"]
    )
    groups = defaultdict(list)
    for label, target, key in gallery[p]:
        groups[label].append((target, key))
    options = "".join(f'<option value="{slug(l)}">{esc(l)}</option>' for l in groups)
    out = f'''<h2 id="catalog">{labels[0]}</h2><form class="filterbar"><label>{ico("search")}<input type="search" placeholder="{labels[2]}" aria-label="{labels[2]}"></label><select aria-label="Family"><option value="">All families</option>{options}</select><button type="reset">Clear</button><output></output></form>'''
    for l, items in groups.items():
        out += f'<section class="catalogue" id="{slug(l)}"><h3>{esc(l)} <small>{len(items)}</small></h3><div class="{"tiles" if isgraph else "methods"}">'
        for item, k in items:
            extra = (
                f'<img alt="" loading="lazy" width="960" height="600" src="/assets/charts/{k}.webp">'
                if isgraph
                else ""
            )
            text = "" if isgraph else f"<small>{esc(pages[item]['lead'])}</small>"
            hint = pages[item]["words"] + " " + pages[item]["lead"]
            out += f'<a class="item" href="{item}" data-hint="{esc(hint)}">{extra}<span>{esc(name(item))}{ico("arrow-up-right")}</span>{text}</a>'
        out += "</div></section>"
    return out


def hub(p):
    app = product_for(p)
    if p == app.docs:
        out = pages[p]["quick"]
        out += '<h2>Chapters</h2><div class="sectionlist">'
        for url in nav[p]:
            title, ic, desc = (pages[url][k] for k in ("title", "icon", "lead"))
            out += f'<a href="{url}">{ico(ic)}<div><strong>{esc(title)}</strong><p>{desc}</p></div>{ico("chevron-right")}</a>'
        return out + "</div>"
    if p not in nav:
        return ""
    if p in gallery:
        if p == statistics:
            return entries(p) + '<h2 id="guides">Reference guides</h2>' + guide_list(p)
        paths = nav[p]
        short = paths[:4]
        out = (
            '<div class="chiplinks">'
            + "".join(link(x) for x in short)
            + f'<a href="#guides">All guides {ico("chevron-down")}</a></div>'
        )
        out += '<p>Each example includes the graph editor, an interactive plot and a downloadable CSV. Jump to <a href="#statistical-layers">statistical layers</a> or <a href="#marks-guides">marks and guides</a>.</p>'
        return out + entries(p) + '<h2 id="guides">All guides</h2>' + guide_list(p)
    return ("<h2>More on performance</h2>" if p in (perf, lab_perf) else "") + guide_list(p)


def guide_list(p):
    out = '<div class="sectionlist lessons">'
    for i, c in enumerate(nav[p], 1):
        out += f'<a href="{c}"><span>{i:02}</span><div><strong>{esc(name(c))}</strong><p>{esc(pages[c]["lead"])}</p></div>{ico("chevron-right")}</a>'
    return out + "</div>"


def neighbors(p):
    g = pages[p]["group"]
    if g == statistics and p in sequence[g]:
        return f'<nav class="neighbors"><a href="{statistics}#catalog">{ico("arrow-left")} Method finder</a></nav>'
    paths = sequence[g] if p in sequence[g] else nav.get(g, [])
    if p not in paths:
        return ""
    j = paths.index(p)
    prev = paths[j - 1] if j else g
    nxt = paths[j + 1] if j + 1 < len(paths) else g
    return f'<nav class="neighbors"><a href="{prev}"><small>Previous</small>{ico("arrow-left")} {esc(name(prev))}</a><a href="{nxt}"><small>{"Next" if nxt != g else "Back to"}</small>{esc(name(nxt))} {ico("arrow-right")}</a></nav>'


def layout(path, info, body):
    g = info["group"]
    family = info.get("family")
    app = product_for(path)
    crumbs = f'<a href="{app.url}">{app.name}</a>'
    reference_urls = {url for url, _, _ in references(app)}
    if g == app.docs or (path != app.docs and path not in reference_urls and g not in reference_urls):
        crumbs += ico("chevron-right") + link(app.docs)
    if g and g != app.docs:
        crumbs += ico("chevron-right") + link(g)
    if family and g != statistics:
        crumbs += ico("chevron-right") + f'<a href="{g}#{slug(family)}">{esc(family)}</a>'
    lead = esc(info["lead"])
    title = esc(info["title"])
    outline = re.findall(r'<h[23] id="([^"]+)">(.*?)</h[23]>', body, flags=re.S)
    toc = ""
    if len(outline) >= 4:
        only2 = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body, flags=re.S)
        if len(only2) > 3:
            outline = only2
        toc = (
            '<details class="toc"><summary>On this page</summary>'
            + "".join(f'<a href="#{i}">{esc(plain(t))}</a>' for i, t in outline)
            + "</details>"
        )
    out = f'<div class="docs-layout">{navlinks(path)}<article><div class="crumbs">{crumbs}</div><h1>{title}</h1><p class="lede">{lead}</p>{toc}<div class="prose">{body}{hub(path)}</div>{neighbors(path)}</article></div>'
    return out


def rewrite(a, here):
    href = html.unescape(a[1])
    if href.lower().startswith("https://github.com/linguistneo"):
        return f'href="{git}"'
    if href.startswith(("http:", "https:", "mailto:", "/")):
        return a[0]
    file, _, fragment = href.partition("#")
    if not file:
        target = here
    elif file.endswith("README.md"):
        target = ls
    elif file.endswith(".md") and Path(file).stem in refs:
        target = refs[Path(file).stem]
    elif file.startswith("../benchmarks/") and (root / "assets/data" / Path(file).name).exists():
        target = "/assets/data/" + Path(file).name
    elif file.endswith("_vowels_sample.csv"):
        target = "/assets/data/vowels.csv"
    else:
        target = git
    if fragment:
        bare = re.sub("^16[a-f]--", "", fragment)
        if not file and bare not in ids[here]:
            target = next(
                (
                    refs[f]
                    for f in ["STATISTICS", "DATA", "GRAPHS", "CLASSICAL", "GUIDE"]
                    if bare in ids[refs[f]]
                ),
                here,
            )
        if bare in ids.get(target, []):
            target += "#" + bare
        elif target.startswith("https://") and target != git:
            target += "#" + fragment
        elif target in ids:
            found = next((i for i in ids[target] if slug(i) == slug(bare)), None)
            if found:
                target += "#" + found
    return 'href="' + esc(target) + '"'


def build():
    home()
    overview()
    lingwrite.overview()
    acousticslab.overview()
    with ThreadPoolExecutor(max_workers=4) as pool:
        rendered = dict(zip(pages, pool.map(markdown, [a["body"] for a in pages.values()])))
    global ids
    ids = {p: re.findall(' id="([^"]+)"', s) for p, s in rendered.items()}
    search = {app: [[app.url, app.name, "Overview", "download"]] for app in products}
    search[sheets] = [
        [ls, "LingSheets", "Overview", "download"],
        [docs, "Documentation", "Overview", "chapters"],
        [perf, "Performance", "Benchmarks", "CPU speed peak RSS memory"],
    ]
    for url, info in pages.items():
        body = re.sub(r'href="([^"]+)"', lambda m: rewrite(m, url), rendered[url])
        app = product_for(url)
        emit(url, info["title"] + " · " + app.name, info["lead"], layout(url, info, body))
        if not info["group"] and app != sheets:
            search[app].append([url, name(url), "Overview", info["lead"] + " " + plain(body)])
        if info["group"]:
            search[app].append(
                [
                    url,
                    name(url),
                    name(info["group"]) + (" · " + info["family"] if "family" in info else ""),
                    info["lead"]
                    + " "
                    + info["words"]
                    + " "
                    + " ".join(plain(t) for t in re.findall(r"<h[234].*?>(.*?)</h[234]>", body))
                    + " "
                    + (plain(body)[:450] if app == sheets else plain(body)),
                ]
            )
    # Keep existing bookmarks to the former combined count-model page useful.
    former = statistics + "methods/count-regression-poisson-and-negative-binomial/"
    choices = "".join(
        link(url)
        for family, url, key in gallery[statistics]
        if key in {"s9", "s103", "s104", "s105", "s106", "s107"}
    )
    emit(
        former,
        "Count regression · LingSheets",
        "Choose the fitted count distribution.",
        f'<div class="wrap productpage"><h1>Count regression</h1><p>Choose the distribution shown under Count family.</p><div class="chiplinks">{choices}</div></div>',
    )
    for app, entries in search.items():
        (root / "assets" / app.index).write_text(
            json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + "\n"
        )
    print(len(pages) + len(products) + 2, "routes built")


if __name__ == "__main__":
    build()
