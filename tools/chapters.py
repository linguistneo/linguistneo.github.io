import json
import re
from collections import defaultdict
from html import escape as esc
from shutil import copyfile

import pandas as pd
from catalog import (
    families,
    helptext,
    kinds,
    layer_families,
    layers,
    methods,
    root,
    section_of,
    slug,
    source,
    tests,
)
from illustrations import sample
from scipy import stats as scipy
from ui import chart, demo, docs, graph, ico, metrics, perf, plots, sections, statistics

pages = {}
nav = defaultdict(list)
refs = {}
category = docs + "basic-operations/"
data_url = docs + "data-and-filtering/"
blocks = docs + "lingblocks/"
sharing = docs + "sharing/"
config = docs + "configuration/"


def page(path, title, lead, body="", group=None, slugnav=True, words=""):
    assert path not in pages, path
    pages[path] = dict(title=title, lead=lead, body=body, words=words, group=group)
    if group and slugnav:
        nav[group].append(path)


def chapter(group, title, lead, body, short=None, words=""):
    url = group + (short or slug(title)) + "/"
    page(url, title, lead, body, group, words=words)
    return url


def ref(group, file, title, lead, short):
    refs[file] = chapter(group, title, lead, part(file, 2), short)


def part(file, start=1, end=None):
    lines = (source / "markdowns" / (file + ".md")).read_text().splitlines()
    s = "\n".join(lines[start - 1 : end])
    s = re.sub(r"^!\[.*?\]\(.*?\)\s*$", "", s, flags=re.M)
    s = re.sub(r"<img[^>]*>", "", s)
    s = re.sub(r"^## 1\.6[a-f] · ", "## ", s, flags=re.M)
    return s.strip()


def download(file="muhsic.csv", title="Download the MUHSIC sample"):
    return f'<a class="download" download href="/assets/data/{file}">{ico("download")}{title}</a>'


def lesson(title, lead, steps, check, mode=None):
    sequence = "\n".join(f"{j}. {txt}" for j, txt in enumerate(steps.split("|"), 1))
    chapter(
        category,
        title,
        lead,
        (demo(mode) + "\n\n" if mode else "")
        + "## In the workbook\n\n"
        + sequence
        + "\n\n## Check your work\n\n"
        + check
        + "\n\n"
        + download(),
    )


