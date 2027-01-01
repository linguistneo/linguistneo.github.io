"""Feature reference for the LingWrite 2.7 source build. Keep existing topic URLs stable."""

from chapters import chapter, page, pages, section
from ui import capture, demo, gallery_view, git, product_overview, write

basics = section(
    write, "getting-started", "Documents and files", "folder-open",
    "Installation, autosave, templates, chapters and version history.",
)
notation = section(
    write, "linguistic-notation", "Linguistic notation", "type",
    "IPA, interlinear glosses, feature matrices and phonological diagrams.",
)
figures = section(
    write, "figures", "Trees and tableaux", "workflow",
    "Syntax trees, node relations, OT constraints and weighted scores.",
)
editing = section(
    write, "editing", "Editing and review", "file-text",
    "Formatting, page layout, search, comments and tracked changes.",
)
publishing = section(
    write, "publishing", "References and export", "file-down",
    "Citations, notes, LaTeX, file exchange and printing.",
)
sharing = section(
    write, "sharing", "Sharing", "share-2",
    "Private invitations, access levels and simultaneous edits.",
)

chapter(
    basics, "Installation and compatibility",
    "This reference covers the 2.7 source build. The published 2.0.1 preview has fewer features.",
    f"""[Public releases]({git}) lists available installers. **Help → About LingWrite** shows the installed version.

| System | Installer |
| --- | --- |
| Windows | x64 or x86 for Intel and AMD, ARM64 for Windows on Arm |
| macOS 13 or later | Apple silicon or Intel |
| Ubuntu 24.04 or compatible Linux | amd64 or arm64 Debian package, glibc 2.39 or later |

The Windows and Mac preview installers lack verified publisher signatures. The Mac package also lacks notarization.

## File compatibility

LingWrite Native opens older 1.x documents as separate copies. The original retains its history. Documents saved in 2.7 require the same or a newer build.""",
    "install",
)

chapter(
    basics, "Files and autosave",
    "LingWrite stores editable documents and their revision history locally in .lingwrite files.",
    f"""**File → Open** and **Recent documents** load saved work. The document title at the top is editable. **Make a copy** creates an independent document.

**Working folder** sets the parent of the **lingwrite** folder. Changing it after a save continues work in a copy. **Show autosave folder** opens the current location.

**Autosave** runs after a pause and during continuous typing. A cloud with a check mark confirms a local save. **Ctrl+S** saves immediately.

{capture("lw-file", "The File menu groups document, history and page controls.")}""",
    "first-document",
)

chapter(
    basics, "Version history and checkpoints",
    "Version history restores earlier edits. Checkpoints keep named revisions available.",
    """**Undo** and **Redo** move through edit groups. **File → Version history** restores a revision of the current document. Restoring a revision during a shared session changes the shared document.

**File → Checkpoints** names a revision and sets the retention period from 1 to 3,650 days. The default is one day. Pinned checkpoints and pending reviews can retain later edits beyond the cutoff. History stays in the native file.""",
    "version-history",
)

chapter(
    basics, "Templates and chapter assembly",
    "Templates supply a starting layout. Chapter assembly combines separate files into a manuscript.",
    """**File → Templates** includes article, thesis and field notes layouts.

**File → Assemble chapters** keeps an ordered list of local documents. Each build reads those files again and produces an independent manuscript. Edits to the combined copy leave the chapter files unchanged. Chapter labels must be unique across the manuscript.""",
    "templates",
)

chapter(
    basics, "Workspace and navigation",
    "Tabs switch documents. Split view shows two independently scrolling positions in one manuscript.",
    """**View → Document outline** lists headings for navigation. **Split view** needs room for two panes. Inactive tabs retain the path and selection and reload the saved document when reopened.

**Focus mode** hides controls. **Fullscreen** expands the window. **Dark mode** changes the interface and leaves the page white. **Zoom** changes the editing scale. **Hidden characters** reveals spaces, tabs and paragraph ends.

**Tools → Command palette** searches commands by name. **Tools → Keyboard shortcuts** manages key bindings.""",
    "workspace",
)

