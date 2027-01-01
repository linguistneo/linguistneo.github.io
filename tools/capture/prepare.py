"""Create an isolated build of the app for rendering real egui frames. Requires the app source."""

import os
import re
import shutil
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
app = Path(os.environ.get("LINGSHEETS", here.parents[2] / "LingSheets")).resolve()
out = Path(sys.argv[1]).resolve()
if out == app or app in out.parents or out in app.parents:
    raise ValueError("Use a new directory outside the source tree")
if not (out / ".capture-copy").is_file():
    shutil.copytree(app, out, ignore=shutil.ignore_patterns(".git", "target", "dist"))
    (out / ".capture-copy").touch()


def patched(file, changes):
    text = (app / file).read_text()
    for a, b in changes:
        assert a in text, a
        text = text.replace(a, b, 1)
    (out / file).write_text(text)


patched(
    "src/main.rs",
    [
        (
            "fn main() -> eframe::Result {",
            "fn main() -> eframe::Result { ui::site::run().unwrap(); return Ok(());",
        )
    ],
)
patched("src/ui.rs", [("mod actions;", "pub mod site;\nmod actions;")])
patched("src/ui/graph.rs", [("    tab: usize,", "    pub(super) tab: usize,")])
patched("src/ui/learning.rs", [("    q: Plan,", "    pub(super) q: Plan,")])
# Same 757-row sample as the public download. Give the workbook the public label.
toy = "src/ui/toy_data.rs"
(out / toy).write_text(re.sub(r'"[A-Z]+ vowels(?= ·|")', '"Vowels', (app / toy).read_text()))
shutil.copy(here / "site.rs", out / "src/ui/site.rs")
# Extract the CPU mesh painter from the app's own README capture test.
show = (app / "src/ui/interaction/showcase.rs").read_text()
paint = show[show.index("let mut rgb =") : show.index("let path = PathBuf")].replace(
    "app.ctx.tessellate", "ctx.tessellate"
)
dest = out / "screens/src"
dest.mkdir(exist_ok=True, parents=True)
(dest.parent / "Cargo.toml").write_text("""[package]
name="screens"
version="0.1.0"
edition="2024"
[dependencies]
egui="0.33.3"
""")
(dest / "lib.rs").write_text(
    """use egui::*;
pub fn draw(ctx: &Context, output:FullOutput,images:&std::collections::HashMap<TextureId, ColorImage>,width:usize,height:usize)->Vec<u8>{
let (W,H)=(width,height);
"""
    + paint
    + "\nrgb\n}\n"
)
patched(
    "Cargo.toml",
    [
        (
            "[dependencies]",
            '[profile.dev.package.screens]\nopt-level=3\n[dependencies]\nscreens={path="screens"}',
        )
    ],
)