lesson(
    "Open a practice workbook",
    "Start with five columns of vowel measurements.",
    "Choose **File → Toy Data → MUHSIC vowels · 757-row sample**. You can also download the CSV below and press **Ctrl+O**.|Check the first row. A is phoneme, B is stress, C is duration in seconds and D and E are midpoint F1 and F2 in Hz.|Use **Save As** to save a native `.lsheet` workbook. Use a fresh name for experiments.",
    "Row 2 begins with IH and primary. The last observation is on row 758. For a temporary practice workbook choose **Help → Tutorial**. Finishing or leaving the tour discards its practice edits.",
    "select",
)
lesson(
    "Duplicate a sheet or workbook",
    "Keep an untouched version before trying a transformation.",
    "Right-click the **MUHSIC vowels** tab at the bottom. Choose **Duplicate**.|Right-click the new tab, choose **Rename** and call it Practice. Drag the tab next to the original.|To make an independent file containing every sheet, choose **File → Make a copy**. Pick a different name. To export one tab use **Save this sheet…** on its menu.",
    "Change one cell on Practice, then return to the original tab. Its value should be unchanged. A workbook copy includes rows hidden by a filter.",
    "duplicate",
)
lesson(
    "Select, edit and move cells",
    "Change a single value and move a block.",
    "Enter `D2` in the name box above A. Press **F2**, double-click the value or click in the formula bar.|Press **Escape** to cancel or **Enter** to commit. Hold **Shift** and use arrow keys to extend the selection to E6.|Drag the green border to move the block into empty cells. Hold **Ctrl** while dragging to copy instead.",
    "Compare the destination with the source. Use **Ctrl+Z** to undo and **Ctrl+Y** to redo. On macOS builds use Command for the primary shortcut modifier.",
    "select",
)
lesson(
    "Change fonts and colors",
    "Give the heading row dark green text on a pale fill.",
    "Select A1 through E1. Use the toolbar font list, then choose **Bold**.|Open **Text color and type size** (the underlined A). Set Text to `#087955` and Fill to `#D9F5EA`. Choose a type size and check Wrap or Borders as needed.|Choose **Apply**. To reset one color, choose **Default** beside it and apply again.",
    "The heading changes while the measurements stay numeric. Set the default font or install a font under **View → Appearance**. Save as `.lsheet` to keep formatting.",
    "color",
)
lesson(
    "Copy, paste and fill",
    "Convert one duration to milliseconds and repeat it down a column.",
    "Enter `duration_ms` in F1 and `=C2*1000` in F2. Press Enter.|Select F2 and drag the small green handle down to F6. Inspect each formula. For a number series select two starting values before dragging. Hold Ctrl to repeat the pattern.|Copy F2:F6. Select G2 and press **Ctrl+Shift+V** for values only. **Edit → Paste special** also offers formulas, formatting, comments, contents, transpose and skip blanks.",
    "F2 and G2 both display 178. Edit C2 temporarily. Only F2 recalculates. Restore C2. Copy special can place formula text on the system clipboard.",
    "fill",
)
lesson(
    "Rows, columns and frozen headers",
    "Make room for new data and keep the headings visible.",
    "Click a column letter or row number. Drag across headings or Shift-click to extend. Right-click to insert or delete the selected range. Clear filters before structural edits.|Drag a divider to resize. Double-click to reset or enter a size in **Format**.|Choose **View → Freeze rows and columns** and freeze the first row and first column. Use **Ctrl+0** to reset zoom.",
    "Scroll down and to the right. Phoneme names and the heading row should stay visible. For separate scroll positions choose **View → Split worksheet**.",
    "select",
)
lesson(
    "Write a formula",
    "Use cell addresses, ranges and a conditional expression.",
    "In an empty column enter `=AVERAGE(C2:C758)`. Use a period for the decimal point and semicolons between arguments.|Try `=IF(C2>0;D2/C2;0)` in a spare cell. Press **ƒx** to search available functions.|Copy `=C2/$C$2` down. The first address moves and the second stays fixed. `$C2` locks the column and `C$2` locks the row.",
    "The first ratio is 1. The next compares C3 with C2. Start formula text with an apostrophe to store it literally. See the [function index]("
    + category
    + "formulas/).",
)
lesson(
    "Find and replace",
    "Limit a replacement to a selected area.",
    "On the practice tab select A2:A758. Press **Ctrl+F** and choose **Selection**.|Search for `IH`. Inspect a hit, replace one occurrence with `ɪ`, then decide whether to use **Replace all**.|Select sheet or workbook scope to search beyond the selection. Enable regular expressions for captures such as `$1`.",
    "Use Undo before continuing. Under a filter, selection-based replacements skip hidden rows. See [regular expressions]("
    + data_url
    + "regex/) to practice first.",
)
lesson(
    "IPA, comments and images",
    "Annotate observations without overwriting a measurement.",
    "Choose **Insert → Special characters** or **Ctrl+Shift+U**. Search IPA or Unicode and insert a symbol in a spare cell.|Right-click a measurement and choose **Add comment**. Hover over its corner to read the note.|Select a cell, then **Insert → Image in cell** for PNG, JPEG or BMP. Use **Insert in cell** in the graph editor for a chart snapshot.",
    "Embedded objects preserve the underlying value. Save as `.lsheet` and reopen to verify the note and object. Pictures are resized to at most 720 pixels on the long edge. Keep the original for printing.",
)
chapter(
    category,
    "Save, undo and recover",
    "Understand the session journal, backups and native saves.",
    part("DATA", 111, 123) + "\n\n" + part("DATA", 145, 152) + "\n\n" + part("INTEGRATION", 55, 62),
    "save-and-recover",
)
chapter(
    category,
    "Grid and keyboard reference",
    "Look up common shortcuts and toolbar commands.",
    part("GUIDE", 107, 148),
    "shortcuts",
)
ref(
    category,
    "equations",
    "Formula reference",
    "Browse function names, syntax, examples and calculation limits.",
    "formulas",
)
chapter(
    data_url,
    "Filter from a heading",
    "Show only primary-stress tokens, then add an inclusive range for F1.",
    demo("filter")
    + "\n\nIn the MUHSIC sample, open B, deselect all and check **primary**. Expect 433 data rows. Add an F1 range of 200 through 600 Hz on D. Clear D to return to the 433 rows.\n\n"
    + part("DATA", 68, 81),
    "column-filters",
)
chapter(
    data_url,
    "Combine and save filters",
    "Decide whether to hide observations or remove them from the working copy.",
    part("DATA", 159, 182)
    + '\n\n## Try an equation\n\nUse the sample and enter the expression below in **Use an equation instead**. Verify that each visible token has primary stress and a duration of at least 100 ms.\n\n```\nAND([stress]="primary";[duration]>=0.1)\n```\n\n'
    + download(),
    "advanced-filters",
)
counts = sample.phoneme.value_counts().to_dict()
lab = f"""<div class="regex-lab" data-rows='{json.dumps(counts)}'><label>Pattern <input type="text" spellcheck="false" value="^(IH|IY)$" maxlength="100"></label><div>{"".join("<button>" + e + "</button>" for e in ["^I", "^(IH|IY)$", "[AW]$", "^..$", "(?i)^uw$"])}</div><div>{"".join(f'<span data-token="{k}">{k} · {v}</span>' for k, v in counts.items())}</div><output aria-live="polite"></output></div>"""
chapter(
    data_url,
    "Regular expressions",
    "Try a pattern against all 757 phoneme labels. Matching groups light up as you type.",
    lab
    + r"""

This practice box uses the browser’s regular expression engine and recognizes an initial `(?i)` flag. The examples use syntax shared with LingSheets. Check advanced expressions in the app.

## Read a pattern

| Expression | What to look for |
| --- | --- |
| `^I` | Starts with I. IH and IY contribute 481 tokens. |
| `W$` | Ends in W. Only UW matches. |
| `^(IH|IY)$` | Group the alternatives before anchoring both ends. |
| `[AW]$` | One final A or W. Compare with `[^AW]$` for the opposite set. |
| `^..$` | Exactly two characters. A dot consumes one character. |
| `(?i)^uw$` | Match UW regardless of case. |
| `\s+` | One or more whitespace characters. Use `\s*` for zero or more. |
| `\d{2,4}` | Between two and four consecutive digits. Escape a literal period as `\.`. |

## Filter the sheet

1. Open **Data → Filter to view**. Choose phoneme, the regular expression condition and `^(IH|IY)$`. Keep row 1 as headings.
2. Apply and check the visible groups. Compare `^IH|IY$` on longer labels. Without parentheses, the start and end anchors apply to different alternatives.
3. Use **Data → Clear filter**. For a reusable flag enter `=REGEXMATCH(A2;"^(IH|IY)$")` in another column and fill down.

## Reuse captured text

On a copy, enter `=REGEXREPLACE(A2;"^(.)(.)$";"$2-$1")`. The two parenthesized groups capture I and H from the first token. The result is H-I. In **Find and replace** enable regex, set the same pattern, select a small scope and inspect one replacement before using **Replace all**. Use the **?** button to open the offline Regex reference.
""",
    "regex",
    words="regex regexp match captures patterns",
)
for name, lead, a, b, key in [
    (
        "Inspect variables",
        "Check types, levels, missing codes and distributions before analysis.",
        153,
        158,
        "variables",
    ),
    (
        "Category dropdowns",
        "Constrain new entries to existing labels and update the list later.",
        62,
        67,
        "dropdowns",
    ),
    (
        "Create and recode columns",
        "Calculate milliseconds or collapse spelling variants. Keep a copy of the input.",
        183,
        192,
        "recode",
    ),
    (
        "Join two tables",
        "Add metadata by identifier and check unmatched keys and duplicate rows.",
        193,
        208,
        "join",
    ),
    (
        "Reshape formant tracks",
        "Move between one row per token and one row per time sample.",
        209,
        None,
        "reshape",
    ),
    (
        "Import a Parquet slice",
        "Choose columns and consecutive records before opening a large file.",
        98,
        110,
        "parquet",
    ),
]:
    chapter(data_url, name, lead, part("DATA", a, b), key)