chapter(
    notation, "IPA and Unicode",
    "The IPA keyboard and character palette insert phonetic symbols into the text.",
    f"""**Linguistics → IPA keyboard** groups consonants, vowels, diacritics and tone marks. NFC and NFD compose or decompose selected Unicode text.

**Special characters** (Ω) stays open beside the document. Search accepts a character, a name or a Unicode code point. The Linguistics palette includes syntax, logic and phonological symbols.

**Tools → Add font** accepts TTF, OTF and WOFF2 files. The selected font determines which characters and combining marks display correctly.

{capture("lw-ipa", "The IPA palette beside the document.")}""",
    "ipa",
    "phonetics transcription International Phonetic Alphabet",
)

gloss = chapter(
    notation, "Interlinear glosses",
    "Interlinear glossing aligns corresponding words and morphemes in an editable, borderless table.",
    f"""**Linguistics → Interlinear gloss** accepts selected or pasted text with one tier per line and the same number of cells per tier. Spaces separate words. Tabs preserve spaces inside cells. **∅** marks a gap.

**Boundary check** compares the order of affix and clitic boundaries in the first two tiers. **Free translation** adds a separate line below the table.

{demo("lw-gloss")}

**Gloss abbreviations** collects tags from gloss tables and suggests definitions for review. **Insert → Gloss** formats plain text with italics and small caps when a table is unnecessary.""",
    "glosses",
    "glossing morphology morpheme alignment abbreviations",
)

chapter(
    notation, "Feature matrices",
    "A feature matrix compares properties across segments in a table or as bracketed text.",
    f"""**Linguistics → Feature matrix** reads one row per line. The first row contains the column headings. Each row needs the same number of cells. Tabs allow spaces inside a cell.

**Special characters → Matrix** creates multiline Unicode text with square or curly brackets. The palette inserts symbols into the selected cell.

{capture("lw-matrix", "The feature matrix editor converts rows of text to an editable table.")}""",
    "feature-matrix",
)

chapter(
    notation, "Phonological rules and diagrams",
    "The Linguistics menu provides rule notation and editable diagrams.",
    """**Phonological rule** combines an input, output and conditioning context into a line of notation.

**Vowel chart**, **Prosodic tree** and **Autosegmental tiers** open editable starting diagrams in Syntax Tree Studio. Labels, node positions, branches and relations remain editable after insertion.""",
    "phonology",
)

tree = chapter(
    figures, "Syntax trees",
    "Syntax Tree Studio draws and edits constituent structures directly in a manuscript.",
    f"""**Linguistics → Syntax tree** opens the studio. **Root**, **Child**, **Sibling** and **Parent** add nodes. **Arrange** lays out the tree automatically. Dragging a node adjusts its position.

**Appearance** controls fonts, line styles and spacing. **Width** sets the figure size on the page. Double-clicking an inserted tree reopens it.

{gallery_view([
    ("lw-tree", "Studio", "", "Node labels, branches and relations in Syntax Tree Studio."),
    ("lw-structure", "Document", "", "The editable tree in the document."),
])}

**Save** stores a separate .stree project. **Open** loads a project. **SVG** exports a vector drawing and **PNG** exports a bitmap.""",
    "syntax-tree",
)

chapter(
    figures, "Branches and relations",
    "Branches define the tree structure. Relations connect nodes without changing their parents.",
    """**Label**, **Subscript** and **Superscript** control node text. **Enter** adds a line within a label. **Branch** controls the line to the parent.

**Agree**, **Movement** and **Link** connect the selected source to a target node. Relation settings control labels, line style and direction.

**Delete branch** removes the selected node, its descendants and their links. The studio has its own undo and redo controls.""",
    "relations",
)

