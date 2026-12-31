# Linguist Neo

This is the static GitHub Pages site for [LingSheets](lingsheets/), [LingWrite](lingwrite/) and [AcousticsLab](acousticslab/). The site uses root-relative URLs for `linguistneo.github.io`. The checked-in HTML, assets and `.nojekyll` can be served directly. GitHub links to app releases and source files require access to the corresponding repositories.

## Preview the site

Run this command in the site root. Open [the local homepage](http://127.0.0.1:4173/) in a current browser.

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

The documentation, MathML, downloads, fonts and chart previews are hosted here. Search and the interactive viewer fetch local assets over HTTP. Use `/` or Ctrl/Command+K to search while browsing LingSheets. Gallery cards lead to individual examples with a downloadable CSV. The controls on the plots run the LingSheets WebAssembly viewer. A WebP preview stays visible if the viewer is unavailable. The workbook demonstrations use HTML and CSS with the sample measurements. They can be paused or stepped and respect reduced motion.

## Replace the two video placeholders

| Slot on the LingSheets overview | File to add |
| --- | --- |
| A tour of LingSheets | `assets/media/overview.mp4` |
| Your first vowel study | `assets/media/first-analysis.mp4` |

Use the same toy workbooks as the lessons. Export an MP4 without audio, then rebuild the pages. Each slot is independent. The build uses `ffprobe` to reject audio tracks and inserts a muted, inline player with controls. For example, to encode the tour from a local screen recording, run

```sh
ffmpeg -i tour.mov -map 0:v:0 -an -c:v libx264 -pix_fmt yuv420p -movflags +faststart assets/media/overview.mp4
```

## Update the documentation

The guide targets [LingSheets 1.21.0](https://github.com/linguistneo/LingSheets/tree/ddb56be1c7a65eda57bcadde7a4935c1cf5194e4bcb16bd88c59882a6d1837e9). Use that revision of the app in a sibling `../LingSheets` directory or set `LINGSHEETS` to its path. The generator reads menu names, graph help, toy data, reference chapters and benchmarks from this checkout. Review chapter excerpts and menu numbers when updating the app revision.

- Edit the home, product summaries, video slots and demonstration markup in `tools/ui.py`.
- Edit the documentation structure, beginner lessons, performance commentary and worked analyses in `tools/chapters.py`. Additional statistical derivations live in `tools/table-notes.md`.
- Update tutorials by numeric ID in `tools/graphs.txt`, `tools/layers.txt` and `tools/statistics.txt`. Fields use a vertical bar as the separator. The last field can contain a TeX formula.
- Update the site styles and browser behavior in `assets/site.css` and `assets/site.js`. The graph setup instructions use `tools/plots.json` generated from `tools/charts.py`.

Use Python 3.12 or later and Pandoc 3.1. The dependency versions in `tools/requirements.txt` match the reference build. Run the following from the site root in a Python environment.

```sh
python3 -m pip install -r tools/requirements.txt
python3 tools/build.py
python3 tools/check.py
```

The offline check also works without the app checkout. It checks page destinations, anchors, image descriptions, graph payloads, math output and the graph and method counts. Commit the generated pages, assets and source edits together.

## Refresh the charts

This step is only necessary for changes to the data, plots or viewer. Use Node.js 22 or later with `sharp`. The script builds the plot snapshots and renders the thumbnails with the viewer shipped by LingSheets.

```sh
npm install --no-save --package-lock=false sharp@0.35.5
python3 tools/charts.py
python3 tools/build.py
python3 tools/check.py
```

For a browser check, keep the local server running, install `playwright` and Chromium and run `node tools/browser-check.cjs 320` or `node tools/browser-check.cjs 1320`. Set `CHROMIUM_PATH` to use a system installation. The check loads every route and exercises the viewer controls.

## Sources and scope

The 117 graph examples and 22 layer and guide examples use the MUHSIC vowel sample, Pitch contours, Venezuelan liquid trajectories, Washington map and US Spanish nasal stops. Each page explains its transformations. Constructed coordinates, windows, dates and illustrative outcomes show how to supply a particular layout. The Washington boundary comes from the app's simplified [Natural Earth](https://www.naturalearthdata.com/) geometry.

The [performance section](lingsheets/performance/) reports the project's published trials. The raw benchmark tables are kept separate from teaching data. Worked numeric checks in the tutorials use the bundled CSV with SciPy and pandas.

The product icons come from the respective app projects. [DM Sans](assets/fonts/dm-sans-LICENSE.txt), [Fraunces](assets/fonts/fraunces-LICENSE.txt) and [Lucide](assets/icons/lucide-LICENSE.txt) are stored with their licenses.