chapter(
    data_url,
    "What-if analysis",
    "Find an input, satisfy constraints or compare named scenarios.",
    part("STATISTICS", 35, 42),
    "what-if",
)

chapter(
    blocks,
    "Build your first workflow",
    "Move a filter before a regression and check which tokens enter the fit.",
    demo("blocks")
    + """

## Record the steps

1. Save a fresh copy of the MUHSIC sample. Open **View → Panes → Workflow**. Open **Statistics → Regression → Linear regression**. Fit f2_50 on f1_50. The initial model uses 757 rows.
2. Return to the input sheet. With **Data → Filter to view** keep primary stress. Open **File → View LingBlocks**. In the recorded sequence the model ran before the filter.
3. Drag the filter above the model, checking that both refer to the input tab. Uncheck a step to skip it or press Escape to cancel a drag. Choose **Apply workflow**.
4. Inspect the refitted result. With the input filter in place the sample has 433 observations. Compare the fits in the [statistics walkthrough](/lingsheets/documentation/statistics/worked-example/).

## Drafts and history

**Add block** builds a step manually. The editor lets you change its fields, duplicate it or remove it. Sheet numbers begin at 1. Check column letters and advanced zero-based indices after inserting fields. **Discard workflow** reloads the session history. Save pending drafts before editing the workbook independently.
""",
    "first-workflow",
)
chapter(
    blocks,
    "Inspect before and after",
    "Review the input distribution, missing values and changed rows at a single step.",
    part("DATA", 82, 87) + "\n\n" + part("DATA", 145, 152),
    "inspect",
)
chapter(
    blocks,
    "Export reproducible Rust",
    "Choose between the current draft and the actions already applied to the sheet.",
    r"""
## Pick the source

| What you need | Command | What it includes |
| --- | --- | --- |
| Pending field edits | LingBlocks → View Rust or Save workflow | Enabled draft blocks in their current order |
| Applied actions | File → View reproducible Rust source or Save reproducible Rust source | The committed session through its current undo position |
| A paged inspection | Workflow pane → Rust source → Refresh | A snapshot of the current workflow |
| A companion on save | File → Save As → Rust replay | A file beside the output or in the project Source folder |

## Inspect the exported file

Look for the input path, any Parquet selection and the `step!` calls with their comments. Read the control flow in this order. This is pseudocode for the practice workflow.

```
input ← open original MUHSIC CSV
sheet ← select input tab 1
visible ← filter sheet where stress equals "primary"
result ← regress f2_50 on f1_50 using visible rows
write result and input to a new workbook
```

The generated `.rs` file contains the runnable code. Preserve external lookup files, the original input and any `.edits.jsonl` companion. A session log above 8 MiB uses this sidecar. Check paths, pasted values, comments and embedded data before sharing.

"""
    + part("DATA", 124, 144)
    + "\n\n## Run from a terminal on macOS or Linux\n\nFrom the folder containing the exported script and the original CSV, choose a new output path.\n\n```sh\nrustc --edition 2024 --crate-name replay clean.csv.rs -o replay\n./replay clean.csv.backup reproduced.csv\n```\n\nCompare the row count, filters and estimates to the interactive run. Graph builds write numbered SVGs next to the output.",
    "export-rust",
)
chapter(
    blocks,
    "Apply to another workbook",
    "Load the embedded actions for review and resolve sheet and file references.",
    part("DATA", 88, 96) + "\n\n" + part("GRAPHS").split("## Reproduce an analysis or plot")[-1],
    "replay",
)
chapter(
    blocks,
    "History and backups",
    "Separate original-input backups from commands and crash recovery.",
    part("DATA", 111, 123) + "\n\n" + part("DATA", 135, 152),
    "history",
)
ref(
    blocks,
    "WORKFLOWS",
    "Reproduce a vowel study",
    "Follow the research workflow, numerical checks and replay settings.",
    "study",
)
chapter(
    sharing,
    "Host or join a sheet",
    "Prepare a separate sheet if you need to keep any rows private.",
    part("DATA", 25, 37),
    "host-and-join",
)
chapter(
    sharing,
    "Cursors and connections",
    "Locate collaborators, manage cursor visibility and check synchronization.",
    part("DATA", 38, 43)
    + "\n\n## Reconnect safely\n\nSave local changes first. Confirm that the host is still running, the address belongs to the intended network and the current invitation is valid. If sorting or another structural operation ended sharing, compare unsynced edits before joining the replacement session.",
    "cursors",
)
chapter(
    sharing,
    "Permissions and protected ranges",
    "Issue separate invitations, limit edits and inspect cell history.",
    demo("sharing") + "\n\n" + part("DATA", 44, 51),
    "permissions",
)
chapter(
    sharing,
    "Share an extract or figure",
    "Choose what to send when a live connection is unnecessary.",
    """## Send only visible rows

Create a separate non-native extract with **Export visible rows only**. Reopen it and check the columns, row count and first and last records. A normal workbook save keeps hidden rows. A live invitation sends every cell on the selected sheet.

## Share an image

Use **Generate final graph** and export SVG or PNG for a static figure. A report snapshot can combine results, charts and notes. Inspect labels and annotations before distribution.

## Share an interactive graph

An HTML export can include hidden groups, non-displayed table pages and observations behind summaries. Opening it offline does not remove these data. Create a separate input with approved rows and columns before generating an interactive export. Check Rust histories for paths and deleted values as well.""",
    "exports",
)
chapter(
    config,
    "Appearance and layout",
    "Choose a theme, change fonts and recover hidden controls.",
    """## Personalize the interface

1. Open **View → Appearance**. Choose the theme, accent and default font. Use a local TTF or OTF file to add a font, then choose **Save changes**. Check IPA coverage before sharing a workbook.
2. Under **Workspace** arrange the formula bar, grid, status bar, sheet tabs and column headings. Switch column letters to numbers here. **Top icons**, **Toolbar controls** and **Menus** each have separate lists. Drag handles to reorder components.
3. Press **Ctrl+Alt+R** to restore hidden components. Use the worksheet formatting toolbar to change specific cells independently of the default.

"""
    + part("DATA", 52, 61),
    "appearance",
)
chapter(
    config,
    "Files and recovery",
    "Choose a file format and plan room for temporary files, backups and native objects.",
    part("GUIDE", 171, 211),
    "files",
)
chapter(
    config,
    "Projects and working directories",
    "Set a working folder and override the destinations for History, LingBlocks, Source, Models and Graphs.",
    part("DATA", 7, 24),
    "working-directories",
)
chapter(
    config,
    "Shortcuts and global options",
    "Review account preferences, automatic model refresh, compute devices and display choices.",
    """## Keyboard and display

Open **Help → Keyboard shortcuts**. Select the command and press its new binding. Try it in a blank workbook. Use **View → Minimize toolbar** for extra space and **View → Panes → Sheets only** to return to the grid.

## Automatic updates

"""
    + part("STATISTICS", 21, 21)
    + "\n\n## Computing preferences\n\n"
    + part("HARDWARE", 3, 9)
    + "\n\n## Local storage\n\nAppearance settings and graph templates belong to this account. A template takes its own copy of palette settings. A saved `.lsheet` carries the workbook’s variable definitions, filters, formulas and embedded content. Project changes only redirect future saves.",
    "global-options",
)
ref(
    config,
    "HARDWARE",
    "CPU, GPU and NPU settings",
    "Inspect verified kernels, automatic fallback and optional acceleration.",
    "hardware",
)
ref(
    config,
    "GUIDE",
    "Desktop user guide",
    "Installation, the guided tour, file compatibility, limits and build instructions.",
    "user-guide",
)
ref(
    data_url,
    "DATA",
    "Data and workflow reference",
    "Review data tools, transformations, replay and sharing in one place.",
    "reference",
)
for title, lead, start, end, short in [
    (
        "Make a graph",
        "Map variables in Geoms, preview a sample and export the final result.",
        "## Make a graph",
        "## Plot choices",
        "editor",
    ),
    (
        "Vowel plots",
        "Reverse both formant axes. Compare words, individual tokens and covariance ellipses.",
        "### Vowel ellipses and text",
        "### Tables,",
        "vowels",
    ),
    (
        "Colors and axes",
        "Choose a palette, highlight categories, edit scales and add layers.",
        "### Style and layers",
        "### Geographic maps",
        "style",
    ),
    (
        "Maps and projections",
        "Plot locations, join boundaries and change projections.",
        "### Geographic maps",
        "### Sampling",
        "maps",
    ),
    (
        "Rows and sampling",
        "Control which observations contribute to the plotted summaries.",
        "### Sampling",
        "### Interactive controls",
        "sampling",
    ),
    (
        "Animation and export",
        "Choose interactive controls, animation states and output formats.",
        "### Interactive controls",
        "### Design references",
        "export",
    ),
    (
        "Templates and reports",
        "Save graph settings and arrange figures on a report canvas.",
        "## Graph templates",
        "## Make a graph",
        "templates",
    ),
]:
    text = part("GRAPHS")
    key = {
        "vowels": "g0",
        "maps": "g54",
        "style": "g5",
        "editor": "g2",
        "sampling": "g9",
        "export": "g18",
        "templates": "g66",
    }[short]
    chapter(graph, title, lead, chart(key) + "\n\n" + text[text.index(start) : text.index(end)], short)