ot = chapter(
    figures, "OT tableaux",
    "An Optimality Theory tableau compares candidate outputs under a ranked set of constraints.",
    f"""**Linguistics → OT tableau** opens the editor. **Input** holds the underlying form. **Candidate** adds a row and **Constraint** adds a column. A selected cell sets the active row and constraint.

## Row and column order

Drag the six dots beside a form or constraint to the blue insertion line. The arrows move a selection one place. Violation marks, weights, winner marks and cell widths travel with their rows or columns. One undo reverses a move.

{demo("lw-rank")}

## Violations and ranking

**Stars** and **Counts** change how violations appear. **Fatal** toggles the exclamation mark. **Shade after !** shades cells to its right. **Tie left** groups a constraint with the preceding one. The pointing hand marks the winner manually.

{gallery_view([
    ("lw-ot", "Editor", "", "Candidate forms, constraints and the live tableau preview."),
    ("lw-inserted", "Document", "", "An inserted tableau remains editable by double-clicking it."),
])}

A cell’s right edge adjusts its width in the preview. **Save** stores a separate .ot project. **SVG** and **PNG** export the figure.""",
    "ot-tableau",
    "tableau tableaus drag reorder move swap switch rows columns ranking",
)

chapter(
    figures, "Weighted constraints",
    "Weighted mode calculates a total cost for each candidate.",
    f"""The **Weight** row assigns a nonnegative weight to each constraint. Each total is the sum of the violation count in each column multiplied by its weight. An empty cell contributes zero. A fatal marker adds no extra cost to a count.

Reordering a constraint moves its weight and violations together. Returning to **Stars** or **Counts** hides the totals and retains the weights. The pointing hand remains a manual selection.

{capture("lw-weighted", "The Weight row and Total column in a weighted tableau.")}""",
    "weights",
    "harmonic grammar decimals score",
)

chapter(
    editing, "Text and paragraph styles",
    "The toolbar controls font, size, emphasis, color, alignment and lists.",
    """**Format → Styles & formatting** stores named character and paragraph styles locally. A style can update all paragraphs that share its name. **Format painter** copies formatting. **Clear formatting** removes it.

**Paragraph layout** controls indents, tab stops, leaders and paragraph flow. The ruler’s triangles change the first line and paragraph indents. List levels control nesting. Left-to-right and right-to-left settings change the paragraph direction.

**Line & paragraph spacing** offers proportional spacing, a fixed height or a minimum height that accommodates taller characters.""",
    "formatting",
)

chapter(
    editing, "Page layout",
    "Page setup controls paper size, orientation and margins. Sections allow different layouts within one file.",
    f"""**File → Page setup** supports Letter and A4 in portrait or landscape. Each margin is adjustable. The blue bars on the ruler change the side margins.

**Sections & page numbers** controls section breaks, headers, footers, number formats and up to three columns. First and even pages can use different running text.

**Print preview** shows the PDF pagination. The editing view approximates page breaks.

{capture("lw-page", "Paper, orientation and margin settings in Page setup.")}""",
    "page-layout",
)

chapter(
    editing, "Tables, pictures and equations",
    "The Insert menu adds editable tables, images and equations at the current position.",
    """**Table** controls cell text, type, color, fill, borders and padding. Cells can merge right or down. Splitting a merged cell keeps the combined text in the first cell. Reordering requires unmerged cells.

**Cell width** accepts a value in pixels. Dragging the right edge in the preview resizes a cell. **Default width** clears one override. **Reset all cells** clears every override.

**Image** adds an embedded picture with size and alternative text controls. Print layout supports left and right wrapping. Double-clicking a picture or table reopens its editor.

**Equation** inserts formatted mathematical notation. **References → Caption or example** provides equation numbering and optional labels.""",
    "tables-and-figures",
)

chapter(
    editing, "Find and replace",
    "Find and replace locates text across the document and highlights matches.",
    f"""**Ctrl+F** opens search. **Ctrl+H** opens replacement. A text selection supplies the initial query. **Match case** and **Whole words** restrict matches.

**Regular expression** supports patterns across paragraphs and numbered or named capture groups in replacements. **Previous** and **Next** navigate matches. **Replace** changes one match. **Replace all** creates one undo step.

{capture("lw-review", "Search highlights and replacement controls in the side panel.")}""",
    "find-and-replace",
    "regex captures multiline",
)

