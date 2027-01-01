"""LingWrite Native 2.0.1. Keep the examples in sync with the editable studio projects."""

from chapters import chapter, download, guide, page, section
from ui import capture, demo, gallery_view, git, product_overview, write

basics = section(
    write,
    "getting-started",
    "Getting started",
    "folder-open",
    "Choose a working folder, save your first document and open an older draft.",
)
notation = section(
    write,
    "linguistic-notation",
    "Linguistic notation",
    "type",
    "Enter IPA, format an interlinear gloss and build a feature matrix.",
)
figures = section(
    write,
    "figures",
    "Trees and tableaux",
    "workflow",
    "Draw a sentence tree and compare candidates in an OT tableau.",
)
editing = section(
    write,
    "editing",
    "Editing and review",
    "file-text",
    "Arrange pages, find patterns, check spelling and annotate a draft.",
)
publishing = section(
    write,
    "publishing",
    "References and export",
    "file-down",
    "Import a bibliography and prepare a paper for a reader or typesetter.",
)
sharing = section(
    write,
    "sharing",
    "Sharing",
    "share-2",
    "Invite a second editor over a private network and reconcile changes.",
)

chapter(
    basics,
    "Install LingWrite Native",
    "Choose the 2.0.1 preview and keep a copy of your earlier work.",
    f"""## Choose a build

Check [public releases]({git}) for availability of **LingWrite Native**. Match the installer to the processor that runs the editor.

| System | Build |
| --- | --- |
| Windows | x64 for 64-bit Intel or AMD, ARM64 for Snapdragon, x86 for 32-bit Windows |
| macOS 13 or later | Apple silicon for an M-series chip, Intel for an Intel Mac |
| Ubuntu 24.04 or compatible Linux | Debian package for amd64 or arm64 with glibc 2.39 or later |

Check **Settings → System → About** on Windows or **About This Mac** on macOS. Compare the download’s SHA-256 with the release checksums. Windows and Mac packages lack a verified publisher signature. The Mac package also lacks notarization. Follow your institution’s installation policy if the system blocks it.

## Keep the original

LingWrite 1.5.1 and the native preview can coexist. Opening a 1.x document in the preview creates a separate 2.0 copy. The old file retains its history. Use the native editor to reopen the copy.

## Check your work

Start **LingWrite Native** and open **Help → About LingWrite**. These lessons use 2.0.1. Try a short document before moving a paper with complex tables or mixed scripts.""",
    "install",
)

first = chapter(
    basics,
    "Create and save a document",
    "Write a short field note and check where LingWrite saved it.",
    f"""{capture("lw-file", "The File menu gives access to the working folder, recent documents, copies and history.")}

## In the editor

1. Start on the blank page. Use the folder button at the upper right or **File → Working folder**. Choose a folder you can write to.
2. Click the document title at the top and name it `Field notes`.
3. Type `Birds sing at dawn.` on the page. Press **Ctrl+S** or **Command+S** on a Mac.
4. Choose **File → Show autosave folder**. Look in the `lingwrite` subfolder for the native `.lingwrite` document.

## Check your work

Close the saved document. A normal launch gives you a blank page. Choose **File → Recent documents** or press **Ctrl+O** to reopen *Field notes*. The sentence should still be there.

The cloud-shaped check indicates a completed local save. LingWrite saves as you type. Changing the working folder after saving continues the document in a copy. If another program changes the original on disk, save your edits to a new file.""",
    "first-document",
)

chapter(
    basics,
    "Recover an earlier version",
    "Undo a change, restore a revision or keep two drafts.",
    f"""## Try a revision

1. Open [Field notes]({first}) and change `dawn` to `sunrise`.
2. Press **Ctrl+Z** to undo the edit group. Press **Ctrl+Shift+Z** to redo it.
3. To keep both drafts, first use **File → Make a copy** and choose another name. A native copy starts without the original undo history.
4. In the original, open **File → Version history**. Hover over a revision to see its parent. Selecting an entry restores it immediately. Editing from there starts another branch.

## Check your work

Read the sentence in each file. In a shared session a restoration also affects your collaborator. Agree on a revision before restoring it.

The editor retains recent history for 24 hours and can prune older edits when it opens or saves a document. Keep separate dated backups for longer projects.""",
    "version-history",
)

