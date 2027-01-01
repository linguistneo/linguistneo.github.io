"""Replay pointer events through a real LingSheets build. Keep native drag frames."""

import json
import sys

from driver import Screen, root

dest = root / "tools/capture/motion.json"
motion = json.loads(dest.read_text()) if dest.exists() else {}


def begin(key, description, *, width=980, height=660, plot=False, **kw):
    global name, steps
    name = key
    steps = []
    if plot:
        d.plot(plot)
    else:
        d.start(width=width, height=height, **kw)
    put(description, "start", (456, 332))


def put(description, action, at, imgs=None):
    file = f"{name}-{len(steps)}"
    if not imgs:
        d.snap(file, frames=4)
    steps.append([description, action, *at, imgs or 0])
    motion[name] = [d.frame["width"], d.frame["height"], steps]


def click(target, description, action="click", **kw):
    if action in ("type", "hover", "key"):
        at = d.pos(target)
        if action == "hover":
            d.send(at=at, frames=12)
    else:
        at = d.click(target, right=action == "right")
    if kw:
        d.send(**kw)
    put(description, action, at)


def drag(src, dst, caption, frames=10, settle=0):
    start, end = d.pos(src), d.pos(dst)
    d.send(at=start, frames=2)
    d.send(at=start, down=True, frames=2)
    put(caption, "hold", start)
    imgs = 0
    for j in range(1, frames + settle + 1):
        t = min(j / frames, 1)
        x, y = [round(a + (b - a) * t) for a, b in zip(start, end)]
        args = dict(down=False) if j == frames + 1 else {}
        imgs += 1
        d.snap(f"{name}-{len(steps)}-{j}", at=[x, y], frames=1, dt=0.034, **args)
    if not settle:
        d.send(at=end, down=False, frames=5)
    put(caption, "drag", end, imgs)
    return end


def done(test=None):
    if test is not None:
        d.pos(test)
    dest.write_text(json.dumps(motion, ensure_ascii=False, indent=1) + "\n")
    print(name, len(steps), flush=True)


def basics():
    begin("open", "Open the built-in practice workbook.")
    click("File", "Open File.")
    click("Toy Data", "Point to Toy Data.", "hover")
    click("Vowels · 757*", "Choose the 757-row vowel sample.")
    done()
    begin("duplicate", "Make a working copy of a single sheet.")
    click("Vowels", "Right-click the Vowels tab.", "right")
    click("Duplicate", "Choose Duplicate. Both tabs are available.")
    click("Vowels copy", "Right-click the copy.", "right")
    click("Rename…", "Choose Rename.")
    click("Vowels copy", "Enter a name for the new tab.", rename="Practice")
    click("Rename", "Confirm the new name.")
    done("Practice")
    begin("select", "Select a range and move its contents.")
    end = drag([440, 204], [547, 318], "Drag from D2 to E6.")
    put("D2:E6 is selected.", "pause", end)
    end = drag([425, 192], [649, 192], "Drag the top border two columns to the right.")
    put("Release to move the range to F2:G6.", "pause", end)
    click([35, 82], "Click Undo to restore the original range.")
    done()
    begin("color", "Format the heading row.")
    end = drag([106, 177], [561, 177], "Select A1 through E1.")
    click("Default", "Open the font list on the toolbar.")
    click("Arial", "Choose Arial.")
    click([459, 82], "Click Bold.")
    click([582, 82], "Open Text color and type size.")
    click([387, 167], "Set Text to #087955.", fg="#087955")
    click([385, 333], "Set Fill to #D9F5EA.", bg="#D9F5EA")
    click("Apply", "Apply both colors to the selected headings.")
    done()
    begin("fill", "Fill a column with a relative formula.")
    click([661, 176], "Name column F.", input="duration_ms")
    click([661, 176], "Press Enter to move to F2.", "key", key="Enter")
    click([666, 206], "Multiply seconds by 1,000.", input="=C2*1000")
    click([666, 206], "Press Enter to calculate.", "key", key="Enter")
    click([666, 206], "Select the formula in F2.")
    end = drag([725, 217], [725, 317], "Drag the fill handle down to F6.")
    put("Each row now refers to its own duration.", "pause", end)
    click([668, 316], "Check the adjusted formula in F6.")
    done()
    begin("freeze", "Keep headings in view while scrolling.")
    click("View", "Open View.")
    click("Freeze rows*", "Choose Freeze rows and columns.")
    click([442, 100], "Keep one column on the left.", pin=[1, 0])
    click([417, 134], "Keep one row at the top.", pin=[1, 1])
    click("Apply", "Apply both settings.")
    done()
    begin("formula", "Calculate the mean of a numeric column.")
    click([671, 205], "Select an empty cell.")
    click([238, 117], "Click in the formula bar.", input="=AVERAGE(C2:C758)")
    click([241, 117], "Press Enter to evaluate the expression.", "key", key="Enter")
    click([671, 205], "Select the result to see the formula again.")
    click("ƒx", "Open the function reference.")
    done()
    begin("find", "Replace one match in the selected column.", select=[1, 0, 757, 0])
    click("Edit", "Open Edit.")
    click("Find and*", "Choose Find and replace.")
    click("Selection", "Limit the search to the selection.")
    click("Text or regular*", "Find IH.", search="IH")
    click("Use $1*", "Enter the replacement symbol.", replacement="ɪ")
    click("Find next", "Check the highlighted match.")
    click("Replace", "Replace one occurrence.")
    done()
    begin("symbols", "Insert a phonetic symbol in an empty cell.")
    click([671, 205], "Select F2.")
    click("Insert", "Open Insert.")
    click("Special characters*", "Choose Special characters.")
    click("ŋ", "Select the velar nasal.")
    click([664, 206], "Press Enter to commit the symbol.", "key", key="Enter")
    done()
    begin("comment", "Add a note to a measurement.")
    click([441, 206], "Select a measurement.")
    click("Insert", "Open Insert.")
    click("Comment*", "Choose Comment.")
    click([356, 134], "Type the note.", comment="Check the midpoint measurement.")
    click("Apply", "Apply the note.")
    click([441, 206], "Point at the cell to read it.", "hover")
    done()
    begin("saving", "Keep a native workbook and an original copy.")
    click("File", "Open File.")
    click("Save as*", "Choose Save as.")
    click("LSHEET", "Keep the LSHEET format.")
    click(d.pos("Yes"), "Enable Copy original.")
    click("Choose location*", "Choose a location to save the file.", "hover")
    done()