chapter(
    editing, "Comments and tracked changes",
    "Comments attach discussions to text. Tracked changes keep edits pending for review.",
    """**Insert → Comment** anchors a note to a selection. **Reply to comment** continues the discussion. **View → Comments** lists threads and provides navigation and resolution controls.

**File → Track changes** records the author and pending edits. Accept and reject controls apply to revisions on the current branch. The native file retains the review history.

**File → Compare & merge** groups differences between documents. Individual groups can be adopted independently.""",
    "review",
)

chapter(
    editing, "Proofreading and word counts",
    "Local proofreading checks English or Spanish prose. Word counts cover the document or selection.",
    f"""**Tools → Review** controls language and suggestions. **Spell check** and **Grammar check** are optional. **Dictionary** gives English definitions.

**Tools → Word count** includes table cells. It reports words and characters with and without spaces. Combining marks count with their base character.

**References → Manuscript count** excludes generated contents, bibliographies, glossaries, indexes, citation fields, notes and objects.

{capture("lw-count", "Word and character totals for the selection and the whole document.")}""",
    "word-count",
)

chapter(
    publishing, "Notes, captions and cross-references",
    "The References menu manages notes, numbering, internal links and generated lists.",
    """**Footnote** places a note at the foot of a page. **Endnote** collects it at the end. **Caption or example** numbers figures, tables, equations, examples and example parts.

**Label paragraph** names a target. **Cross-reference** links a field to a label. **Table of contents** lists headings with section numbers. **Index entry** and **Glossary entry** supply terms for the generated index and glossary. Index locations are paragraph numbers.

**Refresh fields** updates generated text. Automatic refresh follows a pause in structural editing. During review or sharing, fields may need a manual refresh.""",
    "references",
)

bib = chapter(
    publishing, "Citations and bibliographies",
    "LingWrite formats references from pasted text, imported records or a local Zotero library.",
    f"""**Insert → Bibliography** parses selected or pasted references. **Edit fields** corrects the records before insertion. The preview follows the selected style.

{capture("lw-bib", "The bibliography editor previews a reference in the selected style.")}

## Citations and Zotero

**References → Citations & Zotero** imports BibTeX, RIS and CSL JSON. Zotero search uses the desktop application’s local API in read-only mode. Search covers titles, creators and years. A record can supply an individual citation or a dynamic bibliography.

## Citation styles

Built-in styles include the Unified Style Sheet for Linguistics, APA, MLA, Chicago author–date and IEEE. A local independent CSL file can supply a custom style. Selecting a built-in style clears that preference.""",
    "bibliography",
    "BibLaTeX Zotero CSL",
)

latex = chapter(
    publishing, "LaTeX source and LwRex",
    "LwRex is LingWrite’s Rust editor and renderer for a subset of LaTeX. It runs without a TeX installation.",
    f"""**View → LaTeX source** or **Ctrl+Shift+L** switches views. TeX files open in source view. The editor provides line numbers, syntax colors, search and command shortcuts.

{gallery_view([
    ("lw-tex", "LaTeX source", "", "The LwRex source editor and command toolbar."),
    ("lw-document", "Document", "", "The same text in the document editor."),
])}

**Document** applies source edits. **Render** forces a new preview. **Save draft** keeps the source and the last successful rendering in the native file. **Save .tex** writes a separate UTF-8 source file.

Unchanged source retains its comments and preamble. Edits in document view can replace custom markup within the changed paragraph. Source view preserves unsupported commands for external typesetting.""",
    "latex",
    "TeX LaTeX editor LwRex",
)