ref(
    graph,
    "GRAPHS",
    "Graph editor reference",
    "Inputs, layout compatibility, axis scales, export controls and reproducibility.",
    "reference",
)


# Recompute practice results from the unmodified sample. Never substitute the benchmark fixtures.
def fit_table():
    table = "| Selection | n | Intercept | F1 slope | Slope SE | 95% slope interval | R² |\n|---|---|---|---|---|---|---|\n"
    for name, df in [("All tokens", sample), ("Primary", sample[sample.stress == "primary"])]:
        r = scipy.linregress(df.f1_50, df.f2_50)
        d = scipy.t.ppf(0.975, len(df) - 2) * r.stderr
        table += f"|{name}|{len(df)}|{r.intercept:.3f}|{r.slope:.4f}|{r.stderr:.4f}|{r.slope - d:.4f} to {r.slope + d:.4f}|{r.rvalue**2:.4f}|\n"
    return table


chapter(
    statistics,
    "Fit and check a model",
    "Use midpoint F1 to predict F2, then move the stress filter and compare the estimates.",
    download()
    + r"""

## Prepare and fit

1. Open the sample. Confirm that the first row contains the five headings. Clear existing filters. Under **Statistics → Regression → Linear regression** select **Frequentist**.
2. Choose E (f2_50) as the response and D (f1_50) as the sole predictor. Keep an intercept and ordinary errors. Leave groups and weights empty. Choose **Run analysis**.
3. Check N, the two coefficient rows and R². On the source sheet use **Data → Filter to view** to keep primary stress. Run as a new analysis so the first table remains available.

## Values to check

"""
    + fit_table()
    + r"""
These reference values use ordinary least squares with an intercept on the downloaded CSV. The slope estimates the expected F2 change per Hz of F1. Multiply it by 100 to describe a 100 Hz change. The intercept refers to zero F1, outside the sample. The two fits share observations and do not form an independent two-sample test.

## Reproduce the calculation

```
for subset in [all tokens, primary stress only]:
    x, y ← finite pairs of F1 and F2
    dx, dy ← x − mean(x), y − mean(y)
    slope ← sum(dx * dy) / sum(dx²)
    intercept ← mean(y) − slope * mean(x)
    residual ← y − intercept − slope * x
    variance ← sum(residual²) / (length(x) − 2)
    SE ← sqrt(variance / sum(dx²))
    limits ← slope ± t_quantile(0.975, length(x) − 2) * SE
    R² ← 1 − sum(residual²) / sum(dy²)
```

## Check the model

"""
    + chart("g0")
    + r"""

This figure shows the full sample with the conventional reversed formant axes. The regression puts F1 on the predictor side. Color reveals five clusters. Inspect residuals, check influential observations, then compare a fit including phoneme. The sample lacks speaker IDs. These classical intervals assume independent errors and do not account for repeated speakers.

"""
    + part("STATISTICS", 47, 78),
    "worked-example",
)
chapter(
    statistics,
    "Test settings and result tables",
    "Choose missing-value rules, assumptions, exact tests, intervals, effects and report options.",
    part("CLASSICAL", 5, 64) + "\n\n" + part("INTEGRATION", 34, 43) + "\n\n" + part("STATISTICS", 224, 244),
    "settings",
)
chapter(
    statistics,
    "Comparisons and effect sizes",
    "Separate the choice of comparison from multiplicity correction and read confidence limits.",
    part("CLASSICAL", 65, 127)
    + r"""

## Pairwise calculations

Let $m$ be the number of comparisons within one response and $p_{(i)}$ their ordered method probabilities. A comparison procedure can already account for its family. A separate adjustment acts on these method probabilities.

| Procedure | How to read the result |
|---|---|
| Tukey HSD and Tukey–Kramer | Compare $q=\lvert\bar x_i-\bar x_j\rvert/\sqrt{MSE(1/n_i+1/n_j)/2}$ with the studentized range. Equal n gives HSD. |
| Games–Howell | Replace $MSE/n_i$ with $s_i^2/n_i$ in each component and use Welch pair df. |
| Scheffé | Compare squared contrast t with $(k-1)F_{1-\alpha,k-1,\nu}$ to cover arbitrary contrasts. |
| Dunnett | Compare each treatment with the selected control using their shared covariance. Keep control labels fixed. |
| Fisher LSD and pairwise Welch | Use the residual mean square for LSD or individual group variance contributions for Welch. |
| Dunn and Conover–Iman | Compare mean pooled ranks. Dunn uses the null rank variance. Conover–Iman uses the pooled residual rank variation. |
| Dwass–Steel–Critchlow–Fligner | Rerank each pair and compare the standardized rank separation with a range reference. |
| Nemenyi | Compare rank means against a critical difference. Use the matched version after ranking within subjects. |
| Paired t, signed rank and Mann–Whitney | Use aligned within-row differences for the first two. Mann–Whitney compares independent samples. |

## Extra corrections

Cap adjusted probabilities at one. Return them to the original contrast order after sorting.

| Choice | Rule |
|---|---|
| None | Retain the procedure p-value. |
| Bonferroni | Multiply every probability by $m$. |
| Šidák | Use $1-(1-p)^m$ under the corresponding independence assumption. |
| Holm | Take running maxima of $(m-i+1)p_{(i)}$. |
| Holm–Šidák | Take running maxima of $1-(1-p_{(i)})^{m-i+1}$. |
| Hochberg | Take reverse running minima of $(m-i+1)p_{(i)}$. Check dependence assumptions. |
| Hommel | Use closed testing with Simes local tests on intersection families. |
| Benjamini–Hochberg | Take reverse running minima of $mp_{(i)}/i$ for false discovery rate control under suitable dependence. |
| Benjamini–Yekutieli | Multiply the BH values by $\sum_{j=1}^m1/j$ to allow arbitrary dependence. |

```
for each response:
    contrasts ← estimable pairs for the chosen family
    raw ← two-sided reference probabilities
    method ← comparison procedure applied to contrasts
    adjusted ← optional correction(method)
    decision ← adjusted below the chosen alpha
    display difference, SE, df, interval and all three probabilities
```
""",
    "comparisons",
)
chapter(
    statistics,
    "Diagnostics and equations",
    "Look up formant scaling, group contrasts, fitting objectives and prediction metrics.",
    part("STATISTICS", 203, None),
    "equations",
)
chapter(
    statistics,
    "How the tables are calculated",
    "Read distribution checks, effect estimates, contrasts, BCa intervals and cell counts alongside their equations.",
    (root / "tools/table-notes.md").read_text(),
    "table-notes",
    "TOST Welch bootstrap Lilliefors Shapiro–Wilk Anderson–Darling Jarque–Bera",
)
ref(
    statistics,
    "STATISTICS",
    "Statistical methods reference",
    "Model setup, family choices, equations and original method references.",
    "reference",
)
ref(
    statistics,
    "CLASSICAL",
    "Classical tests and tables",
    "Review assumptions, comparison families, resampling and power calculations.",
    "classical",
)
ref(
    statistics,
    "PROCEDURES",
    "Mixed models and trajectories",
    "Choose group structures, smooths, clusters and vowel-space screens.",
    "procedures",
)
ref(
    statistics,
    "INTEGRATION",
    "Estimation and inference",
    "Compare ML and REML, random slopes, robust errors and likelihood methods.",
    "inference",
)
ref(
    statistics,
    "ANALYSES",
    "Results and analysis projects",
    "Save model inputs, inspect output sheets, set up variables and replace data.",
    "projects",
)
ref(
    statistics,
    "MACHINE_LEARNING",
    "Machine learning",
    "Compare 17 learners, validation splits, training controls and prediction tables.",
    "machine-learning",
)
ref(
    statistics,
    "VALIDATION",
    "Validation record",
    "Inspect independent R, SciPy, statsmodels and certified reference comparisons.",
    "validation",
)