ipa = chapter(
    notation,
    "Type IPA and combining marks",
    "Transcribe the difference between the initial stops in pin and spin.",
    f"""{capture("lw-ipa", "The IPA palette stays open beside the transcription while you insert symbols.")}

## In the editor

1. Type `[p`. Open **Insert → Special characters** or choose **Ω** in the upper right.
2. Select **IPA**. Search for `U+02B0` and choose **ʰ**. Continue with `ɪn]` to make `[pʰɪn]`. Compare it with `[spɪn]`.
3. For a nasal vowel, type `a` first. Search for `U+0303` and insert the combining tilde after the vowel. The mark should sit over the letter in `ã`.
4. Switch to **Linguistics** for logic, phonological symbols and glosses. Use **All Unicode** for a code point outside the current palette.

## Check your work

Copy the transcription into a second paragraph. The raised **ʰ** is a character, so it travels with the text. If a symbol appears as a box, select the text and try **Doulos SIL** for IPA or a Noto family for the script. **Tools → Add font** accepts TTF, OTF and WOFF2 files. Recheck combining marks in the exported paper.""",
    "ipa",
)

gloss = chapter(
    notation,
    "Gloss a Turkish plural",
    "Put a form, a morpheme gloss and a translation on three lines.",
    f"""{demo("lw-gloss")}

## In the editor

1. Open a document and start a new paragraph. Choose **Insert → Gloss**.
2. Paste these three lines together. The hyphen marks the same boundary in the first two lines.

```text
ev-ler
house-pl
‘houses’
```

3. Choose **Apply**. LingWrite italicizes the first line and sets the second in small caps. The translation stays in the surrounding style.
4. To reserve small caps for grammatical abbreviations, select just `house` and toggle **Format → Small caps** off. Leave `pl` in small caps.

## Align more than one word

Use a tab between corresponding words on each of the first two lines. Turn on **View → Hidden characters** to distinguish tabs from spaces. Long words can pass a tab stop, so check alignment after a font or margin change.

## Check your work

The first line should read *ev-ler*, with *-ler* corresponding to the plural marker. For a single abbreviation, select `pl` and press **Ctrl+Shift+K**. You can also submit one line in the Gloss dialog.""",
    "glosses",
    "interlinear glossing morphology small caps",
)

chapter(
    notation,
    "Build a feature matrix",
    "Insert two articulatory features as editable Unicode text.",
    f"""{capture("lw-matrix", "Choose brackets and the number of rows and columns above the character palette.")}

## In the palette

1. Choose **Insert → Special characters → Matrix**. Select square brackets, two rows and two columns.
2. Enter `+` and `consonantal` in the first row. Put `−` and `voice` in the second. Click a cell before choosing a symbol from the palette.
3. Choose **Insert matrix**. For an alternative set of values, try curly brackets in a second example.

## Check your work

Click in the inserted text and change the minus to a plus. The matrix consists of text and line breaks. Check bracket alignment in your final font. For a grid with resizable cells use **Insert → Table**.""",
    "feature-matrix",
)

tree = chapter(
    figures,
    "Draw a syntax tree",
    "Build a two-branch analysis of Birds sing in Syntax Tree Studio.",
    f"""{
        gallery_view(
            [
                (
                    "lw-tree",
                    "Studio",
                    "",
                    "Arrange places NP and VP under S. The blue outline marks the selected node.",
                ),
                (
                    "lw-inserted",
                    "Document",
                    "",
                    "Double-click the tree on the page to return to the studio.",
                ),
            ]
        )
    }

## In the studio

1. Place the caret below *Birds sing.* Choose **Insert → Syntax tree**. Click **+ Root** and type `S` in **Label**.
2. With S selected, choose **+ Child** and label it `NP`. With NP selected, choose **+ Sibling** and enter `VP`.
3. Select NP in the drawing. Add a child N, then a child of N labeled `Birds`. Under VP add V and then `sing`.
4. Click **Arrange**. Drag nodes to adjust their positions. Choose **Appearance** for the font, spacing and branch styling. Use **Width** to scale the figure on the page.
5. Choose **Save** to keep a separate `.stree` project, then **Insert** to put the figure in the document.

## Check your work

Read the leaves from left to right. NP should dominate *Birds* and VP should dominate *sing*. Double-click the inserted figure to edit it. To try the finished project, open a new studio and click **Open**.

{download("lingwrite/birds.stree", "Download the Birds sing tree")}""",
    "syntax-tree",
)