chapter(
    publishing, "LaTeX packages and styles",
    "The Packages panel in source view manages local definitions for LwRex.",
    """**Browse** selects a file. **Package path** accepts a typed path. **Add** registers a UTF-8 .sty, .cls or .tex file. The panel holds up to 32 files of 1 MiB each. Paths stay in local preferences. Removal leaves the original file on disk.

LwRex reads definitions in list order at render time. It recognizes declarative macros, math operators and HTML color definitions. **Save LwRex.sty** exports the companion package for an external TeX installation.

## Preview support

| Package family | Supported features |
| --- | --- |
| geometry, setspace, fontspec | Paper, margins, line spacing and main font |
| xcolor, hyperref, ulem | Colors, links, underlining and strikeout |
| amsmath, amssymb | Common symbols, scripts, linear fractions and display equations |
| gb4e, linguex, expex | Aligned gloss tiers |
| forest, qtree | Editable bracketed syntax trees |
| natbib, biblatex | Citation keys |

The preview accepts up to 32 MiB of source. It does not execute arbitrary TeX, download dependencies or run shell commands.""",
    "latex-packages",
    "LwRex style guide classes custom .sty .cls .tex macros",
)

chapter(
    publishing, "Word and OpenDocument files",
    "DOCX and ODT imports create native working copies. Export writes a separate file for exchange.",
    """**File → Open** reads named styles and inline formatting. DOCX import resolves inherited paragraph and character styles, direct formatting, lists, headings, indents, spacing and breaks. Font substitutions can change wrapping and pagination.

**File → Export** writes DOCX or ODT. Complex numbering, floating objects, merged cells and overlapping comment threads can change in conversion. Word revisions open as their current text. Word export renders syntax trees and tableaux as images.

The native file retains editable figures, checkpoints and review history. The original Office file remains available for comparison.""",
    "word-and-odt",
    "Microsoft Word DOCX OpenDocument ODT formatting compatibility",
)

chapter(
    publishing, "Timed annotations",
    "Praat TextGrid and ELAN EAF files open as editable tables with tier names and timestamps.",
    """**File → Open** reads long-text TextGrid and EAF. **Export** reads tables with the headings **Tier**, **Start (s)**, **End (s)** and **Annotation**. A blank end time denotes a point. Points and intervals require separate tiers. Intervals on the same tier cannot overlap.

**TextGrid** fills gaps with empty intervals. **EAF** uses milliseconds and stores a point as a one-millisecond entry. Reference annotations inherit their parent’s times. Media links, reference hierarchies and controlled vocabularies stay in the original file.

Imports accept UTF-8 or byte-order-marked UTF-16, up to 32 MiB and 200,000 annotations.""",
    "annotations",
    "recordings alignment ELAN EAF Praat TextGrid",
)

chapter(
    publishing, "Export formats and printing",
    "File → Export writes a separate copy in the selected format.",
    """| Format | Contents |
| --- | --- |
| LingWrite | Native document with editable objects |
| DOCX and ODT | Formatted text, tables and pictures for Office applications |
| PDF | Fixed page images with searchable body text |
| LaTeX | UTF-8 source with separate PNG files where needed |
| HTML and plain text | Web or text copies |
| TextGrid and EAF | Timed annotations from recognized tables |

**Print preview** uses the PDF page renderer. Direct printing sends PDF over plain IPP on port 631 to a trusted local IPv4 printer. Other print systems can use the exported PDF.""",
    "export",
)

chapter(
    sharing, "Invitations and permissions",
    "One host and one guest can share a document on a trusted private network or tailnet.",
    """**File → Share → Host document** sets the local address and guest role. **Create invitation** generates a private code. **Join document** accepts the code and opens a new working copy. The invitation expires after ten minutes or on first use.

| Access | Guest permissions |
| --- | --- |
| Edit | Change the shared document |
| Comment | Add review comments |
| View only | Read the shared content |

Every role receives a copy, including the text, title, comments, figures and pictures. Local paths, font files, key bindings and earlier undo history stay on each device. Access restrictions cannot prevent copying content.""",
    "host-and-join",
    "collaboration LAN tailnet",
)

chapter(
    sharing, "Shared edits and conflicts",
    "The host validates incoming edits. Both participants keep local copies.",
    """**Share my cursor** controls whether the other participant sees cursor updates. Open dialogs can delay incoming edits. Undo and version restoration affect both copies.

**Overlapping changes** can leave two versions of a paragraph or figure. Both remain available for manual comparison. A transmitted snapshot or update can be at most 128 MiB.

**Stop sharing** ends synchronization. Later edits stay local. Switching to LaTeX source requires ending the session. A new invitation starts another session from the host’s current copy.""",
    "finish",
    "collaboration disconnect concurrent editing",
)