bench = source / "benchmarks"
for f in ["streaming-regression.csv", "1.21-first-filter.csv", "model-workflows.csv", "1.21-regression.csv"]:
    copyfile(bench / f, root / "assets/data" / f)
ref(
    perf,
    "BENCHMARKS",
    "Benchmark methods and trials",
    "Inspect full precision timings, coefficients, reproducibility commands and earlier measurements.",
    "benchmarks",
)
ref(
    perf,
    "FILTERING",
    "Filtering internals",
    "Trace projection caches, predicate evaluation, storage and repeated queries.",
    "filtering",
)
ref(
    perf,
    "TRAINING_BENCHMARK",
    "Training benchmarks",
    "Run the dedicated training benchmark and interpret its separate phases.",
    "training",
)
chapter(
    perf,
    "Memory and processor settings",
    "Understand resident memory, disk usage, validation and accelerator fallback.",
    part("GUIDE", 191, 201) + "\n\n" + part("HARDWARE", 3, 51),
    "hardware",
)
performance_title = "Performance"
performance_body = (
    """## 10 million rows, 130 million fields

The 1.21 benchmark fits `nasalance ~ duration + f1 + f2` with an intercept to a 1,105,975,969-byte synthetic CSV. The Linux x86-64 worker used an AMD EPYC 9V74. The applicable Rayon, data.table, OpenMP and OpenBLAS pools used four threads. These are the project’s published measurements.

"""
    + metrics()
    + """

## Why opening and fitting differ

An index records row locations. The streaming regression parses the selected numeric fields in batches and merges centered QR factors. The caller can read the next batch while workers fit the current one. This limits the number of observations held at once. R and Python paid for materializing all 13 fields before fitting. Independent memory and timing measurements can change with the chosen importer and solver.

The LingSheets streaming median fit fell from 17.902 s to 1.094 s relative to its earlier implementation. The new runs ranged from 0.63 to 1.27 s. The maximum coefficient difference was 1.08 × 10⁻¹⁰ against R and 3.55 × 10⁻¹⁴ against NumPy. The synthetic outcome was drawn independently of the predictors.

"""
    + download("streaming-regression.csv", "All 15 regression trials")
    + """

## What peak memory includes

Peak RSS is the process high-water mark through fitting. The 19,980 KiB streaming median is about 19.5 MiB. Temporary files and the external filesystem cache are outside RSS. An open desktop window, edited cells, a large plot or case-level diagnostics can add memory. This benchmark excludes startup and rendering. The ordinary streaming path is available for eligible numeric linear and polynomial fits on sheets of at least 2,048 rows. Weights, custom missing codes and more elaborate designs can change the execution path.

## CPU and acceleration

The timings report elapsed time and configured worker counts. They do not measure CPU utilization, energy use or scaling across core counts. Four workers need not occupy four cores continuously. File reads, parsing and reductions compete for time. Use **File → Hardware & performance** to check eligible kernels on your computer. GPU and NPU checks compare returned values with a CPU reference. Small jobs and unsupported operations can stay on the CPU.

## First filter

"""
    + part("BENCHMARKS", 95, 109)
    + "\n\n"
    + download("1.21-first-filter.csv", "First filter measurements")
    + "\n\n"
    + part("BENCHMARKS", 53, 77)
    + "\n\n"
    + download("model-workflows.csv", "All 42 model trials")
    + """

## Repeat the comparison

Use the generator and commands in [Benchmark methods and trials](/lingsheets/performance/benchmarks/). Match the OS, cache state, columns and thread limits, rotate the tool order, and verify row IDs or estimates before comparing times. Report median total time separately from the phase medians. Repeat with cold data when first access is the condition of interest."""
)


