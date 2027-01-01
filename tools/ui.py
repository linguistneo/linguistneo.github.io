import json
from html import escape as esc

from catalog import kinds, layers, root
from illustrations import sample
from scipy import stats

site = "Neolinguistics"
ls = "/lingsheets/"
docs = ls + "documentation/"
perf = ls + "performance/"
git = "https://github.com/linguistneo/releases"
graph = docs + "graphing/"
statistics = docs + "statistics/"
sections = {
    "basic-operations": (
        "Basic operations",
        "table-2",
        "Open a spreadsheet, work with cells and save a copy.",
    ),
    "data-and-filtering": (
        "Data and filtering",
        "filter",
        "Select observations, match text, join tables and reshape tracks.",
    ),
    "lingblocks": ("LingBlocks", "workflow", "Inspect a workflow, replay edits and export Rust."),
    "sharing": ("Sharing", "share-2", "Host a worksheet and control who can change it."),
    "graphing": ("Graphing", "chart-scatter", "Browse 117 graphs, statistical layers and visual guides."),
    "statistics": ("Statistics", "sigma", "Choose a test, fit a model and read the results."),
    "configuration": (
        "Configuration",
        "settings-2",
        "Arrange the workspace and set project folders and defaults.",
    ),
}


def ico(name):
    return f'<svg class="ico" aria-hidden="true"><use href="/assets/icons/ui.svg#{name}"/></svg>'


github = '<svg viewBox="0 0 24 24" class="gh" aria-hidden="true" fill="currentColor"><path d="M12 .6a11.6 11.6 0 0 0-3.7 22.6c.6.1.8-.3.8-.6v-2.3c-3.3.7-4-1.4-4-1.4-.5-1.3-1.3-1.7-1.3-1.7-1.1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1 1.8 2.7 1.3 3.4 1 .1-.8.4-1.3.8-1.6-2.6-.3-5.4-1.3-5.4-5.8 0-1.3.5-2.3 1.2-3.2-.1-.3-.5-1.5.2-3.2 0 0 1-.3 3.3 1.2a11 11 0 0 1 6 0c2.3-1.5 3.2-1.2 3.2-1.2.7 1.7.3 2.9.2 3.2.8.9 1.3 1.9 1.3 3.2 0 4.5-2.8 5.5-5.4 5.8.4.4.8 1.1.8 2.2v3.3c0 .3.3.7.8.6A11.6 11.6 0 0 0 12 .6Z"/></svg>'


def icon(n):
    return f'<img class="appicon" alt="" width="56" height="56" src="/assets/icons/{n}.png">'


mark = (root / "assets/icons/site.svg").read_text().strip()
brand = f'<a class="brand" href="/">{mark}{site}</a>'


def btn(url, txt, ic="arrow-right", style="solid"):
    return f'<a href="{url}" class="button {style}">{txt}{ico(ic)}</a>'


def header(path):
    fine = path.startswith(ls)
    out = '<header><div class="wrap mainnav">' + brand + '<nav id="primary" aria-label="Main">'
    for l, h in [
        ("Home", "/"),
        ("LingSheets", ls),
        ("LingWrite", "/lingwrite/"),
        ("AcousticsLab", "/acousticslab/"),
    ]:
        cur = ' aria-current="page"' if h == path or h != "/" and path.startswith(h) else ""
        out += f'<a href="{h}"{cur}>{l}</a>'
    out += f'</nav><a class="github" href="{git}">{github}GitHub{ico("arrow-up-right")}</a><button aria-label="Menu" aria-expanded="false" aria-controls="primary" class="nav-trigger">{ico("menu")}</button></div></header>'
    if fine:
        out += f'<div class="sub"><div class="wrap"><a href="{ls}" class="product">{icon("LingSheets")}LingSheets</a><nav aria-label="LingSheets">'
        for l, h in [("Overview", ls), ("Documentation", docs), ("Performance", perf)]:
            cur = ' aria-current="page"' if h == path or h != ls and path.startswith(h) else ""
            out += f'<a href="{h}"{cur}>{l}</a>'
        out += f'</nav><button class="search" aria-label="Search documentation" aria-haspopup="dialog">{ico("search")}<span>Search docs</span><kbd>/</kbd></button></div></div><dialog id="searchbox"><form method="dialog"><label>{ico("search")}<input type="search" autofocus autocomplete="off" aria-label="Search LingSheets" placeholder="Search LingSheets…"></label><button aria-label="Close search">{ico("x")}</button></form><div id="matches"></div></dialog>'
    return out