def filters():
    begin("filter", "Show only rows with primary stress.")
    click([222, 205], "Select a cell in the stress column.")
    click([714, 83], "Click the funnel on the toolbar.")
    click("Value", "Keep Equals and enter primary.", input="primary")
    click("View matches", "Show the 433 matches and the heading row.")
    done("434/758*")
    begin("heading", "Filter a column by its distinct values.")
    click([267, 150], "Open the arrow in heading B.")
    click("Deselect all", "Deselect all values.")
    click("primary", "Check primary.")
    click("Apply", "Apply the column filter.")
    done("434/758*")
    begin("dropdown", "Offer a choice of values for one column.")
    click([222, 206], "Select the stress column.")
    click("Data", "Open Data.")
    click("Column drop*", "Review the three existing values.")
    click("Create drop*", "Create a dropdown for column B.")
    done()
    begin("equation", "Match two conditions in one expression.")
    click("Data", "Open Data.")
    click("Filter to view*", "Choose Filter to view.")
    click("Use an equation*", "Switch to an equation.")
    click(
        [302, 255],
        "Enter both conditions inside AND.",
        "type",
        filter='AND([stress]="primary";[duration]>=0.1)',
    )
    click("View matches", "View only rows that pass both conditions.")
    done()


def workflows():
    begin("blocks", "Move the filter before the regression.", width=1030, height=754, workflow=True)
    click("View", "Open View.")
    click("View LingBlocks*", "Open the LingBlocks editor.")
    start = d.pos("3   Sheet*")
    target = d.pos("2   Sheet*")
    end = drag(start, (target[0] - 16, target[1] - 10), "Drag View matches above Linear regression.", 25, 7)
    put("Release. The regression now uses the filtered rows.", "pause", end)
    click("2   Sheet*", "Select the filter to inspect its expression.")
    click("Apply workflow", "Apply the reordered workflow.")
    done()
    begin(
        "inspect",
        "Review the effect of one operation.",
        width=1030,
        height=745,
        workflow=True,
        panel="blocks",
    )
    click("3   Sheet*", "Select the View matches block.")
    click("Before / after", "Compare the rows before and after this step.")
    done()
    begin("rust", "Inspect the Rust source of a workflow.", width=1030, height=745, workflow=True)
    click("File", "Open File.")
    click("View LingBlocks*", "Open the recorded steps.")
    click("View Rust", "View the source for the enabled blocks.")
    click("Save Rust source*", "Use Save Rust source to export the draft.", "hover")
    done()
    begin("panes", "Add a docked workflow beside the sheet.", width=1030, height=745, workflow=True)
    click("View", "Open View.")
    click("Panes", "Point to Panes.", "hover")
    click("Workflow", "Show the Workflow pane.")
    done()


def sharing():
    begin("host", "Choose the access level before starting a session.", height=770)
    click("File", "Open File.")
    click("Host server*", "Choose Host server.")
    click("View only", "Limit the initial invitation to viewing.")
    click("Start server", "Start a session on this computer.")
    done()
    begin("joiner", "Connect with an invitation from the host.")
    click("File", "Open File.")
    click("Join server*", "Choose Join server.")
    done()
    begin("sharing", "Protect a range after starting a session.", height=795, select=[1, 1, 5, 3])
    click("File", "With B2:D6 selected, open File.")
    click("Host server*", "Open Host server.")
    click("Start server", "Start a local session.")
    click("Use selection", "Use the current selection for Protected ranges.")
    click("Protect", "Restrict changes to the host.")
    done()