def records(file, n, cols):
    rows = [x.split("|", cols - 1) for x in (root / "tools" / file).read_text().splitlines() if x]
    assert [int(x[0]) for x in rows] == list(range(n))
    return [x[1:] for x in rows]


graph_notes = records("graphs.txt", 117, 4)
layer_notes = records("layers.txt", 22, 5)
test_notes = records("statistics.txt", 82, 6)
gallery = defaultdict(list)
sequence = defaultdict(list)


def add_entry(hub, kind, i, title, family, lead, body, words=""):
    prefix = {"g": "graphs", "l": "layers", "s": "methods"}[kind]
    path = hub + prefix + "/" + slug(title) + "/"
    page(path, title, lead, body, hub, False, words + " " + family)
    gallery[hub].append((family, path, kind + str(i)))
    sequence[hub].append(path)
    pages[path]["family"] = family


def graph_entry(i, is_layer=False):
    kind = "l" if is_layer else "g"
    key = kind + str(i)
    a = plots[key]
    if is_layer:
        title = layers[i]
        family = section_of(i, layer_families)
        lead, controls, meaning, eq = layer_notes[i]
        choice = f"Choose **{kinds[a['kind']]}** as the primary graph. Under **Geoms → Add feature → {family}** select **{title}**."
    else:
        title = kinds[i]
        family = section_of(i, families)
        lead = helptext[i]
        controls, meaning, *formula = graph_notes[i]
        eq = formula[0] if formula else ""
        choice = f"Open **Geoms → Primary graph type → {family} → {title}**."
    hint = (
        "Drag to orbit. Use the arrows to turn the plot or play a rotation."
        if a["dim3"]
        else "Use + and − to zoom. Drag the plot to pan and use the circular arrow to reset."
    )
    if is_layer:
        hint = "Toggle Show layer to compare with the base plot. Drag to pan and use + or − to zoom."
    elif i == 0:
        hint = "Toggle the ellipses and change their level. Drag to pan and use + or − to zoom."
    elif i in [9, 13, 34, 35, 36, 106]:
        hint = "Change Bins and compare the result. Drag to pan and use + or − to zoom."
    body = (
        chart(key)
        + "\n\n"
        + f'<div class="plot-actions">{download(a["csv"], "Example CSV")}<small>{hint}</small></div>'
    )
    dataset = a["src"] + (" · 757-row sample" if a["src"] == "MUHSIC vowels" else "")
    body += f"\n\n## Prepare the data\n\nStart with **File → Toy Data → {dataset}**. {a['prep']} The example CSV above already contains the fields for this plot."
    if not is_layer and i in [58, 62, 63, 116]:
        body += "\n\n" + download("washington-grid.geojson", "Grid boundaries · GeoJSON")
    body += (
        "\n\n## Set up the graph\n\nOpen the CSV, choose **Graphing → New graph** and open the graph editor with **Ctrl+Shift+G** if needed. "
        + choice
        + "\n\n| Control | Field or value |\n|---|---|\n"
    )
    for label, value in a["fields"].items():
        body += f"| {label} | `{value}` |\n"
    if a["reverse"]:
        body += "| Axes | Reverse X and Y |\n"
    if not is_layer and i in [9, 13, 34, 35, 36, 106]:
        body += "| Bins | " + str(a["bins"]) + " |\n"
    body += (
        "\n## Adjust the preview\n\n"
        + controls
        + "\n\n**Rows → All rows** keeps the full example for the final plot. The preview reads at most 640 rows per geom. Select **Generate final graph** and check the reported sample before comparing results.\n\n## Read the result\n\n"
        + meaning
    )
    if eq:
        body += "\n\n$$\n" + eq.strip("$") + "\n$$"
    if not is_layer and i in (9, 13, 36, 34, 35, 42, 48, 52, 106):
        code = {
            9: "count ← frequency in each bin\nplot adjacent bars with height count",
            13: "count ← frequency in each bin\nconnect (bin midpoint, count) in order",
            36: "within each bin, stack one point for each row",
            34: "assign each pair to the closest hexagonal center\ncolor each hexagon by count",
            35: "assign each pair to a rectangle\ncolor each rectangle by count",
            42: "group identical (x, y) pairs\nset radius proportional to square root of multiplicity",
            48: "for each distinct x, sort y and interpolate at quantile p\nconnect the quantiles in x order",
            52: "smooth the counts over neighboring cells\nshade the grid by the resulting density",
            106: "form a rectangular count grid\ntrace equal-count contours within neighboring cells",
        }[i]
        body += "\n\n```\nfor each plotted series:\n    " + code.replace("\n", "\n    ") + "\n```"
    body += (
        "\n\n## Save and reuse\n\nChoose **Export → SVG** for a scalable figure. Use **Templates** to save the styling. To restore the variable mappings and layers too, enable **Also load graph type, layers, labels and column settings**. See [sampling]("
        + graph
        + "sampling/) and [export options]("
        + graph
        + "export/)."
    )
    add_entry(graph, kind, i, title, family, lead, body, " ".join(a["fields"].values()))


