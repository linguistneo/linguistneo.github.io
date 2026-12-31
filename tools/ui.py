import json
import subprocess
from html import escape as esc

from catalog import kinds, layers, root
from illustrations import sample
from scipy import stats

site = "Linguist Neo"
ls = "/lingsheets/"
docs = ls + "documentation/"
perf = ls + "performance/"
git = "https://github.com/linguistneo"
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


mark = '<svg width="38" height="38" viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg"><rect x="1" y="1" width="38" height="38" rx="11" fill="#0a7756"/><path d="M13 10H9V30H13M27 10H31V30H27" fill="none" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/><path d="M15 27V14H18V16C21 12 26 14 26 19V25Q26 31 20 31V28Q23 28 23 25V19C23 15 18 16 18 20V27Z" fill="#fff"/></svg>'
(root / "assets/icons/site.svg").write_text(mark)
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


def grid(fill=False):
    rows = ""
    for i, (ph, st, d, f1, f2) in enumerate(sample.iloc[:11].values, 2):
        result = f"<td>{1000 * d:.0f}</td>" if fill and i <= 6 else "<td></td>" if fill else ""
        rows += f'<tr data-stress="{st}"><th>{i}</th><td>{ph}</td><td>{st}</td><td>{d:.3f}</td><td>{f1:.1f}</td><td>{f2:.1f}</td>{result}</tr>'
    return f"""<table class="sheet"><thead><tr><th></th><th>A</th><th>B</th><th>C</th><th>D</th><th>E</th>{"<th>F</th>" if fill else ""}</tr></thead>
    <tbody><tr><th>1</th><td>phoneme</td><td>stress</td><td>duration</td><td>f1_50</td><td>f2_50</td>{"<td>duration_ms</td>" if fill else ""}</tr>{rows}</tbody></table>"""


def window():
    return f"""<div class="appwindow" role="img" aria-label="LingSheets workbook with the MUHSIC vowel sample and a reversed F2 by F1 scatter plot of primary-stress vowels">
    <div class="titlebar">{icon("LingSheets")} MUHSIC vowels.lsheet <span>−　□　×</span></div>
    <div class="appmenu">File　 Edit　 View　 Insert　 Format　 Data　 Statistics　 Graphing　 Help</div>
    <div class="apptools">{ico("undo-2")}{ico("redo-2")}<i></i>100% ⌄<i></i>General ⌄<i></i> Noto Sans　⌄ {ico("bold")}{ico("italic")}{ico("underline")} <b>A</b> <i></i>{ico("text-align-start")}{ico("filter")}{ico("sigma")}{ico("chart-column")}</div>
    <div class="workarea"><div class="cells">{grid()}</div><div class="viewpane"><strong>Vowel space</strong><div class="key">{"".join(f'<span style="--k:{color}">{name}</span>' for name, color in zip(["IY", "IH", "AE", "AA", "UW"], ["#7255D9", "#159866", "#F19426", "#DD5068", "#2285EA"]))}</div><img alt="" src="/assets/media/vowels.svg"></div></div>
    <div class="tabs">＋　 <strong>MUHSIC vowels</strong> <span>757 observations</span></div></div>"""