def emit(path, title, summary, body):
    dest = root / path.strip("/")
    dest.mkdir(parents=True, exist_ok=True)
    favicon = (
        "site"
        if path == "/"
        else next(
            (
                n
                for n in ["LingSheets", "LingWrite", "AcousticsLab"]
                if path.startswith("/" + n.lower() + "/")
            ),
            "site",
        )
    )
    ico_path = favicon + (".svg" if favicon == "site" else ".png")
    (dest / "index.html").write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · {site}</title><meta name="description" content="{esc(summary)}"><meta name="theme-color" content="#0a473a">
<link rel="icon" href="/assets/icons/{ico_path}"><link rel="preload" href="/assets/fonts/dm-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css"><script src="/assets/site.js" defer></script></head>
<body><a class="skip" href="#main">Skip to content</a>{header(path)}<main id="main">{body}</main>
<footer><div class="wrap">{brand}<a href="{docs}">Documentation</a><a href="{perf}">Performance</a><a href="{git}">{github} GitHub</a></div></footer></body></html>''')


def window():
    return '<img class="appwindow" fetchpriority="high" src="/assets/interface/hero.webp" width="1220" height="826" alt="A LingSheets workbook and the graph viewer showing a vowel plot grouped by phoneme.">'


def home():
    body = f'''<div class="wrap landing"><div class="intro"><h1>Tools for <em>[lɪŋgwɪsts]</em></h1></div>
    <section class="feature"><div class="feature-copy">{icon("LingSheets")}<h2>LingSheets</h2>
    <p>Explore language data, run statistical tests, and create publication-ready graphs in one spreadsheet.</p>
    <div class="actions">{btn(ls, "Explore LingSheets", "arrow-right", "mint")}<a class="lightlink" href="{docs}">{ico("book-open")}Documentation</a></div></div>
    {window()}</section>
    <div class="duo">{little("LingWrite", "Write in IPA, draw syntax trees, and format interlinear glosses.", "tree")}{little("AcousticsLab", "Align transcripts and measure speech from audio recordings.", "pitch")}</div></div>'''
    emit(
        "/",
        "Tools for [lɪŋgwɪsts]",
        "LingSheets, LingWrite and AcousticsLab. Desktop tools for linguistic research.",
        body,
    )
    for name, art, lead, features in [
        (
            "LingWrite",
            "tree",
            "An offline word processor for linguists.",
            [
                (
                    "Write in IPA",
                    "Enter phonetic transcriptions and keep them alongside the surrounding text.",
                ),
                (
                    "Format examples",
                    "Set grammatical glosses in small caps, draw syntax trees and build Optimality Theory tableaux.",
                ),
                (
                    "Prepare a paper",
                    "Format a bibliography in the document. Version 2 is a native Rust preview. Keep your original files when moving from 1.5.1.",
                ),
            ],
        ),
        (
            "AcousticsLab",
            "pitch",
            "Turn speech recordings into a table of phonetic measurements.",
            [
                (
                    "Align a transcript",
                    "Pair the recording with its transcript or start with a WAV file and a Praat TextGrid.",
                ),
                (
                    "Measure intervals",
                    "Run mass analysis to collect phonetic measurements across labeled intervals and save the results as a Parquet table.",
                ),
                (
                    "Prepare the data",
                    "Use Data wrangling to select vowels and normalize formants. Open the resulting table in LingSheets for graphing and analysis.",
                ),
            ],
        ),
    ]:
        emit(
            "/" + name.lower() + "/",
            name,
            lead,
            f"""<div class="wrap productpage"><div class="smallcard {art}">{icon(name)}<h1>{name}</h1><p>{lead}</p><img class="art" src="/assets/media/{art}.svg" alt=""></div><div class="columns">"""
            + "".join(f"<div><h2>{a}</h2><p>{b}</p></div>" for a, b in features)
            + f"""</div><div class="actions">{btn(git, "Downloads", "arrow-up-right")}</div></div>""",
        )


def little(name, copy, art):
    return f"""<a href="/{name.lower()}/" class="smallcard {art}">{icon(name)}<h2>{name}</h2><p>{copy}</p><span>Explore {name} {ico("arrow-right")}</span><img class="art" src="/assets/media/{art}.svg" alt=""></a>"""


motion = json.loads((root / "tools/capture/motion.json").read_text())


def controls():
    return f'<button class="expand" type="button" aria-label="Expand view">{ico("maximize-2")}</button>'


def capture(key, description):
    return f'<figure class="capture"><div class="screen"><img src="/assets/interface/{key}.webp" alt="{esc(description)}" loading="lazy"></div><figcaption><span>{esc(description)}</span>{controls()}</figcaption></figure>'


def gallery_view(items):
    first, label, _, description = items[0]
    options = "".join(
        f'<button type="button" data-view="{key}" aria-pressed="{str(key == first).lower()}" data-caption="{esc(copy)}">{swatch(color)}{label}</button>'
        for key, label, color, copy in items
    )
    return (
        f'<div class="gallery-view"><div class="choices">{options}</div>{capture(first, description)}</div>'
    )


def swatch(colors):
    if not colors:
        return ""
    bg, accent = colors.split()
    return f'<i style="background:{bg};border-left-color:{accent}"></i>'


def palettes():
    return gallery_view(
        [
            ("theme-1", "Light", "#f8fcfa #087953", "Light pairs a white sheet with green controls."),
            ("theme-2", "Dark", "#192421 #80dfb6", "Dark uses pale green accents on a dark sheet."),
            ("theme-3", "Paper", "#fcf6e9 #956224", "Paper uses warm ivory cells and brown accents."),
            ("theme-4", "Midnight", "#171a2b #abb5ff", "Midnight pairs a navy sheet with lavender controls."),
            ("theme-5", "Ocean", "#eff8ff #036b92", "Ocean highlights selected cells in blue."),
            ("theme-6", "Graphite", "#242528 #d8b56b", "Graphite shows gold accents on charcoal."),
        ]
    )


def panes():
    return gallery_view(
        [
            ("pane-full", "Dashboard", "", "Sheets, Workflow, Statistics and Viewer share one window."),
            ("pane-workflow", "Workflow", "", "Recorded operations appear beside the worksheet."),
            ("hero", "Viewer", "", "View a plot alongside its source columns."),
            (
                "split-1",
                "Side by side",
                "",
                "The split divides the worksheet into two views with independent scrolling.",
            ),
            (
                "split-2",
                "Top and bottom",
                "",
                "Scroll through distant rows while keeping the top view in place.",
            ),
        ]
    )


def demo(kind):
    width, height, steps = motion[kind]
    data = esc(json.dumps(steps, ensure_ascii=False, separators=(",", ":")))
    return f'''<figure class="demo" data-demo="{kind}" data-steps="{data}">
    <div class="screen"><img src="/assets/interface/{kind}-0.webp" width="{width}" height="{height}" alt="{esc(steps[0][0])}" loading="lazy">
    <span class="pointer" aria-hidden="true"><svg viewBox="0 0 32 39"><path d="M2 2 28 23 16 24 22 35 16 38 10 26 2 34Z" fill="#122b27" stroke="white" stroke-width="2.6" stroke-linejoin="round"/></svg></span></div>
    <figcaption class="demobar">
    <button data-play type="button" aria-label="Play demonstration">{ico("play")}{ico("pause")}</button>
    <button type="button" data-delta="-1" aria-label="Previous step">{ico("chevron-left")}</button>
    <small>1 / {len(steps)}</small>
    <button type="button" data-delta="1" aria-label="Next step">{ico("chevron-right")}</button>
    <span>{esc(steps[0][0])}</span>{controls()}</figcaption></figure>'''


def chart(key):
    item = plots[key]
    orbit = item["dim3"]
    tools = [("plus", "Zoom in", "in"), ("minus", "Zoom out", "out"), ("rotate-ccw", "Reset view", "reset")]
    if orbit:
        tools = [
            ("play", "Rotate plot", "orbit"),
            ("arrow-left", "Turn left", "left"),
            ("arrow-right", "Turn right", "right"),
        ] + tools
    if key == "g66":
        tools = [("arrow-left", "Previous page", "previous"), ("arrow-right", "Next page", "next")] + tools
    return f'''<figure class="chart" data-plot="{key}" data-space="{int(orbit)}"><div class="chartview"><img width="960" height="600" alt="{esc((kinds[int(key[1:])] if key[0] == "g" else layers[int(key[1:])]) + " plotted with " + item["src"])}" src="/assets/charts/{key}.webp"></div>
    <figcaption><span>{item["src"]} · {item["rows"]:,} rows</span><div hidden class="viewer-tools">{"".join(f'<button type="button" data-cmd="{cmd}" aria-label="{txt}" title="{txt}">{ico(ic)}</button>' for ic, txt, cmd in tools)}</div></figcaption></figure>'''


plots = json.loads((root / "tools/plots.json").read_text())


def metrics():
    return """<div class="tablewrap"><table><thead><tr><th>Tool</th><th>Open</th><th>Fit</th><th>Total</th><th>Peak memory</th></tr></thead>
    <tbody><tr><td><strong>LingSheets 1.21</strong></td><td>1.02 s</td><td>1.09 s</td><td>1.97 s</td><td>20 MiB</td></tr>
    <tr><td>R · data.table + lm.fit</td><td>7.80 s</td><td>4.13 s</td><td>11.58 s</td><td>2,085 MiB</td></tr>
    <tr><td>Python · pandas + NumPy</td><td>17.32 s</td><td>1.81 s</td><td>19.15 s</td><td>4,488 MiB</td></tr></tbody></table></div>
    <p>Each column gives the median of three warm-cache runs on Linux x64. LingSheets indexed the file and parsed four fields during fitting. R and Python loaded all columns up front. Peak memory measures process RSS. The median total can differ from the sum of the two phase medians.</p>"""


def overview():
    b = f'''<div class="wrap overview"><section class="feature"><div class="feature-copy">{icon("LingSheets")}<h1>LingSheets</h1><p>Reproducible spreadsheets, statistics, and visualization for language research.</p><div class="actions">{btn(docs, "Read the docs", "book-open", "mint")}<a class="lightlink" href="{git}">{ico("download")}Downloads</a></div></div>{window()}</section>'''
    fitted = stats.linregress(sample.duration, sample.f1_50)
    intercept_p = 2 * stats.t.sf(abs(fitted.intercept / fitted.intercept_stderr), len(sample) - 2)

    def probability(p):
        return "&lt; 0.001" if p < 0.001 else f"{p:.3f}"

    report = f"""<div class="report"><div class="simtitle">{ico("sigma")} Linear regression <small>{len(sample)} complete rows</small></div><div>Response <b>F1 (Hz)</b></div><div>Predictor <b>Duration (s)</b></div><table><tr><th>Term</th><th>Estimate</th><th>p</th></tr><tr><td>Intercept</td><td>{fitted.intercept:.3f}</td><td>{probability(intercept_p)}</td></tr><tr><td>Duration</td><td>{fitted.slope:.3f}</td><td>{probability(fitted.pvalue)}</td></tr></table></div>"""
    for tag, name, copy, url, media in [
        (
            "Data",
            "Find the rows you need.",
            "Open a slice of a Parquet file, filter a category and edit matching cells in place. Join tables, recode values or bring in Praat TextGrid annotations.",
            docs + "data-and-filtering/",
            demo("filter"),
        ),
        (
            "Statistics",
            "How does duration affect F1?",
            f"Across five vowel categories, an extra 100 ms of duration is associated with a {abs(fitted.slope) / 10:.2f} Hz {'increase' if fitted.slope > 0 else 'decrease'} in predicted F1. This estimate is close to zero relative to its uncertainty.",
            statistics,
            report,
        ),
        (
            "Graphing",
            "Explore 117 graph types.",
            "Drag to rotate the vowels in three dimensions. Try reversed formant axes, layer an ellipse over each vowel or save a design as a template.",
            graph,
            chart("g18"),
        ),
        (
            "LingBlocks",
            "Make your analyses reproducible",
            "Move a filter ahead of a model, compare distributions before and after a step, then replay the workflow on another spreadsheet or export readable Rust.",
            docs + "lingblocks/",
            demo("blocks"),
        ),
    ]:
        b += f'<section class="showcase"><div><div class="eyebrow">{tag}</div><h2>{name}</h2><p>{copy}</p>{btn(url, "Explore " + tag, "arrow-right", "text")}</div>{media}</section>'
    b += f"""<section class="widecopy"><div class="eyebrow">Performance</div><h2>LingSheets saves you time, memory, and computing power</h2><p>Running a linear regression with 10 million rows and 130 million fields, we calculated linear regression run times with one continuous response and three continuous predictors.</p>{metrics().split("<p>")[0]}{btn(perf, "Methods, timings and CPU settings", "arrow-right", "text")}</section>
    <section class="widecopy"><h2>Statistical Accuracy you can trust</h2><div class="tablewrap"><table><thead><tr><th>Reference</th><th>Checked</th><th>Max. absolute difference</th></tr></thead><tbody>"""
    for a, c, d in [
        ("R · lm", "Speaker and word fixed effects, SEs", "8.33 × 10⁻¹⁷"),
        ("R · glm", "Logistic coefficients and SEs", "7.06 × 10⁻⁸"),
        ("R · lavaan", "Direct, indirect and total effects, SEs", "5.26 × 10⁻¹²"),
        ("Python · statsmodels", "Logistic coefficients and SEs", "7.38 × 10⁻¹³"),
        ("Python · SciPy", "Welch’s t, df and p", "1.14 × 10⁻¹³"),
        ("NIST · Longley", "OLS coefficients", "1.40 × 10⁻⁹"),
        ("Stata · published example 1", "OLS coefficients and SEs", "All 6 match printed precision"),
    ]:
        b += f"<tr><td>{a}</td><td>{c}</td><td>{d}</td></tr>"
    b += f"</tbody></table></div>{btn(statistics + 'validation/', 'Read the validation record', 'arrow-right', 'text')}</section></div>"
    emit(
        ls,
        "LingSheets",
        "A desktop spreadsheet for linguistic data, statistics, visualization and reproducible workflows.",
        b,
    )


if __name__ == "__main__":
    home()
    overview()