chapter(
    figures,
    "Edit branches and relations",
    "Add an index and a relation without changing the tree’s parent nodes.",
    f"""## Try it on a copy

1. Open the [practice tree]({tree}) in the studio. Select N and type `1` in **Subscript**. Use **Superscript** for a second index. Press **Enter** in a label to add a line.
2. With N selected, change **Branch** from solid to dashed. The branch joins N to NP.
3. Click NP, choose **Agree**, then select VP as the target. **Movement** and **Link** use the same source-first sequence. Cancel if the wrong node is selected.

## Check your work

The added relation should connect two existing nodes. **+ Parent** changes the hierarchy by inserting a node above the selection. **Delete branch** removes the selected node and its descendants, including their links. Use the studio’s undo arrow to reverse a practice change.

Use **SVG** for a scalable drawing or **PNG** for a bitmap. Retain the project file for further edits.""",
    "relations",
)

ot = chapter(
    figures,
    "Build an OT tableau",
    "Compare [kat] and [ka] for the input /kat/ under two ranked constraints.",
    f"""{capture("lw-ot", "NoCoda outranks Max. The faithful candidate has a fatal violation in the first column.")}

## In the tableau editor

1. Choose **Insert → OT tableau**. Set **Input** to `/kat/`. Name the first constraint `NoCoda` and the second `Max`.
2. Enter `[kat]` and `[ka]` in the candidate cells. In this miniature grammar, NoCoda penalizes a syllable-final consonant and Max penalizes deleting an input segment.
3. Select the first row under NoCoda. Choose **Add \\*** and then **Fatal !** to mark `*!`. In the second row add one star under Max.
4. Mark [ka] with the pointing hand. Use **Save** for a separate `.ot` project. Choose **Insert** to add it to the page.

## Check your work

[ka] wins because it satisfies the higher-ranked constraint. Move Max to the left with the column arrow. Its marks should move with it. Reconsider the winner and fatal mark after changing the ranking. The pointing hand records your decision.

{download("lingwrite/coda.ot", "Download the coda tableau")}""",
    "ot-tableau",
    "Optimality Theory candidates violation constraints phonology",
)

chapter(
    figures,
    "Calculate weighted violations",
    "Use the same candidates to compare the cost of deletion with the cost of a coda.",
    f"""{capture("lw-weighted", "Weighted mode adds a Weight row and a total for each candidate.")}

## In the editor

1. Choose **Insert → OT tableau → Open** and open the [coda project]({ot}).
2. Choose **Weighted**. Give NoCoda weight 3 and Max weight 1. A single star contributes one violation, even with a fatal marker.
3. Change Max to 4. Try **Counts** to inspect the underlying violation counts.

## Check your work

The first weights give [kat] a total of 3 and [ka] a total of 1. With Max at 4, [kat] still costs 3 and [ka] costs 4. The lower-cost candidate has changed.

To make room for a long label, drag the right edge of a preview cell or click the width value to type a number. Double-click the edge for the default width. **Reset all cells** removes individual width overrides.""",
    "weights",
)

chapter(
    editing,
    "Set headings and margins",
    "Use paragraph styles for the outline and the ruler for indentation.",
    f"""{capture("lw-page", "Page setup gives precise left, right and vertical margins in inches.")}

## In the document

1. Click a section title and choose **Heading 1** in the toolbar. Give a subsection **Heading 2**. Switch back to **Normal text** for the next paragraph.
2. Choose **View → Document outline**. Click a heading to jump to it.
3. Turn on **View → Ruler** and **View → Letter page view**. The blue bars adjust margins. The upper triangle controls the first line and the lower triangles set paragraph indents.
4. Choose **File → Page setup** for exact measurements. Set left and right to 1 inch and choose **Apply**.

## Check your work

Compare a wrapped paragraph with its first line. Change the first-line indent and check that the other lines stay put. Zoom changes the on-screen view. Inspect the exported PDF for final line and page breaks.""",
    "page-layout",
)

