"""Capture a visible native LingWrite window on an isolated Linux X11 display."""

import argparse
import os
import re
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageGrab

interface = Path(__file__).resolve().parents[2] / "assets/interface"
size = (2460, 1640)


def window():
    from Xlib import X, display

    connection = display.Display()
    try:
        # Use the client area only. No desktop chrome, visible cursor or resizing.
        root = connection.screen().root
        windows = [
            child for child in root.query_tree().children
            if child.get_wm_class() == ("lingwrite", "lingwrite")
            and child.get_attributes().map_state == X.IsViewable
        ]
        if len(windows) != 1:
            raise SystemExit("Use one LingWrite window on a dedicated X display without a window manager.")
        rect = windows[0].get_geometry()
        if (rect.width, rect.height) != size:
            raise SystemExit(f"Expected {size}, got {rect.width} × {rect.height}. Check the X11 scale.")
        bbox = (rect.x, rect.y, rect.x + rect.width, rect.y + rect.height)
        return ImageGrab.grab(bbox=bbox, xdisplay=os.environ["DISPLAY"])
    finally:
        connection.close()


def encode(shot, key):
    if not re.fullmatch(r"lw-[a-z0-9-]+", key) or shot.size != size:
        raise ValueError(f"Unexpected image key or size for {key}")
    pixels = shot.convert("RGB")
    buffer = BytesIO()
    pixels.save(buffer, "WEBP", lossless=True, method=5)
    buffer.seek(0)
    with Image.open(buffer) as decoded:
        if decoded.convert("RGB").tobytes() != pixels.tobytes():
            raise ValueError(f"WebP pixel mismatch for {key}")
    (interface / f"{key}.webp").write_bytes(buffer.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", help="Asset name without the extension, such as lw-ipa")
    parser.add_argument("--originals", type=Path, help="Also retain the unmodified PNG outside the site")
    args = parser.parse_args()
    frame = window()
    encode(frame, args.key)
    if args.originals:
        args.originals.mkdir(parents=True, exist_ok=True)
        frame.save(args.originals / f"{args.key}.png")
