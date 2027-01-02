"""Compare Acoustics Laboratory 0.6.0 and Vargo's original script with the same four inputs.

Run with --help for paths. With --check, recompute from the published exports using
only Python's standard library. Neither a Praat installation nor app source is needed.
"""

import argparse
import csv
import hashlib
import io
import json
import math
import re
import statistics
import subprocess
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

PMA = "c802863ac480683e13036fe24ce0344739cb04d0"
SCRIPT_SHA = "cbc9ee0adf68cafd2994e39ba7feebf0b2c4147b9b327136549d961d33ae0b2a"
INPUT_SHA = "d58090692df1981aa93d94d01c52f2df550d2f267ecfaf16588cf333c663e1d5"
SAMPLE_SHA = "97313cee4623e95d12a2306e90efaa03d7ff48b2960128b08df13e75e5b463d0"
DATA = Path(__file__).resolve().parent.parent / "assets/data/acousticslab"
COUNTS = {"audio1": 8, "audio2": 7, "caught": 3, "vowels": 12}
IDENTITY = ["file_name", "phoneme", "start_time", "end_time"]
LABELS = ["word", "preceding_phone", "following_phone"]
VOWELS = {"AO1", "IY0", "OW0", "AH1", "UW1"}
MIDPOINTS = {f"f{i}_50" for i in range(6)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def speech_inputs(repo):
    script = (repo / "mass_analyzer.praat").read_text(encoding="utf-8")
    require(hashlib.sha256(script.encode()).hexdigest() == SCRIPT_SHA, f"Use PMA revision {PMA}")
    folder = repo / "developer_tools/test_dataset/input_folder"
    files = {}
    for name in ("audio1", "audio2", "caught", "caught2"):
        for suffix in (".TextGrid", ".wav"):
            path = folder / (name + suffix)
            files[path.name] = path.read_bytes() if suffix == ".wav" else path.read_text().encode()
    require(hashlib.sha256(b"".join(files.values())).hexdigest() == INPUT_SHA, "PMA inputs changed")
    for suffix in (".TextGrid", ".wav"):
        require(files.pop("caught2" + suffix) == files["caught" + suffix], "Duplicate changed")
    return script, files


def inputs(repo, sample):
    script, files = speech_inputs(repo)
    require(hashlib.sha256(sample.read_bytes()).hexdigest() == SAMPLE_SHA, "Sample archive changed")
    with ZipFile(sample) as z:
        for name in ("vowels.TextGrid", "vowels.wav"):
            files[name] = z.read("sample/" + name)
    return script, files


def configure(script, work, config):
    # Only edit the command-line variables above Vargo's main script.
    top, marker, body = script.partition("# START OF MAIN SCRIPT")
    require(marker, "Missing configuration block")
    paths = {"input_folder$": str(work / "input"), "csv_file_path$": str(work / "pma.csv")}
    settings = {}
    for key in re.findall(r"(?m)^\s*(\w+\$?)\s*=", top):
        if key in paths:
            value = json.dumps(paths[key], ensure_ascii=False)
        elif key == "i_am_using_a_Windows_computer":
            value = "0"
        else:
            raw = config[key.rstrip("$").lower()]
            value = str(int(raw)) if isinstance(raw, bool) else json.dumps(raw)
            settings[key] = raw
        top, n = re.subn(
            rf"(?m)^([ \t]*{re.escape(key)}\s*=\s*).*?$",
            lambda m, replacement=value: m[1] + replacement,
            top,
        )
        require(n == 1, f"Unexpected assignment for {key}")
    (work / "run.praat").write_text(top + marker + body, encoding="utf-8")
    return settings


def measure(args, work):
    script, files = inputs(args.pma, args.data / "sample.zip")
    (work / "input").mkdir()
    for name, data in files.items():
        (work / "input" / name).write_bytes(data)
    lab, praat = args.lab.resolve(), args.praat.resolve()
    for program, expected in [(lab, "Acoustics Laboratory 0.6.0"), (praat, "Praat 6.4.48")]:
        version = subprocess.check_output([program, "--version"], text=True, stderr=subprocess.STDOUT)
        require(version.strip().startswith(expected), f"Expected {expected}, got {version}")
    subprocess.run([lab, "ma", "--write-defaults", "analysis.json"], cwd=work, check=True)
    config = json.loads((work / "analysis.json").read_text())
    require(
        config.get("measurement_profile") == "praat",
        "Use the AcousticsLab build with the Praat compatibility measurement profile.",
    )
    config.update(input_folder="input", textgrid_folder="input", output_file_path="lab.csv")
    settings = configure(script, work, config)
    (work / "analysis.json").write_text(json.dumps(config, indent=2) + "\n")
    subprocess.run([lab, "ma", "--config", "analysis.json"], cwd=work, check=True)
    report = json.loads((work / "lab.csv.run.json").read_text())
    require(not report["errors"] and report["rows"] == sum(COUNTS.values()), "Incomplete analysis")
    subprocess.run(
        [praat, "--no-pref-files", "--run", work / "run.praat", "1", "1", "1"], cwd=work, check=True
    )
    manifest = {
        "lab_profile": config["measurement_profile"],
        "pma_revision": PMA,
        "pma_settings": settings,
        "linux_binary_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (lab, praat)},
        "sha256": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()},
    }
    return {name: (work / name).read_bytes() for name in ("lab.csv", "pma.csv", "analysis.json")} | {
        "reference.json": (json.dumps(manifest, indent=2) + "\n").encode()
    }