for family, ids in families.items():
    for i in ids:
        graph_entry(i)
for family, ids in layer_families.items():
    for i in ids:
        graph_entry(i, True)


# Worked examples and links from each statistics method.
def toy(i):
    f = sample.f1_50
    a, b = [sample[sample.phoneme == q].f1_50 for q in ("IH", "IY")]
    by = [d.f1_50 for _, d in sample.groupby("phoneme")]
    if i == 3:
        return fit_table()
    if i in (28, 46, 11, 12, 45, 50, 51, 65, 66, 70):
        rows = ["| Phoneme | N | Mean F1 (Hz) | SD | Median |", "| --- | --- | --- | --- | --- |"]
        for ph, d in sample.groupby("phoneme", sort=False):
            t = d.f1_50
            rows.append(f"| {ph} | {len(t)} | {t.mean():.2f} | {t.std():.2f} | {t.median():.2f} |")
        if i == 11:
            r = scipy.f_oneway(*by)
            rows.append(
                f"\nFor all 757 tokens the one-way check gives F(4, 752) = {r.statistic:.3f}. This teaching fit assumes independent observations."
            )
        return "\n".join(rows)
    if i == 29:
        return f"The mean F1 is {f.mean():.3f} Hz. Against 400 Hz the sample gives t = {scipy.ttest_1samp(f, 400).statistic:.4f} with 756 df."
    if i == 30:
        r = scipy.ttest_ind(a, b, equal_var=False)
        return f"IH appears first (n = 326) and IY second (n = 155). The F1 difference is {a.mean() - b.mean():.3f} Hz. Expect Welch t = {r.statistic:.4f}, df = {r.df:.2f} and two-sided p = {r.pvalue:.4f}."
    if i in (24, 42):
        return f"The 757 F1 and F2 pairs give Pearson r = {sample.f1_50.corr(sample.f2_50):.5f} and Spearman ρ = {sample.f1_50.corr(sample.f2_50, method='spearman'):.5f}. Neither coefficient separates vowel categories."
    if i in (37, 48, 49):
        table = pd.crosstab(sample.phoneme, sample.stress)
        return (
            "| Phoneme | None | Primary | Secondary |\n|---|---|---|---|\n"
            + "\n".join(f"| {k} | {a} | {b} | {c} |" for k, (a, b, c) in table.iterrows())
            + "\n\nCheck the full counts before restricting to two levels. Rare secondary-stress cells warrant particular care."
        )
    if i == 39:
        return f"IY occurs 155 times out of 757, a proportion of {155 / 757:.4f}. The exact two-sided test against 0.2 gives p = {scipy.binomtest(155, 757, 0.2).pvalue:.4f}."
    if i == 40:
        return f"Equal proportions imply 151.4 tokens per category. The five counts give χ² = {scipy.chisquare(list(counts.values())).statistic:.3f} on 4 df."
    if i == 77:
        return "The sample has no missing entries. On a duplicate, clear C2 and D3. Expect two incomplete records and 755 complete records across the five columns."
    if i in (0, 1):
        return f"The pooled F1 mean is {f.mean():.3f} Hz. " + (
            f"The first standardized value is {(f[0] - f.mean()) / f.std():.4f}."
            if i == 0
            else f"Using F1 and F2 the pooled average spacing is {((f / 0.5 + sample.f2_50 / 1.5) / 2).mean():.4f} Hz."
        )
    return ""