def home():
    body = f'''<div class="wrap landing"><div class="intro"><h1>Tools for <em>linguists.</em></h1><p>Desktop apps for working with language data, writing, and speech.</p></div>
    <section class="feature"><div class="feature-copy">{icon("LingSheets")}<h2>LingSheets</h2>
    <p>Explore language data, run statistical tests, and create publication-ready graphs in one spreadsheet.</p>
    <div class="actions">{btn(ls, "Explore LingSheets", "arrow-right", "mint")}<a class="lightlink" href="{docs}">{ico("book-open")}Documentation</a></div></div>
    {window()}</section>
    <div class="duo">{little("LingWrite", "Write in IPA, draw syntax trees, and format interlinear glosses.", "tree")}{little("AcousticsLab", "Align transcripts and measure speech from audio recordings.", "pitch")}</div></div>'''
    emit(
        "/",
        "Tools for linguists",
        "LingSheets, LingWrite and AcousticsLab. Desktop tools for linguistic research.",
        body,
    )
    for name, art, lead, features, link, label in [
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
            "/releases/tag/v2.0.1",
            "Get the 2.0.1 preview",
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
            "/releases/latest",
            "Find a build",
        ),
    ]:
        emit(
            "/" + name.lower() + "/",
            name,
            lead,
            f"""<div class="wrap productpage"><div class="smallcard {art}">{icon(name)}<h1>{name}</h1><p>{lead}</p><img class="art" src="/assets/media/{art}.svg" alt=""></div><div class="columns">"""
            + "".join(f"<div><h2>{a}</h2><p>{b}</p></div>" for a, b in features)
            + f"""</div><div class="actions">{btn(git + "/" + name + link, label, "arrow-up-right")}{btn(git + "/" + name, "GitHub", "arrow-up-right", "outline")}</div><p class="muted">GitHub links require access to the {name} repository.</p></div>""",
        )


def little(name, copy, art):
    return f"""<a href="/{name.lower()}/" class="smallcard {art}">{icon(name)}<h2>{name}</h2><p>{copy}</p><span>Explore {name} {ico("arrow-right")}</span><img class="art" src="/assets/media/{art}.svg" alt=""></a>"""


def demo(kind):
    panes = {
        "duplicate": ("Right-click the sheet tab", "Choose Duplicate", "Rename the new tab"),
        "color": ("Select A1 to E1", "Choose Text and Fill", "Apply the new colors"),
        "filter": ("Open the filter on stress", "Keep primary", "Review the visible rows"),
        "blocks": ("Select the filter block", "Drag it above the model", "Apply workflow and refit"),
        "fill": ("Select duration in C2", "Enter =C2*1000 in F2", "Fill the formula down"),
        "select": ("Select the first measurement", "Extend the selection", "Check the selected values"),
        "sharing": ("Select the cells to protect", "Choose Host only", "Check the protected range"),
    }
    a, b, c = panes[kind]
    pop = {
        "duplicate": "Rename<br><b>Duplicate</b><br>Save this sheet…",
        "filter": "stress<br>☑ primary<br>☐ secondary<br>☐ none",
        "color": "Text　 #087955<br>Fill　　 #D9F5EA<br><b>Apply</b>",
        "sharing": "Protected ranges<br>B2:D6　 Host only",
        "fill": "ƒx　 =C2*1000",
        "select": "D2:E6",
    }.get(kind, "")
    inside = f'<div class="simgrid">{grid(kind == "fill")}<div class="rangemark"></div><div class="simtab">＋　<b>MUHSIC vowels</b><span>　 Practice</span></div><div class="popover">{pop}</div></div>'
    if kind == "blocks":
        inside = f'<div class="stack">{"".join(f"<div>{ico('grip-vertical')}{ico(ic)}<b>{name}</b><small>{v}</small></div>" for ic, name, v in [("folder-open", "Open", "MUHSIC vowels"), ("sigma", "Linear regression", "f2_50 ~ f1_50"), ("filter", "Filter to view", "stress = primary")])}</div>'
    return f'''<div class="demo {kind}" data-step="0"><div class="simtitle">{icon("LingSheets")} {"LingBlocks" if kind == "blocks" else "MUHSIC vowels.lsheet"}</div><div class="simclip" aria-hidden="true">{inside}</div><div class="demobar"><button data-play aria-label="Play demonstration">{ico("play")}{ico("pause")}</button><div>{"".join(f"<span>{x}</span>" for x in (a, b, c))}</div><button data-step="0" aria-label="{a}"></button><button data-step="1" aria-label="{b}"></button><button data-step="2" aria-label="{c}"></button></div></div>'''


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