chapter(
    editing,
    "Find and replace a pattern",
    "Change numbered speaker codes without losing their numbers.",
    rf"""{capture("lw-review", "Select text before opening Find and replace to start with that phrase.")}

## Try a regular expression

1. Type `SPK01: Birds sing.` and `SPK12: At dawn.` in separate paragraphs.
2. Press **Ctrl+H** or open **Tools → Find and replace**. Select **Regular expression** and **Match case**.
3. Search for `^SPK([0-9]+)` and enter `Speaker $1` in **Replace with**. Use **Next** to inspect each match.
4. Choose **Replace all**. The parentheses capture the digits and `$1` puts them back.

## Check your work

The two codes should read `Speaker 01` and `Speaker 12`. The colons remain in place. One undo restores both codes. For a paragraph boundary in a regular expression use `\n`. Clear **Regular expression** before searching for literal brackets in transcriptions.""",
    "find-and-replace",
    "regex captures multiline",
)

chapter(
    editing,
    "Review and comment on a draft",
    "Check a passage without changing the speaker’s words.",
    f"""{capture("lw-count", "Tools → Word count includes the heading and the final blank paragraph in the document totals.")}

## Review a passage

1. Select the passage. Open **Tools → Word count** to compare the selection with the document. Double-click to select a word or triple-click for a paragraph.
2. **Tools → Dictionary** looks up English definitions. To check prose, enable **Spell check** or **Grammar check** under **Tools** and choose English or Spanish in **Review**.
3. Check suggestions individually. Names, glosses and IPA often fall outside the dictionary.
4. Select a phrase and choose **Insert → Comment**. Enter a question for your coauthor and choose **Apply**.

## Check your work

Open **View → Comments**. Jump to the phrase and choose **Resolve** when the question is settled. Before sharing a copy, review its text and comments for participant information. Spelling and grammar review start off and work locally.""",
    "review",
)

bib = chapter(
    publishing,
    "Format a bibliography",
    "Import a book record, check the parsed fields and insert a formatted reference.",
    f"""{capture("lw-bib", "The preview shows one book in the Unified Style Sheet for Linguistics.")}

{download("lingwrite/example.bib", "Download a BibTeX example")}

## In the bibliography dialog

1. Start a fresh paragraph. Choose **Insert → Bibliography → Import** and open `example.bib`. You can also select existing references before opening the dialog or paste one plain-text entry per line.
2. Choose **Detect and parse**. Check the number of entries and open **Edit fields**. The sample is a book by Ferdinand de Saussure, published by Payot in 1916.
3. Select **Unified Style Sheet for Linguistics**, APA 7, MLA 9, Chicago 18 author–date or IEEE. Use **Refresh preview** after a correction.
4. Check **Heading** if you want the editor to supply one. Choose **Insert**.

## Check your work

Check the author’s name, year, italics and the accent in *générale*. Automatic parsing can split names or misclassify a reference. Keep the source library so you can regenerate the list. Import also accepts BibLaTeX, CSL JSON, RIS and EndNote text.""",
    "bibliography",
    "references citations BibTeX",
)

chapter(
    publishing,
    "Choose an export format",
    "Keep the editable master and make a copy for the next reader.",
    """## Before exporting

Save the native file. Choose **File → Export** and give the copy a distinct name. Use **File → Make a copy** for a separate native draft without the old undo history. Check comments in the copy.

| Destination | What to inspect |
| --- | --- |
| LingWrite | Double-click a tree or tableau to reopen its editor. |
| DOCX or ODT | Check pagination, merged cells and image positions. Trees and tableaux become pictures. |
| PDF | Inspect glyphs and page breaks. Rendered pages carry a searchable layer for body paragraphs. |
| LaTeX | Keep companion PNGs beside the source and use a Unicode-aware engine with appropriate fonts. |
| HTML or plain text | Open the output and check character encoding. Plain text drops rich formatting. |

## Check your work

Reopen the exported copy in the receiving application. Check a combining mark, a multiline gloss and a figure at full size. **File → Open** converts Office files to editable content. Markdown and TeX open as source text.""",
    "export",
)

chapter(
    sharing,
    "Host or join a document",
    "Connect two computers on a trusted LAN or tailnet.",
    """## On the host

1. Use the same version on both computers. Save a copy and check the title, comments, text, pictures and figures. These travel with the document.
2. Choose **File → Share → Host document**. Select a private address reachable by the other editor. Click **Create invitation**.
3. Use **Copy invitation** and send it privately to one trusted collaborator. Anyone with the code and network access can claim it first. It expires after one use or ten minutes.

## On the second computer

Choose **File → Share → Join document**, paste the code and click **Join**. The editor saves the open file before connecting. The shared document opens as a working copy. Install the same custom fonts on both machines.

## Check your work

Both status bars should show **Sharing · 2 editors**. Type a short test sentence and wait for it to appear on the other screen. If the guest cannot connect, check the selected address, guest Wi-Fi isolation and tailnet access. A loopback address only works on the same computer.""",
    "host-and-join",
)

