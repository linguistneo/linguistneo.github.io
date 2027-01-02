# Neolinguistics

This is the static GitHub Pages site for [LingSheets](lingsheets/), [LingWrite](lingwrite/) and [AcousticsLab](acousticslab/). The site uses root-relative URLs for `linguistneo.github.io`. The checked-in HTML, assets and `.nojekyll` can be served directly. All product links point to [public releases](https://github.com/linguistneo/releases).

## Preview the site

Run this command in the site root. Open [the local homepage](http://127.0.0.1:4173/) in a current browser.

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

The documentation, MathML, downloads, fonts and chart previews are hosted here. Search and the interactive viewer fetch local assets over HTTP. Use `/` or Ctrl/Command+K to search the current product’s guide. Gallery cards lead to individual examples with a downloadable CSV. The controls on the plots run the LingSheets WebAssembly viewer. A WebP preview stays visible if the viewer is unavailable. The silent demonstrations show native window captures with an animated pointer. They can be paused or stepped and respect reduced motion.

## Update the documentation

The generator reads menu names, graph help, toy data, reference chapters and benchmarks from [LingSheets](lingsheets/documentation/) 1.21.0 (`ddb56be1c7a65eda57bcadde7a4935c1cf5194e4bcb16bd88c59882a6d1837e9`). Use that revision of the app in a sibling `../LingSheets` directory or set `LINGSHEETS` to its path. Review chapter excerpts and menu numbers when updating the app revision. The other two guides build from this repository.

- Edit the home page, shared product navigation and demonstration markup in `tools/ui.py`. The site builder in `tools/build.py` writes one search index per product.
- Edit the chapter helpers, LingSheets lessons, performance commentary and worked analyses in `tools/chapters.py`. Additional statistical derivations live in `tools/table-notes.md`.
- Edit the [LingWrite 2.7 feature reference](lingwrite/documentation/) and [keyboard shortcuts](lingwrite/shortcuts/) in `tools/lingwrite.py`. Keep titles and descriptions about the features. Specific examples belong in native captures and interactive demonstrations.
- Edit the [AcousticsLab guide](acousticslab/documentation/) in `tools/acousticslab.py`. Its `sample.zip` is the release sample. The practice table `midpoints.csv` keeps 15 columns from the 12 rows of `measurements_processed.csv` produced by the [command-line lesson](acousticslab/documentation/command-line/sample/).
- Update tutorials by numeric ID in `tools/graphs.txt`, `tools/layers.txt` and `tools/statistics.txt`. Fields use a vertical bar as the separator. The last field can contain a TeX formula.
- Update the site styles and browser behavior in `assets/site.css` and `assets/site.js`. The graph setup instructions use `tools/plots.json` generated from `tools/charts.py`.

Use Python 3.12 or later and Pandoc 3.1. The dependency versions in `tools/requirements.txt` match the reference build. Run the following from the site root in a Python environment.

```sh
python3 -m pip install -r tools/requirements.txt
python3 tools/build.py
python3 tools/check.py
```

The offline check also works without the app checkout. It checks page destinations, anchors, search indexes, image descriptions, graph payloads, math output and the graph and method counts. It also recomputes the AcousticsLab comparison. Commit the generated pages, assets and source edits together.

## Reproduce the AcousticsLab comparison

The [validation page](acousticslab/validation/) compares the Praat compatibility profile of AcousticsLab (0.6.0 source revision `7d646e173fdcbe094c5e4f3a51424940c2ebf58bc38490d7d6df96d075bc69c6`) with Julian Vargo’s [Praat Mass Analyzer](https://github.com/julian-vargo/Praat-Mass-Analyzer) on Praat 6.4.48. The script uses three distinct recordings from Vargo’s test set and the synthetic vowel sample. It verifies that `caught2` duplicates `caught`, then drops the duplicate pair. It sets the script’s command-line variables and leaves the acoustic measurements unchanged.

Run the offline check with Python 3.12 and the standard library. It matches each phone by file, label and boundaries, checks context labels, then recomputes the per-measure, per-column and recorded vowel midpoint tables from both raw exports.

```sh
python3 tools/validate_acousticslab.py --check
```

To repeat the measurements on Linux x86-64, supply both executables and the pinned Praat Mass Analyzer checkout. These commands write fresh results to a temporary directory for review.

```sh
git clone https://github.com/julian-vargo/Praat-Mass-Analyzer.git ../Praat-Mass-Analyzer
git -C ../Praat-Mass-Analyzer checkout c802863ac480683e13036fe24ce0344739cb04d0
run=$(mktemp -d)
cp assets/data/acousticslab/sample.zip "$run/"
python3 tools/validate_acousticslab.py --data "$run" --pma ../Praat-Mass-Analyzer \
  --lab /path/to/acoustics-lab --praat /path/to/praat_barren
python3 tools/validate_acousticslab.py --data "$run" --check
diff -u assets/data/acousticslab/comparison.csv "$run/comparison.csv"
```

The [summary CSV](assets/data/acousticslab/comparison.csv) separates recorded and synthetic inputs. The [archive](assets/data/acousticslab/validation.zip) contains both exports, the settings, executable and input hashes, and detailed tables. Keep both files together when updating `tools/validation.py` and `assets/comparison.js`. Review the quoted values and the selected interval against each new run.

## Benchmark AcousticsLab

The [Performance page](acousticslab/performance/) and overview use the same [18 trials](assets/data/acousticslab/performance.csv). The [methods page](acousticslab/performance/benchmarks/) explains how the driver repeats Vargo’s three distinct recordings, joins clips without dropping pauses and verifies the exported intervals. The [reproduction ZIP](assets/data/acousticslab/benchmark.zip) includes the C timer, Python driver, settings and per-trial checks. Both analyzers used the same executables as the numerical validation.

Run the following on Linux x86-64 with Python 3.12, a C compiler and four available logical CPUs. Use the Praat Mass Analyzer checkout above. The driver retains all generated inputs and raw exports under the chosen output directory. Use a separate directory with `--smoke` for a small functional test. Keep the machine free of other CPU-intensive work during timing.

```sh
run=$(mktemp -d)
python3 tools/benchmark_acousticslab.py --pma ../Praat-Mass-Analyzer \
  --lab /path/to/acoustics-lab --praat /path/to/praat_barren --out "$run"
python3 tools/benchmark_data.py --collect "$run"
python3 tools/build.py
python3 tools/check.py
```

The collection step reopens and checks all 18 CSVs before writing the public summary and ZIP. Running `python3 tools/benchmark_data.py` without arguments checks the archived trials offline. Keep the test audio and generated working directories outside the repository. Review the methods in `tools/lab_performance.py` when changing the machine, executables or workloads.

## Refresh the charts

This step is only necessary for changes to the data, plots or viewer. Use Node.js 22 or later with `sharp`. The script builds the plot snapshots and renders the thumbnails with the viewer shipped by LingSheets.

```sh
npm install --no-save --package-lock=false sharp@0.35.5
python3 tools/charts.py
python3 tools/build.py
python3 tools/check.py
```

For a browser check, keep the local server running, install `playwright` and Chromium and run `node tools/browser-check.cjs 320` or `node tools/browser-check.cjs 1320`. Set `CHROMIUM_PATH` to use a system installation. The check loads every route and exercises guide search, the paired measurement chart and the viewer controls.

## Refresh the interface captures

The checked-in WebP files and `tools/capture/motion.json` are enough to build the site.

### LingWrite

The `assets/interface/lw-*` images show the unmodified native Linux application at LingWrite commit `5939aff` (2.7.0-dev). Each is a full 2460 × 1640 client area captured on X11 at 2× scale. XTest supplied normal pointer and keyboard input to the running editor. The only overlay is the website’s playback pointer. Demo coordinates in `motion.json` use physical pixels.

For new images, use a disposable profile, a dedicated X display without a window manager and sample documents without private information. The optional capture utility requires Pillow with XCB and WebP support and python-xlib. Build the editor with `cargo build --locked --bin lingwrite` in the LingWrite checkout. Start it on the dedicated display with `WINIT_X11_SCALE_FACTOR=2` and a screen at least 2460 × 1640. With the app visible and the requested state settled, run the capture utility on that same display.

```sh
python3 tools/capture/lingwrite_window.py lw-ipa --originals /tmp/lingwrite-originals
```

The capture utility saves a lossless WebP after checking every decoded RGB pixel against the window capture. Keep the raw PNGs outside the site. Run the site, browser and demo checks after replacing images or changing the timeline.

### AcousticsLab

The AcousticsLab frames under `assets/interface/al-*` use the desktop app’s rendered pages with its bundled styles at 1200 × 800. Run the sample in the Praat compatibility profile, then export the processed file as CSV. Keep the frame dimensions, captions and pointer positions in sync with the images.

### LingSheets

The following LingSheets capture step needs the matching app checkout, Cargo and Pillow. Run it from the site root in a disposable directory outside the app. The script copies the application and instruments that copy to run its own UI and README renderer without opening a desktop window. Never run the instrumented executable on personal workbooks.

```sh
capture_dir=$(mktemp -d)
python3 tools/capture/prepare.py "$capture_dir/app"
cargo build --manifest-path "$capture_dir/app/Cargo.toml" --bin lingsheets
export LS_CAPTURE_BIN="$capture_dir/app/target/debug/lingsheets"
python3 tools/capture/gallery.py graphs statistics
python3 tools/capture/demos.py
python3 tools/build.py
python3 tools/check.py
```

`driver.py` uses a temporary profile. The sharing examples bind to loopback and leave the invitation code hidden. Recordings use full egui frames, including each held-pointer frame of a block move. The site player interpolates cursor travel between recorded targets. The normalization menu and the workbook use the public sample name.

The method captures use the bundled vowel sample or derived toy columns. Binary flags, ordinal codes, counts in consecutive groups of four, labeled survival times and grouped means with estimated errors illustrate input shapes. These examples are separate from the validation record. `tools/demo-check.cjs` tests stepping, reduced motion, full-size views, themes and real-time playback against the same local server as the browser check.

## Sources and scope

The 117 graph examples and 22 layer and guide examples use the 757-row vowel sample, Pitch contours, Venezuelan liquid trajectories, Washington map and US Spanish nasal stops. Each page explains its transformations. Constructed coordinates, windows, dates and illustrative outcomes show how to supply a particular layout. The Washington boundary comes from the app's simplified [Natural Earth](https://www.naturalearthdata.com/) geometry.

The [performance section](lingsheets/performance/) reports the project's published trials. The raw benchmark tables are kept separate from teaching data. The overview recalculates the duration regression from the bundled CSV using SciPy.

The product icons come from the respective app projects. The site mark traces 𒅴 from Noto Sans Cuneiform. The bracketed heading uses a subset of Noto Serif Italic. Both use the [Noto license](assets/fonts/noto-LICENSE.txt). [DM Sans](assets/fonts/dm-sans-LICENSE.txt), [Fraunces](assets/fonts/fraunces-LICENSE.txt) and [Lucide](assets/icons/lucide-LICENSE.txt) are stored with their licenses.