def read_export(data):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    columns = reader.fieldnames
    require(columns and len(set(columns)) == len(columns), "Missing or duplicate column")
    rows = {}
    for row in reader:
        require(None not in row and None not in row.values(), "Malformed row")
        # PMA rounds both TextGrid boundaries to 0.0001 s before writing its CSV.
        key = (
            row["file_name"],
            row["phoneme"],
            round(float(row["start_time"]), 4),
            round(float(row["end_time"]), 4),
        )
        require(key not in rows, f"Duplicate {key}")
        rows[key] = row
    require(Counter(key[0] for key in rows) == COUNTS, "Unexpected interval counts")
    return rows, columns


def summary(dataset, measure, values):
    diffs = [a - b for a, b in values if math.isfinite(a) and math.isfinite(b)]
    absolute = list(map(abs, diffs))
    lab_only = sum(math.isfinite(a) and not math.isfinite(b) for a, b in values)
    pma_only = sum(math.isfinite(b) and not math.isfinite(a) for a, b in values)
    stats = (
        [
            statistics.mean(diffs),
            statistics.mean(absolute),
            statistics.median(absolute),
            max(absolute),
            math.sqrt(statistics.mean(d * d for d in diffs)),
        ]
        if diffs
        else [None] * 5
    )
    return [
        dataset,
        measure,
        len(values),
        len(diffs),
        lab_only,
        pma_only,
        len(values) - len(diffs) - lab_only - pma_only,
        *stats,
    ]


def table(groups):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        [
            "dataset",
            "measure",
            "total",
            "paired",
            "lab_only",
            "pma_only",
            "both_missing",
            "mean_difference",
            "mean_absolute",
            "median_absolute",
            "max_absolute",
            "rmse",
        ]
    )
    for key, values in groups.items():
        writer.writerow(summary(*key, values))
    return out.getvalue().encode()


def compare(exports):
    lab, lab_cols = read_export(exports["lab.csv"])
    pma, pma_cols = read_export(exports["pma.csv"])
    require(lab.keys() == pma.keys(), "Unmatched phone intervals")
    names = {c: c.replace("cogSD_", "cog_sd_") for c in pma_cols if c not in IDENTITY + LABELS}
    require(
        len(names) == len(set(names.values())) == 679 and set(names.values()) <= set(lab_cols),
        "Expected 679 shared acoustic columns",
    )
    by_field, by_measure, midpoints = defaultdict(list), defaultdict(list), defaultdict(list)
    for key, row in lab.items():
        other = pma[key]
        require(all(row[k] == other[k] for k in LABELS), f"Context mismatch at {key}")
        dataset = "synthetic" if key[0] == "vowels" else "recorded"
        for source, col in names.items():
            pair = float(row[col] or "nan"), float(other[source] or "nan")
            by_field[dataset, col].append(pair)
            by_measure[dataset, re.sub(r"_\d+$", "", col)].append(pair)
            if dataset == "recorded" and row["phoneme"] in VOWELS and col in MIDPOINTS:
                midpoints["recorded_vowels", col].append(pair)
    require(len(midpoints) == 6 and all(len(v) == 9 for v in midpoints.values()), "Vowel subset changed")
    return table(by_measure), {"fields.csv": table(by_field), "recorded-midpoints.csv": table(midpoints)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA, help="directory containing sample.zip")
    parser.add_argument("--check", action="store_true", help="check the published results offline")
    parser.add_argument("--pma", type=Path, help=f"Praat-Mass-Analyzer checkout at {PMA}")
    parser.add_argument("--lab", type=Path, help="path to acoustics-lab 0.6.0 with measurement profiles")
    parser.add_argument("--praat", type=Path, help="path to praat_barren 6.4.48 (Linux)")
    args = parser.parse_args()
    archive = args.data / "validation.zip"
    summary_path = args.data / "comparison.csv"
    if args.check:
        with ZipFile(archive) as z:
            require(
                json.loads(z.read("analysis.json")).get("measurement_profile")
                == json.loads(z.read("reference.json")).get("lab_profile") == "praat",
                "Expected the Praat compatibility profile",
            )
            results, tables = compare({name: z.read(name) for name in ("lab.csv", "pma.csv")})
            for name, data in tables.items():
                require(data == z.read(name), f"{name} results changed")
        require(results == summary_path.read_bytes(), "Per-measure results changed")
    else:
        if not all([args.pma, args.lab, args.praat]):
            parser.error("Supply --pma, --lab and --praat or use --check")
        with tempfile.TemporaryDirectory() as directory:
            exports = measure(args, Path(directory).resolve())
        results, tables = compare(exports)
        with ZipFile(archive, "w") as z:
            for name, data in (exports | tables).items():
                z.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
        summary_path.write_bytes(results)
    print("Matched 30 intervals and checked 679 acoustic columns across both datasets.")


if __name__ == "__main__":
    main()
