"""Drive the real spreadsheet in a throwaway profile. Only local sample CSVs enter the process."""

import csv
import gzip
import json
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parents[2]
assets = root / "assets"
directory = assets / "interface"
directory.mkdir(exist_ok=True)
plots = json.loads((root / "tools/plots.json").read_text())


class Screen:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        (Path(self.tmp.name) / "Vowels.csv").write_bytes((assets / "data/vowels.csv").read_bytes())
        self.env = dict(
            os.environ,
            HOME=self.tmp.name,
            XDG_CONFIG_HOME=self.tmp.name,
            XDG_DATA_HOME=self.tmp.name,
            XDG_CACHE_HOME=self.tmp.name,
        )
        self.runner = subprocess.Popen(
            [os.environ["LS_CAPTURE_BIN"]],
            cwd=self.tmp.name,
            env=self.env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        self.frame = None

    def close(self):
        self.runner.stdin.close()
        self.runner.wait()
        self.tmp.cleanup()

    def send(self, **args):
        self.runner.stdin.write(json.dumps(args) + "\n")
        self.runner.stdin.flush()
        raw = self.runner.stdout.readline()
        if not raw:
            raise RuntimeError(str(args.keys()))
        self.frame = json.loads(raw)
        self.labels = self.frame["labels"]
        if self.frame["error"]:
            raise RuntimeError(self.frame["error"])
        return self.frame

    def start(self, theme=1, **kw):
        return self.send(new=theme, frames=8, **kw)

    def pos(self, label, n=-1):
        if isinstance(label, (list, tuple)):
            return label
        matches = [
            (x, y)
            for t, x, y in self.labels
            if t == label or (label.endswith("*") and t.startswith(label[:-1]))
        ]
        if not matches:
            raise KeyError((label, self.labels[-23:]))
        return matches[n]

    def snap(self, file=None, frames=6, **kw):
        raw = Path(self.tmp.name) / "frame.raw"
        record = self.send(save=str(raw), frames=frames, **kw)
        im = Image.frombytes("RGB", (record["width"], record["height"]), raw.read_bytes())
        if file:
            self.write(im, file)
        return im

    def write(self, im, file):
        im.save(directory / (file + ".webp"), lossless=True, method=3)
        if os.environ.get("LS_LABELS"):
            (Path(os.environ["LS_LABELS"]) / (file + ".json")).write_text(
                json.dumps(self.labels, ensure_ascii=False)
            )

    def click(self, label, right=False, n=-1):
        at = self.pos(label, n)
        self.send(at=at, frames=2)
        self.send(at=at, down=True, right=right, frames=1)
        self.send(at=at, down=False, right=right, frames=7)
        return at

    def plot(self, key, tab=0, theme=1, **kw):
        info = plots[key]
        path = assets / "data" / info["csv"]
        names = next(csv.reader(path.open()))

        def col(name):
            return chr(65 + names.index(name)) if name in names else ""

        data = json.load(gzip.open(assets / "charts" / (key + ".gz")))[0]
        spec = data["spec"]
        fields = info["fields"]
        spec.update(
            x=col(fields.get("X")), y=col(fields.get("Y")), zcol=col(fields.get("Z")), sample=1, header=True
        )
        for field in ["group", "gradient", "weight", "upper", "errcol", "label", "xend", "yend"]:
            if field in spec:
                spec[field] = col(spec[field])
        for field, labels in {
            "label": ["Destination", "Parent", "Point labels", "Predicted class"],
            "errcol": ["Lower"],
            "upper": ["Upper"],
            "xend": ["End X", "Angle"],
            "yend": ["End Y", "Length"],
        }.items():
            for label in labels:
                if label in fields:
                    spec[field] = col(fields[label])
        aux = [
            col(v)
            for k, v in fields.items()
            if k
            in (
                "Scalar field",
                "U",
                "V",
                "W",
                "High",
                "Low",
                "Close",
                "C",
                "Grid A",
                "Grid B",
                "Value",
                "Height",
                "Red",
                "Green",
                "Blue",
                "End",
                "Lower limit",
                "Upper limit",
                "Second measure",
            )
        ]
        if aux:
            spec.setdefault("studio", {})["aux"] = (aux + [""] * 3)[:3]
        if "Fields" in fields:
            spec.setdefault("studio", {})["fields"] = ", ".join(map(col, fields["Fields"].split(", ")))
        if key == "l21":
            spec["layers"][0]["column"] = col("phoneme")
        self.start(theme, width=1220, height=826, csv=str(path), name="Sample", **kw)
        self.send(plot=data, compute=bool(data["filters"]), tab=tab, frames=10)
        return self.send(frames=4)