chapter(
    sharing,
    "Finish a shared edit",
    "Resolve overlapping changes before each editor keeps a local copy.",
    """## Compare both copies

1. Confirm or cancel open dialogs. An open figure editor can delay incoming changes.
2. If the same paragraph or figure appears twice after simultaneous edits, read both versions. Keep a backup and combine the intended changes before deleting either one.
3. Agree before using undo or restoring a revision. Both actions affect the shared document.

## Disconnect

Wait until the last change is visible on both screens. Choose **File → Share → Stop sharing**. Each person retains a copy, including any material already sent. Subsequent edits stay local.

## Check your work

Reopen each saved copy. Confirm the final paragraph and last figure agree. For another session, pick one draft to host and create a new invitation. Each transmitted snapshot or update has a 128 MiB limit.""",
    "finish",
)

page(
    write.extra,
    "Keyboard shortcuts",
    "Use Ctrl on Windows and Linux. On a Mac, use Command for Ctrl.",
    """## Documents and revisions

| Action | Shortcut |
| --- | --- |
| New, open, save | Ctrl+N, Ctrl+O, Ctrl+S |
| Undo, redo | Ctrl+Z, Ctrl+Y or Ctrl+Shift+Z |
| Version history | Ctrl+Alt+Shift+H |
| Find, replace | Ctrl+F, Ctrl+H |
| Comment, link | Ctrl+Alt+M, Ctrl+K |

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

## Paragraphs and view

| Action | Shortcut |
| --- | --- |
| Heading 1, 2 or 3 | Ctrl+Alt+1, 2 or 3 |
| Normal text | Ctrl+Alt+0 |
| Numbered list, bulleted list | Ctrl+Shift+7, Ctrl+Shift+8 |
| Line break, page break | Shift+Enter, Ctrl+Enter |
| Zoom in, zoom out, actual size | Ctrl++, Ctrl+−, Ctrl+0 |
| Focus mode, fullscreen | Ctrl+Shift+F, F11 |

## Change a binding

Choose **Tools → Keyboard shortcuts** or press **Ctrl+/**. Click an action’s binding and press the new combination. Check for a conflict with an existing action. **Clear** disables the binding. **Restore defaults** resets the list. Use **Tools → Word count** if your system intercepts its shortcut.""",
)

guide(
    write,
    "Write a paper in LingWrite Native 2.0.1, from the first transcription to a formatted bibliography.",
    "Gloss your first example",
    "Set a Turkish plural, its analysis and its translation in three lines.",
    gloss,
    "Try the gloss",
    "gloss",
)


def overview():
    product_overview(
        write,
        "Write in IPA, gloss examples and draw syntax trees. Keep your original files when trying the 2.0.1 native preview.",
        ("lw-ipa", 1120, 760),
        "A LingWrite document with the IPA character palette beside the text.",
        [
            (
                "Notation",
                "From ev-ler to ‘houses’",
                "Enter three lines and let the editor format the form and gloss. Add IPA and feature matrices without leaving your draft.",
                gloss,
                "Gloss an example",
                demo("lw-gloss"),
            ),
            (
                "Syntax",
                "Draw a tree for Birds sing.",
                "Add children and siblings, adjust a branch and double-click the finished tree to edit it on the page.",
                tree,
                "Build the tree",
                capture("lw-tree", "A two-branch sentence in Syntax Tree Studio."),
            ),
            (
                "Phonology",
                "Which candidate wins?",
                "Rank NoCoda above Max, mark the fatal violation and compare the same candidates with weighted constraints.",
                ot,
                "Build a tableau",
                capture("lw-ot", "Two candidates for /kat/ in the tableau editor."),
            ),
            (
                "References",
                "Prepare a paper for review.",
                "Import a BibTeX entry, check the author and year, and preview the bibliography in five styles.",
                bib,
                "Format a bibliography",
                capture("lw-bib", "Preview a book reference before inserting it."),
            ),
        ],
    )