def charts():
    begin("graph", "Open the graph editor and view graph types.", width=1220, height=826)
    click("Graphing", "Open Graphing.")
    click("Graph editor*", "Choose Graph editor.")
    click("Scatter *", "Open Primary graph type.")
    click("Two continuous", "Point to Two continuous.", "hover")
    click("Line", "Choose Line to update the preview.")
    done()
    begin("tabs", "Explore the graph editor tabs.", plot="g0")
    click("Rows", "Check row filters and the preview sample.")
    click("Style", "Choose the appearance of the marks.")
    click("Axes", "Set titles, scales and axis direction.")
    click("Legends", "Adjust category keys.")
    click("Export", "Choose a format and dimensions.")
    click("Templates", "Manage the design for future graphs.")
    done()
    begin("layers", "Find statistical layers in the graph editor.", plot="g0")
    click("+  Add feature*", "Open Add feature in Geoms.")
    click("Statistical layers", "Point to Statistical layers.", "hover")
    done()
    begin("regression", "Find the linear model in Statistics.", width=1000, height=828)
    click("Statistics", "Open Statistics.")
    click("Regression", "Point to Regression.", "hover")
    click("Linear regression", "Choose Linear regression.")
    done()
    begin("appearance-menu", "Find the theme and font controls.", height=790)
    click("View", "Open View.")
    click("Appearance*", "Choose Appearance.")
    done()
    begin("outliers", "Find multivariate outlier removal.", width=1000, height=762)
    click("Data", "Open Data.")
    click("Linguistics", "Point to Linguistics.", "hover")
    click("Mahalanobis*", "Choose Mahalanobis outlier removal.")
    done()


def data():
    begin("regex", "Filter labels with a regular expression.", height=770)
    click([96, 205], "Select a cell in the first column.")
    click([714, 83], "Open Filter to view from the toolbar.")
    click("Equals", "Open the comparison list.")
    click([215, 435], "Scroll to the text conditions.", "hover", wheel=-290, frames=18)
    click("Regex matches", "Choose Regex matches.")
    click("Value", "Enter ^(IH|IY)$ to match both labels.", input="^(IH|IY)$")
    click("View matches", "The 481 matches share one heading row.")
    done("482/758*")
    begin("combine", "Match observations to another table.", height=790)
    click("Data", "Open Data.")
    click("Join two*", "Open Join two spreadsheets by column.")
    click("Many to one", "Inspect the available row matching rules.")
    done()
    begin("reshape", "Stack matching columns into a longer sheet.", height=790)
    click("Data", "Open Data.")
    click("Reshape to long*", "Open Reshape to long and inspect the heading pattern.")
    done()
    begin("recode-menu", "Create new values from a condition.", height=790)
    click([216, 205], "Select an input column.")
    click("Data", "Open Data.")
    click("Recode*", "Choose Recode.")
    click("+ Add condition", "Add a condition for the selected field.")
    done()
    begin("what-if", "Inspect the tools for varying inputs.", height=790)
    click("Data", "Open Data.")
    click("What-if*", "Point to What-if analysis.", "hover")
    click("Goal Seek", "Open Goal Seek.")
    done()
    begin("normalize", "Inspect the available normalization methods.", height=785)
    click("Data", "Open Data.")
    click("Linguistics", "Point to Linguistics.", "hover")
    click("Normalization", "Open the list of normalizers.", "hover")
    done()


def more():
    begin("paste", "Inspect the paste options for copied cells.", height=735, select=[1, 2, 5, 2])
    click("Edit", "With C2:C6 selected, open Edit.")
    click("Copy", "Copy the selection.")
    click([678, 205], "Choose an empty destination.")
    click("Edit", "Open Edit again.")
    click("Paste special", "Point to Paste special.", "hover")
    click("Values only", "Use Values only to leave the formatting behind.", "hover")
    done()
    begin("recovery", "Inspect recoverable sessions.", height=735)
    click("File", "Open File.")
    click("Recover unsaved*", "Review the local journal for interrupted sessions.")
    done()
    begin("column", "Insert an empty column.", height=735)
    click([332, 151], "Click the heading for column C.")
    click("Insert", "Open Insert.")
    click("Insert column", "Point to Insert column.", "hover")
    click("Right", "Insert a new column after C.")
    done()
    begin("image", "Insert an image without replacing the cell value.", height=735)
    click([669, 207], "Choose the target cell.")
    click("Insert", "Open Insert.")
    click("Image in cell*", "Use Image in cell to select a file.", "hover")
    done()
    begin("locations", "Review the folders for a project.", height=735)
    click("File", "Open File.")
    click("Project*", "Choose Project & save locations.")
    click("Browse*", "Use Browse to choose a folder.", "hover")
    done()
    begin("split", "Show two views of one sheet.", height=735)
    click("View", "Open View.")
    click("Split worksheet", "Point to Split worksheet.", "hover")
    click("Side by side", "Choose Side by side.")
    done()


if __name__ == "__main__":
    d = Screen()
    for job in sys.argv[1:] or ["basics", "filters", "workflows", "sharing", "charts", "data", "more"]:
        globals()[job]()
    d.close()
