import json
import re
from collections import defaultdict
from html import escape as esc
from shutil import copyfile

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
from ui import (
    btn,
    capture,
    chart,
    demo,
    docs,
    gallery_view,
    graph,
    ico,
    metrics,
    palettes,
    panes,
    perf,
    plots,
    sections,
    sheets,
    statistics,
)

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


def section(app, path, title, icon, lead, body=""):
    url = app.docs + path + "/"
    page(url, title, lead, body, group=app.docs)
    pages[url]["icon"] = icon
    return url


def guide(app, lead, title, intro, start, label, art, related=None):
    page(app.docs, "Documentation", lead)
    url, text = related or (app.extra, app.reference)
    pages[app.docs]["quick"] = f"""<div class="quick"><div class="eyebrow">Start here</div><h2>{esc(title)}</h2><p>{esc(intro)}</p><div class="actions">{btn(start, label)}{btn(url, text, "arrow-right", "text")}</div><img alt="" src="/assets/media/{art}.svg"></div>"""


def ref(group, file, title, lead, short):
    refs[file] = chapter(group, title, lead, part(file, 2), short)


def part(file, start=1, end=None):
    lines = (source / "markdowns" / (file + ".md")).read_text().splitlines()
    s = "\n".join(lines[start - 1 : end])
    s = re.sub(r"^!\[.*?\]\(.*?\)\s*$", "", s, flags=re.M)
    s = re.sub(r"<img[^>]*>", "", s)
    s = re.sub(r"^## 1\.6[a-f] · ", "## ", s, flags=re.M)
    if file == "GUIDE":
        s = re.sub(r"^While the repository is private,.*$", "", s, flags=re.M)
        s = re.sub(
            r"## Build the current Windows app.*?## Try a dataset",
            "## Downloads\n\n[Public releases](https://github.com/linguistneo/releases)\n\n## Try a dataset",
            s,
            flags=re.S,
        )
        s = s.replace("from [its own repository](../toy%20data)", "from the data repository")
    return s.strip()


def download(file="vowels.csv", title="Download the vowel sample"):
    return f'<a class="download" download href="/assets/data/{file}">{ico("download")}{title}</a>'