page(
    write.extra,
    "Keyboard shortcuts",
    "These are the default bindings on Windows and Linux. On macOS, Command replaces Ctrl.",
    """## Documents and navigation

| Action | Shortcut |
| --- | --- |
| New, open, save, close tab | Ctrl+N, Ctrl+O, Ctrl+S, Ctrl+W |
| Undo, redo | Ctrl+Z, Ctrl+Y or Ctrl+Shift+Z |
| Version history | Ctrl+Alt+Shift+H |
| Command palette | Ctrl+Shift+P |
| LaTeX source | Ctrl+Shift+L |
| Find, replace | Ctrl+F, Ctrl+H |
| Comment, link | Ctrl+Alt+M, Ctrl+K |
| Word count | Ctrl+Shift+C |
| Zoom in, zoom out, actual size | Ctrl++, Ctrl+−, Ctrl+0 |
| Focus mode, fullscreen | Ctrl+Shift+F, F11 |

## Text and notation

| Action | Shortcut |
| --- | --- |
| Select all | Ctrl+A |
| Cut, copy, paste | Ctrl+X, Ctrl+C, Ctrl+V |
| Paste in the surrounding style | Ctrl+Shift+V |
| Special characters | Ctrl+Shift+U |
| Small caps | Ctrl+Shift+K |
| Subscript, superscript | Ctrl+, and Ctrl+. |
| Bold, italic, underline | Ctrl+B, Ctrl+I, Ctrl+U |
| Strikethrough | Ctrl+5 |
| Increase size, decrease size | Ctrl+Shift+. and Ctrl+Shift+, |

## Paragraphs

| Action | Shortcut |
| --- | --- |
| Heading 1, 2 or 3 | Ctrl+Alt+1, 2 or 3 |
| Normal text | Ctrl+Alt+0 |
| Align left, center, align right, justify | Ctrl+L, Ctrl+E, Ctrl+R, Ctrl+J |
| Increase indent, decrease indent | Ctrl+] and Ctrl+[ |
| Numbered list, bulleted list | Ctrl+Shift+7, Ctrl+Shift+8 |
| Line break, page break | Shift+Enter, Ctrl+Enter |

## Custom bindings

**Tools → Keyboard shortcuts** (Ctrl+/) assigns a key combination to a command. **Clear** disables a binding. **Restore defaults** resets the list.""",
    group=write.docs,
)
pages[write.extra]["icon"] = write.reference_icon

page(
    write.docs,
    "Documentation",
    "Feature reference for the LingWrite 2.7 source build. Some features are unavailable in the published 2.0.1 preview.",
)
pages[write.docs]["quick"] = (
    '<div class="chiplinks">'
    + "".join(f'<a href="{url}">{pages[url]["title"]}</a>' for url in (gloss, tree, ot, latex, write.extra))
    + "</div>"
)


def overview():
    product_overview(
        write,
        "A word processor for linguists. Write in IPA, format glosses and switch between your document and LaTeX source.",
        ("lw-ipa", 2460, 1640),
        "LingWrite with the IPA character palette beside the document.",
        [
            (
                "Notation",
                "Write interlinear glosses with ease.",
                "",
                gloss,
                "Interlinear glosses",
                demo("lw-gloss"),
            ),
            (
                "Syntax",
                "Draw professional syntax trees",
                "",
                tree,
                "Syntax Tree Studio",
                capture("lw-tree", "Syntax Tree Studio with an editable tree."),
            ),
            (
                "Phonology",
                "Which candidate wins?",
                "Develop OT tableaus faster than ever before.",
                ot,
                "OT tableaux",
                demo("lw-rank"),
            ),
            (
                "References",
                "Citations and bibliographies",
                "Search your Zotero library or import records and preview the bibliography in your preferred style.",
                bib,
                "Citation styles",
                capture("lw-bib", "The reference editor and bibliography preview."),
            ),
        ],
    )