def video(file, topic):
    # Each slot is replaced independently. No player is rendered until a file exists.
    path = root / f"assets/media/{file}.mp4"
    if path.exists():
        streams = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", str(path)]
        )
        if streams.strip():
            raise ValueError(f"Remove audio tracks from {path.name} with ffmpeg -an before building.")
        return f'<video muted playsinline controls preload="metadata" aria-label="{topic}" src="/assets/media/{file}.mp4"></video>'
    return f'<div class="video-slot" data-video="{file}">{ico("video")}<b>{topic}</b><span>Video coming soon</span></div>'


def metrics():
    return """<div class="tablewrap"><table><thead><tr><th>Tool</th><th>Open</th><th>Fit</th><th>Total</th><th>Peak memory</th></tr></thead>
    <tbody><tr><td><strong>LingSheets 1.21</strong></td><td>1.02 s</td><td>1.09 s</td><td>1.97 s</td><td>20 MiB</td></tr>
    <tr><td>R · data.table + lm.fit</td><td>7.80 s</td><td>4.13 s</td><td>11.58 s</td><td>2,085 MiB</td></tr>
    <tr><td>Python · pandas + NumPy</td><td>17.32 s</td><td>1.81 s</td><td>19.15 s</td><td>4,488 MiB</td></tr></tbody></table></div>
    <p>Each column gives the median of three warm-cache runs on Linux x64. LingSheets indexed the file and parsed four fields during fitting. R and Python loaded all columns up front. Peak memory measures process RSS. The median total can differ from the sum of the two phase medians.</p>"""


def overview():
    b = f'''<div class="wrap overview"><section class="feature"><div class="feature-copy">{icon("LingSheets")}<h1>LingSheets</h1><p>Reproducible spreadsheets, statistics, and visualization for language research.</p><div class="actions">{btn(docs, "Read the docs", "book-open", "mint")}<a class="lightlink" href="{git}/LingSheets/releases">{ico("download")}Downloads</a></div><small>Downloads require GitHub repository access.</small></div>{window()}</section>
    <div class="slots">{video("overview", "A tour of LingSheets")}{video("first-analysis", "Your first vowel study")}</div>'''
    fitted = stats.linregress(sample.f1_50, sample.f2_50)
    report = f"""<div class="report"><div class="simtitle">{ico("sigma")} Linear regression <small>757 complete rows</small></div><div>Response <b>f2_50</b></div><div>Predictor <b>f1_50</b></div><table><tr><th>Term</th><th>Estimate</th><th>SE</th></tr><tr><td>Intercept</td><td>{fitted.intercept:.3f}</td><td>{fitted.intercept_stderr:.3f}</td></tr><tr><td>f1_50</td><td>{fitted.slope:.3f}</td><td>{fitted.stderr:.3f}</td></tr></table></div>"""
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
            "How does F2 change with F1?",
            f"In the MUHSIC sample, the fitted slope is {fitted.slope:.2f} Hz per Hz. This pooled estimate mixes five vowel categories. Fit your own model, inspect its uncertainty and compare groups.",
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
            "Run the same analysis again.",
            "Move a filter ahead of a model, compare distributions before and after a step, then replay the workflow on another spreadsheet or export readable Rust.",
            docs + "lingblocks/",
            demo("blocks"),
        ),
    ]:
        b += f'<section class="showcase"><div><div class="eyebrow">{tag}</div><h2>{name}</h2><p>{copy}</p>{btn(url, "Explore " + tag, "arrow-right", "text")}</div>{media}</section>'
    b += f"""<section class="widecopy"><div class="eyebrow">Performance</div><h2>10 million rows, 130 million fields</h2><p>Predict nasalance from duration, F1 and F2 with ordinary least squares on a 1.11 GB synthetic CSV.</p>{metrics()}{btn(perf, "Methods, timings and CPU settings", "arrow-right", "text")}</section>
    <section class="widecopy"><h2>Statistical accuracy</h2><p>Use Help → Scientific checks in LingSheets to compare 46 values with bundled references. These comparisons cover specific datasets and settings.</p><div class="tablewrap"><table><thead><tr><th>Reference</th><th>Checked</th><th>Max. absolute difference</th></tr></thead><tbody>"""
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