def lesson(title, lead, steps, check, mode):
    topics = {
        "paste": "Paste special",
        "freeze": "Freeze headings",
        "comment": "Add a comment",
        "image": "Insert an image",
    }
    sequence = "\n".join(f"{j}. {txt}" for j, txt in enumerate(steps.split("|"), 1))
    chapter(
        category,
        title,
        lead,
        "\n\n".join((f"## {topics[m]}\n\n" if m in topics else "") + demo(m) for m in mode.split())
        + "\n\n"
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
    "Choose **File → Toy Data → Vowels · 757-row sample**. You can also download the CSV below and press **Ctrl+O**.|Check the first row. A is phoneme, B is stress, C is duration in seconds and D and E are midpoint F1 and F2 in Hz.|Use **Save As** to save a native `.lsheet` workbook. Use a fresh name for experiments.",
    "Row 2 begins with IH and primary. The last observation is on row 758. For a temporary practice workbook choose **Help → Tutorial**. Finishing or leaving the tour discards its practice edits.",
    "open",
)
lesson(
    "Duplicate a sheet or workbook",
    "Keep an untouched version before trying a transformation.",
    "Right-click the **Vowels** tab at the bottom. Choose **Duplicate**.|Right-click the new tab, choose **Rename** and call it Practice. Drag the tab next to the original.|To make an independent file containing every sheet, choose **File → Make a copy**. Pick a different name. To export one tab use **Save this sheet…** on its menu.",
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
    "fill paste",
)
lesson(
    "Rows, columns and frozen headers",
    "Make room for new data and keep the headings visible.",
    "Click a column letter or row number. Drag across headings or Shift-click to extend. Right-click to insert or delete the selected range. Clear filters before structural edits.|Drag a divider to resize. Double-click to reset or enter a size in **Format**.|Choose **View → Freeze rows and columns** and freeze the first row and first column. Use **Ctrl+0** to reset zoom.",
    "Scroll down and to the right. Phoneme names and the heading row should stay visible. For separate scroll positions choose **View → Split worksheet**.",
    "column freeze",
)
lesson(
    "Write a formula",
    "Use cell addresses, ranges and a conditional expression.",
    "In an empty column enter `=AVERAGE(C2:C758)`. Use a period for the decimal point and semicolons between arguments.|Try `=IF(C2>0;D2/C2;0)` in a spare cell. Press **ƒx** to search available functions.|Copy `=C2/$C$2` down. The first address moves and the second stays fixed. `$C2` locks the column and `C$2` locks the row.",
    "The first ratio is 1. The next compares C3 with C2. Start formula text with an apostrophe to store it literally. See the [function index]("
    + category
    + "formulas/).",
    "formula",
)
lesson(
    "Find and replace",
    "Limit a replacement to a selected area.",
    "On the practice tab select A2:A758. Press **Ctrl+F** and choose **Selection**.|Search for `IH`. Inspect a hit, replace one occurrence with `ɪ`, then decide whether to use **Replace all**.|Select sheet or workbook scope to search beyond the selection. Enable regular expressions for captures such as `$1`.",
    "Use Undo before continuing. Under a filter, selection-based replacements skip hidden rows. See [regular expressions]("
    + data_url
    + "regex/) to practice first.",
    "find",
)
lesson(
    "IPA, comments and images",
    "Annotate observations without overwriting a measurement.",
    "Choose **Insert → Special characters** or **Ctrl+Shift+U**. Search IPA or Unicode and insert a symbol in a spare cell.|Right-click a measurement and choose **Add comment**. Hover over its corner to read the note.|Select a cell, then **Insert → Image in cell** for PNG, JPEG or BMP. Use **Insert in cell** in the graph editor for a chart snapshot.",
    "Embedded objects preserve the underlying value. Save as `.lsheet` and reopen to verify the note and object. Pictures are resized to at most 720 pixels on the long edge. Keep the original for printing.",
    "symbols comment image",
)
chapter(
    category,
    "Save, undo and recover",
    "Understand the session journal, backups and native saves.",
    demo("saving")
    + "\n\n## Recover an interrupted session\n\n"
    + demo("recovery")
    + "\n\n"
    + part("DATA", 111, 123)
    + "\n\n"
    + part("DATA", 145, 152)
    + "\n\n"
    + part("INTEGRATION", 55, 62),
    "save-and-recover",
)
chapter(
    category,
    "Grid and keyboard reference",
    "Look up common shortcuts and toolbar commands.",
    capture("keys", "Keyboard shortcuts and current bindings.") + "\n\n" + part("GUIDE", 107, 148),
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
    demo("heading")
    + "\n\nIn the vowel sample, open B, deselect all and check **primary**. Expect 433 data rows. Add an F1 range of 200 through 600 Hz on D. Clear D to return to the 433 rows.\n\n"
    + part("DATA", 68, 81),
    "column-filters",
)
chapter(
    data_url,
    "Combine and save filters",
    "Decide whether to hide observations or remove them from the working copy.",
    demo("filter")
    + "\n\n## Filter from the toolbar\n\nSelect a cell, then click the funnel in the top bar. **View matches** keeps the heading and all matching observations.\n\n"
    + part("DATA", 159, 182)
    + "\n\n## Try an equation\n\n"
    + demo("equation")
    + '\n\nUse the sample and enter the expression below in **Use an equation instead**. Verify that each visible token has primary stress and a duration of at least 100 ms.\n\n```\nAND([stress]="primary";[duration]>=0.1)\n```\n\n'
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
    + "\n\n"
    + demo("regex")
    + "\n\n"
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
    example = {
        "variables": capture("variables", "Variable types, levels and missing values."),
        "dropdowns": demo("dropdown"),
        "join": demo("combine"),
        "reshape": demo("reshape"),
        "recode": demo("recode-menu"),
    }.get(key, "")
    chapter(data_url, name, lead, example + "\n\n" + part("DATA", a, b), key)
chapter(
    data_url,
    "What-if analysis",
    "Find an input, satisfy constraints or compare named scenarios.",
    demo("what-if") + "\n\n" + part("STATISTICS", 35, 42),
    "what-if",
)

chapter(
    blocks,
    "Build your first workflow",
    "Move a filter before a regression and check which tokens enter the fit.",
    demo("blocks")
    + """

## Record the steps

1. Save a fresh copy of the vowel sample. Open **View → Panes → Workflow**. Open **Statistics → Regression → Linear regression**. Fit a continuous response using duration as the predictor. The initial model uses 757 rows.
2. Return to the input sheet. With **Data → Filter to view** keep primary stress. Open **File → View LingBlocks**. In the recorded sequence the model ran before the filter.
3. Drag the filter above the model, checking that both refer to the input tab. Uncheck a step to skip it or press Escape to cancel a drag. Choose **Apply workflow**.
4. Inspect the refitted result. With the input filter in place the sample has 433 observations. The [linear regression reference](/lingsheets/documentation/statistics/methods/linear-regression/) describes the coefficient table.

## Drafts and history

**Add block** builds a step manually. The editor lets you change its fields, duplicate it or remove it. Sheet numbers begin at 1. Check column letters and advanced zero-based indices after inserting fields. **Discard workflow** reloads the session history. Save pending drafts before editing the workbook independently.
""",
    "first-workflow",
)
chapter(
    blocks,
    "Inspect before and after",
    "Review the input distribution, missing values and changed rows at a single step.",
    demo("inspect") + "\n\n" + part("DATA", 82, 87) + "\n\n" + part("DATA", 145, 152),
    "inspect",
)
chapter(
    blocks,
    "Export reproducible Rust",
    "Choose between the current draft and the actions already applied to the sheet.",
    demo("rust")
    + "\n\n"
    + r"""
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
input ← open original vowel CSV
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
    demo("host") + "\n\n" + part("DATA", 25, 37) + "\n\n## Join with an invitation\n\n" + demo("joiner"),
    "host-and-join",
)
chapter(
    sharing,
    "Cursors and connections",
    "Locate collaborators, manage cursor visibility and check synchronization.",
    capture("host-4", "Host controls for collaborator permissions, cursor visibility and connection status.")
    + "\n\n"
    + part("DATA", 38, 43)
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
    capture("tabs-5", "Figure dimensions and export controls in the graph editor.")
    + "\n\n"
    + """## Send only visible rows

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
    demo("appearance-menu")
    + "\n\n## Built-in palettes\n\nCompare the same worksheet and plot in six built-in themes. **System** follows the operating system. **Create a theme** lets you pair a custom background with an accent.\n\n"
    + palettes()
    + "\n\n## Panes and splits\n\n"
    + panes()
    + "\n\n**View → Panes** controls which tools share the window. Drag a pane header to swap positions and a divider to change the available space. **View → Split worksheet** gives two independently scrollable views of the same data.\n\n"
    + demo("panes")
    + "\n\n"
    + demo("split")
    + "\n\n"
    + """## Personalize the interface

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
    capture("save", "Native formats, exports and backup settings.") + "\n\n" + part("GUIDE", 171, 211),
    "files",
)
chapter(
    config,
    "Projects and working directories",
    "Set a working folder and override the destinations for History, LingBlocks, Source, Models and Graphs.",
    demo("locations") + "\n\n" + part("DATA", 7, 24),
    "working-directories",
)
chapter(
    config,
    "Shortcuts and global options",
    "Review account preferences, automatic model refresh, compute devices and display choices.",
    capture("keys", "Choose a command to modify a keyboard shortcut.")
    + "\n\n"
    + """## Keyboard and display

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
    example = {
        "editor": demo("graph") + "\n\n" + demo("tabs"),
        "style": capture("tabs-2", "Style controls for the active graph.") + "\n\n" + demo("layers"),
        "vowels": capture("g0", "Vowel plot controls and data ellipse."),
        "maps": capture("g54", "Coordinate fields for a point map."),
        "sampling": capture("tabs-1", "Row selection and sampling controls."),
        "export": capture("tabs-5", "File formats and export size."),
        "templates": capture("tabs-6", "Graph template controls."),
    }[short]
    chapter(
        graph,
        title,
        lead,
        example + "\n\n" + chart(key) + "\n\n" + text[text.index(start) : text.index(end)],
        short,
    )
ref(
    graph,
    "GRAPHS",
    "Graph editor reference",
    "Inputs, layout compatibility, axis scales, export controls and reproducibility.",
    "reference",
)


chapter(
    statistics,
    "Model controls",
    "Find a model in the Statistics menu and inspect its result pane.",
    demo("regression")
    + "\n\nThe [linear regression reference]("
    + statistics
    + "methods/linear-regression/) lists the model inputs, output and equations.\n\n"
    + capture("o3", "The Statistics pane displays saved output alongside the result sheet."),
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
    """## LingSheets saves you time, memory, and computing power\n\nRunning a linear regression with 10 million rows and 130 million fields, we calculated linear regression run times with one continuous response and three continuous predictors.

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
test_notes = records("statistics.txt", len(methods), 6)
gallery = defaultdict(list)
sequence = defaultdict(list)


def add_entry(hub, kind, i, title, family, lead, body, words=""):
    prefix = {"g": "graphs", "l": "layers", "s": "methods"}[kind]
    path = hub + prefix + "/" + slug(title) + "/"
    page(path, title, lead, body, hub, False, words + " " + family)
    gallery[hub].append((family, path, kind + str(i)))
    sequence[hub].append(path)
    pages[path]["family"] = family


def graph_fields(a, layer):
    k = a["kind"]
    group_axis = k in (
        5,
        6,
        7,
        8,
        12,
        15,
        46,
        49,
        58,
        62,
        63,
        68,
        69,
        70,
        71,
        84,
        85,
        86,
        88,
        89,
        105,
        109,
        110,
        111,
        112,
        116,
    )
    numeric = "Continuous numeric measurement"
    typ = {
        "X": "Discrete category or identifier" if group_axis else numeric,
        "Y": numeric,
        "Z": "Numeric depth coordinate",
        "Color by group": "Discrete category or identifier",
        "Fields": {66: "Ordered list of columns of any type", 72: "Two or more discrete stages"}.get(
            k, "Two or more numeric columns"
        ),
        "Continuous color": "Numeric intensity",
        "Point size": "Nonnegative numeric magnitude",
        "Point labels": "Text labels",
        "Text from column": "Text or a discrete label",
        "Destination": "Discrete destination ID",
        "Predicted class": "Discrete label in the observed class set",
        "Parent": "Discrete parent ID",
        "Error bars": "Interval or dispersion setting",
        "Angle": "Numeric direction in radians",
        "Length": "Nonnegative numeric distance",
        "Lower": "Numeric lower bound",
        "Upper": "Numeric upper bound",
        "Upper limit": "Numeric upper bound",
        "Lower limit": "Numeric lower bound",
        "End": "Numeric endpoint at or after the start",
        "End X": "Numeric destination coordinate",
        "End Y": "Numeric destination coordinate",
        "U": "Horizontal vector component",
        "V": "Vertical vector component",
        "W": "Depth vector component",
        "Coefficient": "Real multiplier",
        "Exponent": "Real power",
        "Intercept": "Real additive constant",
        "Vertical line": "Numeric X position",
        "Horizontal line": "Numeric Y position",
    }
    if k in (54, 55, 56, 57, 59, 60, 61, 64, 65):
        typ.update(X="Longitude in decimal degrees", Y="Latitude in decimal degrees")
    if k in (58, 62, 63, 116):
        typ["X"] = "Discrete key matching a boundary feature"
    if k in (68, 69, 70, 71, 85, 86, 88, 89, 112):
        typ["Y"] = "Nonnegative numeric weight"
    if k in (90, 91, 107):
        typ.update(X="Numeric direction", Y="Nonnegative numeric radius")
    if k in (92, 113):
        typ.update({c: "Nonnegative component of a positive total" for c in ("X", "Y", "C")})
    if k in (82, 83):
        typ.update(X="Ordered numeric position", Y="Numeric opening value")
    if k == 99:
        typ.update({c: "Integer intensity from 0 to 255" for c in ("Red", "Green", "Blue")})
    if k in (100, 101):
        typ.update(X="Continuous prediction score", Y="Binary observed class, 0 or 1")
    if k in (102, 103):
        typ.update(Y="Probability greater than 0 and at most 1")
    if k == 104:
        typ.update(X="Nonnegative follow-up time", Y="Binary event indicator, 0 or 1")
    if k == 115:
        typ["X"] = "Ordered day index"
    if k in (105, 111):
        typ["Y"] = "Numeric start position"
    optional = {
        "Color by group",
        "Parent",
        "Error bars",
        "Horizontal line",
        "Vertical line",
        "Point labels",
        "Point size",
        "Continuous color",
    }
    if k in [24, 25]:
        optional.discard("Point labels")
    if k in [16, 55, 61, 64, 75]:
        optional.discard("Point size")
    if k in [11, 39, 59]:
        optional.discard("Continuous color")
    if (
        not group_axis
        and k < 54
        and k not in (9, 10, 13, 17, 18, 19, 20, 32, 36, 37, 44, 45)
        and layer is None
    ):
        optional.add("X")
        typ["X"] += " or row order when omitted"
    table = "| Control | Status | Value type |\n|---|---|---|\n"
    for name in a["fields"]:
        table += f"| {name} | {'Optional' if name in optional else 'Required'} | {typ.get(name, numeric)} |\n"
    if k in (9, 13, 34, 35, 36, 106):
        table += "| Bins | Optional | Positive integer |\n"
    return table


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
    main = (
        key,
        "Editor",
        "",
        f"{title} · {('layer settings' if is_layer else 'graph settings')} and preview in LingSheets.",
    )
    menu = (
        ("layers-2", "Layer menu", "", "Available statistical layers.")
        if is_layer and family == "Statistical layers"
        else ("layers-1", "Add feature", "", "Geoms → Add feature.")
    )
    if not is_layer:
        menu = ("graph-3", "Graph menu", "", "Primary graph type menu.")
    body = (
        gallery_view([main, menu])
        + "\n\n## Inputs\n\n"
        + choice
        + "\n\n"
        + graph_fields(a, i if is_layer else None)
    )
    body += (
        "\n## Interactive plot\n\n"
        + chart(key)
        + "\n\n"
        + f'<div class="plot-actions">{download(a["csv"], "Example CSV")}<small>{hint}</small></div>'
    )
    if not is_layer and i in [58, 62, 63, 116]:
        body += "\n\n" + download("washington-grid.geojson", "Grid boundaries · GeoJSON")
    body += "\n\n## Controls\n\n" + controls + "\n\n## Interpretation\n\n" + meaning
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
    example = "".join(
        f"<tr><td>{esc(name)}</td><td>{esc(value)}</td></tr>" for name, value in a["fields"].items()
    )
    if a["reverse"]:
        example += "<tr><td>Axes</td><td>Reverse X and Y</td></tr>"
    if not is_layer and i in (9, 13, 34, 35, 36, 106):
        example += f"<tr><td>Bins</td><td>{a['bins']}</td></tr>"
    body += f'\n\n<div class="example"><details><summary>Sample data and column mapping</summary><p>{esc(a["src"])} · {esc(a["prep"])}</p><div class="tablewrap"><table><thead><tr><th>Control</th><th>Example value</th></tr></thead><tbody>{example}</tbody></table></div></details></div>'
    add_entry(graph, kind, i, title, family, lead, body, " ".join(a["fields"].values()))


for family, ids in families.items():
    for i in ids:
        graph_entry(i)
for family, ids in layer_families.items():
    for i in ids:
        graph_entry(i, True)


codes = {
    2: """for each combination of group keys:
    estimate the mean vector and covariance from complete rows
    if the fit is undefined, retain the rows with an unscored reason
    otherwise, for each measurement vector:
        solve S z = x − mean
        distance_squared ← dot(x − mean, z)
        flagged ← distance_squared > chi_square_quantile(q, dimensions)
        emit the row unless exclusion is enabled and flagged""",
    30: """a, b ← observations in the first and second groups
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
    lead, fields, options, result, equation = test_notes[i]
    route = f"Statistics → {family} → {title}"
    if i in [2, 79]:
        route = f"Data → Linguistics → {title}"
    if i in tests["Normalization"]:
        route = f"Data → Linguistics → Normalization → {title}"
    if i in [80, 81]:
        route = f"Statistics → {title}"
    if i in tests["Machine learning"]:
        route = f"Statistics → Machine learning → Models → {title}"
    if i == 9 or i >= 103:
        route = (
            "Statistics → Regression → Count regression → "
            + [
                "Poisson",
                "Negative binomial (NB2)",
                "Zero-inflated Poisson",
                "Zero-inflated NB2",
                "Hurdle Poisson",
                "Hurdle NB2",
            ][0 if i == 9 else i - 102]
        )
    body = f'<div class="route">{ico("mouse-pointer-2")}<span>{esc(route)}</span></div>\n\n'
    main = (f"s{i}", "Inputs", "", f"{title} in LingSheets.")
    views = [main]
    if i in tests["Machine learning"]:
        views = [
            (f"variables{i}", "Variables", "", f"Inputs for {title.lower()}."),
            (main[0], "Models", "", f"{title} selected in the Models tab."),
        ]
    if (root / f"assets/interface/advanced{i}.webp").exists():
        views.append((f"advanced{i}", "Advanced", "", f"{title} · advanced settings."))
    if i == 3:
        views.append(("regression-2", "Menu", "", "Menu location for linear regression."))
    body += gallery_view(views) if len(views) > 1 else capture(main[0], main[3])
    if i == 2 or i in tests["Normalization"]:
        animation = demo("outliers" if i == 2 else "normalize")
        body += (
            '\n\n<div class="example"><details><summary>Show the menu path</summary>'
            + animation
            + "</details></div>"
        )
    body += "\n\n## Inputs\n\n| Field | Status | Type and constraints |\n|---|---|---|\n"
    for field in fields.split(";"):
        label, definition = field.split(":", 1)
        status = "Optional" if label.startswith("?") else "Required"
        body += f"| {label.lstrip('?')} | {status} | {definition} |\n"
    body += f"\n{options}\n\n## Output\n\n{result}\n\n"
    if i == 2:
        body += r"""| Column | Meaning |
|---|---|
| D² | Squared distance in the covariance metric. |
| Upper-tail p | Probability of a distance at least this large under the chi-square reference. |
| Sig. | Significance marker for the upper-tail probability. |
| Outlier · D² > cutoff | Boolean flag, or an unscored reason. The column heading includes the numeric cutoff. |

"""
    if i in [3, 4]:
        body += r"""| Column | Meaning |
|---|---|
| Estimate | Fitted coefficient for the indicated term, conditional on the other terms. |
| SE | Estimated standard deviation of the coefficient estimate. |
| p | Tail probability for the test of a zero coefficient under the selected frequentist model. |
| Interval | Lower and upper confidence limits for the coefficient. |

"""
    label = {
        2: "Distances and flags with exclusion disabled. The two-dimensional cutoff at 0.975 is 7.3778.",
        3: "Linear regression results with one continuous predictor.",
        4: "Logistic regression results for a binary response.",
    }.get(i, f"{title} · sample results.")
    body += capture(f"o{i}", label) + "\n\n"
    body += "## Calculation\n\n$$\n" + equation + "\n$$"
    if i == 2:
        body += r"""

For $d$ columns, $S$ is the sample covariance within the current group. The cutoff at probability $q$ is $F^{-1}_{\chi^2_d}(q)$. A row is flagged only when its squared distance exceeds that cutoff. Equality retains the row."""
    if i == 3:
        body += r"""

The design matrix $X$ contains the intercept and predictor terms. For the ordinary least-squares fit with independent, equal-variance errors, the residual variance and estimated coefficient covariance are

$$
s^2=\frac{\sum_i(y_i-\hat y_i)^2}{n-\operatorname{rank}(X)},\qquad
\widehat{\operatorname{Var}}(\hat\beta)=s^2(X^\top X)^{-1}.
$$"""
    if i == 4:
        body += r"""

Here $p_i$ is the probability of a 1. For independent observations the log likelihood is

$$
\ell(\beta)=\sum_i \big[y_i\log p_i + (1-y_i)\log(1-p_i)\big].
$$"""
    if i in codes:
        body += "\n\n```\n" + codes[i] + "\n```"
    add_entry(
        statistics,
        "s",
        i,
        title,
        family,
        lead,
        body,
        " ".join(x.split(":")[0].strip("?") for x in fields.split(";")),
    )


for family, ids in tests.items():
    for i in ids:
        test_entry(i)
pages[category + "formulas/"]["body"] = (
    capture("functions", "Function search, arguments and formula syntax.")
    + "\n\n"
    + pages[category + "formulas/"]["body"]
)
pages[config + "hardware/"]["body"] = (
    capture("hardware", "Device selection and compute settings.")
    + "\n\n"
    + pages[config + "hardware/"]["body"]
)
for k, (name, ic, lead) in sections.items():
    page(docs + k + "/", name, lead, "", docs)
    pages[docs + k + "/"]["icon"] = ic
page(
    perf,
    "Performance",
    "Compare opening, regression and first-filter times, then inspect memory use and hardware settings.",
    performance_body,
)
guide(
    sheets,
    "Learn the spreadsheet with a small vowel dataset, or jump to a specific tool, plot or statistical test.",
    "Plot your first vowels",
    "Open the vowel sample, filter by stress and make a vowel plot with reversed formant axes.",
    category + "open-a-practice-workbook/",
    "Open the sample",
    "vowels",
    related=(graph + "vowels/", "Vowel plots"),
)