codes = {
    30: """a, b ← F1 for IH, F1 for IY
v1, v2 ← variance(a)/size(a), variance(b)/size(b)
t ← (mean(a) − mean(b) − null) / sqrt(v1+v2)
df ← (v1+v2)² / (v1²/(size(a)−1) + v2²/(size(b)−1))
p ← 2 × upper_tail_t(abs(t), df)""",
    69: """observed ← between_SS / total_SS
repeat B times with recorded seed:
    permute group labels while keeping group sizes
    count statistics at least as large as observed
return (count + 1) / (B + 1)""",
    19: """select k initial centers
repeat up to 200 times:
    assign each case to its nearest center
    replace each center by its assigned mean
    stop when assignments stabilize
compare within-cluster sums and group sizes""",
    56: """at_risk ← total cases
survival ← 1
for time in ordered distinct times:
    survival ← survival × (1 − events[time] / at_risk)
    at_risk ← at_risk − events[time] − censored[time]""",
    80: """collect complete rows and integer level identifiers
repeat until the group means have converged:
    for each absorbed factor:
        subtract each level mean from y and predictors
fit least squares on the residualized columns
adjust residual df for absorbed rank""",
    74: """choose the test, effect and significance level
if solving for sample size:
    bracket N until power reaches target
    narrow to smallest eligible N with sufficient power
evaluate once more after rounding group sizes""",
    26: """construct cubic bases and difference penalty
for each smoothing candidate:
    solve penalized normal equations
    retain generalized cross-validation score
use lowest GCV candidate
evaluate fitted means and pointwise intervals on grid""",
}


def test_entry(i):
    title = methods[i]
    family = section_of(i, tests)
    route = "Statistics → " + (family + " → " if i < 80 else "") + title
    if i < 2:
        route = "Data → Linguistics → Normalization → " + title
    lead, variables, options, read, formula = test_notes[i]
    norms = i in [0, 1]
    output = (
        "Review the destination, then apply the normalization."
        if norms
        else "Choose **Run analysis**. Open the result sheet, or use **View → Panes → Statistics** to return to a saved result."
    )
    if i >= 80:
        output = "Run the model. Reopen its linked results under **View → Panes → Statistics**."
    if i == 79:
        output = (
            "Run with the full results sheet first. Enable exclusion only after reviewing the flagged rows."
        )
    body = f"""<div class="route">{ico("mouse-pointer-2")}<span>{esc(route)}</span></div>

## Set up the analysis

1. {variables}
2. {options}
3. {output}

## Read the output

{read}

## Calculation

$$
{formula}
$$"""
    if i in codes:
        body += "\n\n```\n" + codes[i] + "\n```"
    worked = toy(i)
    if worked:
        body += (
            "\n\n## Check with MUHSIC\n\n"
            + worked
            + "\n\n"
            + download()
            + "\n\nThese calculations illustrate the controls. Token-level tests assume independent cases. The sample has no speaker identifier."
        )
    extra = ""
    if i in (26, 27):
        extra = part("STATISTICS", 86, 115)
    if i in (28, 46, 77):
        extra = part("CLASSICAL", 30, 39)
    if i in (29, 30, 31, 32, 33, 47, 62, 64):
        extra = part("CLASSICAL", 40, 64)
    if i in (11, 12, 35, 44, 45, 52, 53, 67, 68, 69, 70):
        extra = part("CLASSICAL", 65, 83)
    if i in (37, 38, 39, 40, 48, 49, 71, 72, 73, 75):
        extra = part("CLASSICAL", 108, 115)
    if i == 74:
        extra = part("CLASSICAL", 116, 127)
    if i in [41, 54]:
        extra = (
            "## Additional output\n\n"
            + part("STATISTICS", 134 if i == 41 else 135, 134 if i == 41 else 135)
            .strip("| ")
            .split("|")[-1]
            .strip()
        )
    if i == 79:
        extra = part("PROCEDURES").split("## Convex hull density removal")[-1].split("## Rust console")[0]
    if i in [0, 1, 2, 13]:
        extra = part("STATISTICS", 143, 172)
    if i in (3, 4, 9):
        extra = part("INTEGRATION", 5, 33)
    if i in (24, 25, 42, 43):
        extra = part("STATISTICS", 295, 313)
    if i in (20, 21, 19, 59):
        extra = part("STATISTICS", 194, 202)
    if i in (80, 81):
        extra = part("STATISTICS", 23 if i == 80 else 29, 28 if i == 80 else 34)
    if extra:
        body += "\n\n" + extra
    for cluster, section in [
        ((28, 46, 77), "distribution-tables"),
        ((29, 30, 31, 63), "estimates-and-equivalence"),
        ((11, 12, 35, 44, 45, 52, 53, 67, 68, 69, 70), "variance-and-fitted-contrasts"),
        ((37, 38, 39, 40, 48, 49, 71, 72, 73, 75), "contingency-tables-and-agreement"),
        ((32, 33, 34, 36, 47, 55, 57, 58, 62, 64), "bootstrap-intervals"),
    ]:
        if i in cluster:
            body += "\n\n[See the calculation step by step](" + statistics + "table-notes/#" + section + ")"
    body += (
        "\n\n## Related reference\n\n[Settings and result tables]("
        + statistics
        + "settings/) · [Equations and diagnostics]("
        + statistics
        + "equations/) · [Comparisons and effect sizes]("
        + statistics
        + "comparisons/) · [Model options]("
        + statistics
        + "reference/)"
    )
    add_entry(statistics, "s", i, title, family, lead, body)


for family, ids in tests.items():
    for i in ids:
        test_entry(i)
for k, (name, ic, lead) in sections.items():
    page(docs + k + "/", name, lead, "", docs)
page(
    perf,
    "Performance",
    "Compare opening, regression and first-filter times, then inspect memory use and hardware settings.",
    performance_body,
)
page(
    docs,
    "Documentation",
    "Learn the spreadsheet with a small vowel dataset, or jump to a specific tool, plot or statistical test.",
)
