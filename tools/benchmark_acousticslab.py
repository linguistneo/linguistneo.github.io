"""Time AcousticsLab and Praat Mass Analyzer on repeated, labeled recordings.

Linux, Python 3.12, cc. Run in a new output directory. Input batches, exported
CSVs and logs are retained under each case's work/ for local inspection.
"""

import argparse
import csv
import hashlib
import io
import json
import math
import os
import platform
import re
import subprocess
import wave
from itertools import zip_longest
from pathlib import Path

from validate_acousticslab import PMA, configure, require, speech_inputs

SOURCES = ("audio1", "audio2", "caught")
# Sets of the three original WAV/TextGrid pairs and sets per joined WAV (0 = separate).
CASES = {"short": (560, 0), "joined": (560, 40), "full": (56, 0)}
FS = 44100
LABELS = ("file_name", "phoneme", "word", "preceding_phone", "following_phone")
TRACKS = [f"f{i}_{p}" for i in range(4) for p in range(10, 100, 10)]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n")


def concatenate(files, count):
    """Repeat whole clips, shifting both interval tiers by exact WAV sample counts."""
    tiers = [[], []]
    audio = io.BytesIO()
    samples = 0
    with wave.open(audio, "wb") as out:
        out.setparams((1, 2, FS, 0, "NONE", "not compressed"))
        for name in SOURCES * count:
            with wave.open(io.BytesIO(files[name + ".wav"])) as wav:
                require(wav.getparams()[:3] == (1, 2, FS), "Expected mono 16-bit 44.1 kHz")
                parts = re.split(r"item \[\d+\]:", files[name + ".TextGrid"].decode())
                for intervals, part in zip(tiers, parts[1:3], strict=True):
                    for t, label in re.findall(r'xmin = ([.0-9]+)\s+xmax = [.0-9]+\s+text = "([^"]*)"', part):
                        intervals.append((samples / FS + float(t), label))
                samples += wav.getnframes()
                out.writeframesraw(wav.readframes(wav.getnframes()))
    duration = str(samples / FS)
    lines = ['File type = "ooTextFile"', 'Object class = "TextGrid"', "", "0", duration, "<exists>", "2"]
    for name, tier in zip(("word", "phone"), tiers):
        lines += ['"IntervalTier"', f'"{name}"', "0", duration, str(len(tier))]
        for i, (start, label) in enumerate(tier):
            end = str(tier[i + 1][0]) if i + 1 < len(tier) else duration
            lines += [str(start), end, f'"{label}"']
    return {"joined.wav": audio.getvalue(), "joined.TextGrid": ("\n".join(lines) + "\n").encode()}


def make_batch(files, directory, repeats, group):
    directory.mkdir()
    if group:
        require(repeats % group == 0, "Incomplete group")
        files = concatenate(files, group)
    samples = 0
    digest = hashlib.sha256()
    for i in range(repeats // (group or 1)):
        for suffix, content in sorted(files.items()):
            name = f"r{i:05d}_{suffix}"
            (directory / name).write_bytes(content)
            digest.update(name.encode())
            digest.update(content)
            if name.endswith(".wav"):
                with wave.open(io.BytesIO(content)) as wav:
                    samples += wav.getnframes()
    return dict(files=repeats // group if group else 3 * repeats, samples=samples,
                seconds=samples / FS, expected_rows=18 * repeats, input_sha256=digest.hexdigest())


def warm_cache(folder):
    for path in sorted(folder.iterdir()):
        with path.open("rb") as stream:
            while stream.read(1024 * 1024):
                pass


def compare(first, second, expected, full):
    """Check all exported identities, then compare nine time points for F0–F3."""
    paired = [0] * 4
    maximum = [0.] * 4
    missing = [0] * 4
    identities = set()
    with first.open(encoding="utf-8-sig") as a, second.open(encoding="utf-8-sig") as b:
        lab, pma = csv.DictReader(a), csv.DictReader(b)
        shared = {k.replace("cogSD_", "cog_sd_") for k in pma.fieldnames if k not in LABELS + ("start_time", "end_time")}
        require(len(shared) == (679 if full else 99) and shared <= set(lab.fieldnames), "Shared columns changed")
        for x, y in zip_longest(lab, pma):
            for row in (x, y):
                require(row and None not in row and None not in row.values(), "Incomplete CSV")
            key = tuple(x[k] for k in LABELS)
            require(key == tuple(y[k] for k in LABELS), f"Label mismatch at {key}")
            for k in ("start_time", "end_time"):
                require(abs(float(x[k]) - float(y[k])) <= 0.000050001, f"Boundary mismatch at {key}")
            item = key[:2] + (x["start_time"], x["end_time"])
            require(item not in identities, "Duplicate identity")
            identities.add(item)
            for j, col in enumerate(TRACKS):
                i = j // 9
                if x[col] and y[col]:
                    diff = abs(float(x[col]) - float(y[col]))
                    require(math.isfinite(diff), "Nonfinite estimate")
                    paired[i] += 1
                    maximum[i] = max(maximum[i], diff)
                elif x[col] or y[col]:
                    missing[i] += 1
    require(len(identities) == expected, "Row count mismatch")
    return dict(rows=expected, shared_acoustic_columns=len(shared), lab_columns=len(lab.fieldnames),
                pma_columns=len(pma.fieldnames), paired_f0_f3=paired, unpaired_f0_f3=missing,
                max_abs_hz_f0_f3=maximum)


def run_case(args, case, script, files, defaults, binaries):
    count, group = CASES[case]
    if args.smoke:
        count, group = (2, 2) if group else (1, 0)
    folder = args.out.resolve() / case
    folder.mkdir(parents=True)
    work = folder / "work"
    work.mkdir()
    batch = make_batch(files, work / "input", count, group)
    config = dict(defaults, input_folder="input", textgrid_folder="input",
                  output_file_path="lab.csv", export_format="csv", number_of_cpu_cores=1)
    if case != "full":
        for key in config:
            if key.startswith("i_want_") and key not in ("i_want_formants", "i_want_pitch", "i_want_to_clean_up_phone_tier"):
                config[key] = False
    write_json(folder / "analysis.json", config)
    settings = configure(script, work, config)
    commands = {
        "lab": [args.lab, "ma", "--config", "../analysis.json"],
        "pma": [args.praat, "--no-pref-files", "--run", work / "run.praat", "1", "1", "1"],
    }
    write_json(folder / "reference.json", dict(case=case, repeats=count, sets_per_join=group,
               **batch, binary_sha256=binaries, pma_revision=PMA, pma_settings=settings,
               affinity=sorted(os.sched_getaffinity(0)), kernel=platform.release(),
               cpu=next(s.split(":", 1)[1].strip() for s in Path("/proc/cpuinfo").read_text().splitlines()
                        if s.startswith("model name")), smoke=args.smoke))
    print(case, batch, flush=True)
    with (folder / "trials.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["case", "trial", "order", "tool", "wall_s", "user_s", "system_s",
                         "peak_rss_kib", "csv_bytes", "csv_sha256"])
        for trial in range(1, 2 if args.smoke else 4):
            tools = ("lab", "pma") if trial % 2 else ("pma", "lab")
            outputs = {}
            for order, tool in enumerate(tools, 1):
                target = work / f"{trial}-{tool}"
                warm_cache(work / "input")
                with target.with_suffix(".log").open("wb") as log:
                    subprocess.run([args.out / "bench_process", "usage.txt", *commands[tool]],
                                   cwd=work, stdout=log, stderr=subprocess.STDOUT, check=True)
                usage = (work / "usage.txt").read_text().split()
                output = work / (tool + ".csv")
                outputs[tool] = output.rename(target.with_suffix(".csv"))
                if tool == "lab":
                    report = (work / "lab.csv.run.json").rename(target.with_suffix(".json"))
                    result = json.loads(report.read_text())
                    require(not result["errors"] and result["rows"] == batch["expected_rows"], "Lab report failed")
                row = [case, trial, order, tool, *usage, outputs[tool].stat().st_size, sha(outputs[tool])]
                writer.writerow(row)
                stream.flush()
                print(*row[:-1], flush=True)
            check = compare(outputs["lab"], outputs["pma"], batch["expected_rows"], case == "full")
            write_json(folder / f"check-{trial}.json", check)
            print("verified", check, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("lab", "praat", "pma", "out"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--case", choices=CASES, action="append", help="repeat to select individual workloads")
    parser.add_argument("--smoke", action="store_true", help="tiny functional checks only")
    args = parser.parse_args()
    args.out = args.out.resolve()
    args.out.mkdir(parents=True, exist_ok=True)
    args.lab, args.praat = args.lab.resolve(), args.praat.resolve()
    allowed = sorted(os.sched_getaffinity(0))
    require(len(allowed) >= 4, "Expected four available logical CPUs")
    os.sched_setaffinity(0, allowed[:4])
    for exe, version in [(args.lab, "Acoustics Laboratory 0.6.0"), (args.praat, "Praat 6.4.48")]:
        actual = subprocess.check_output([exe, "--version"], stderr=subprocess.STDOUT, text=True)
        require(actual.strip().startswith(version), f"Expected {version}, got {actual}")
    script, files = speech_inputs(args.pma)
    source = Path(__file__).with_name("bench_process.c")
    subprocess.run(["cc", "-O2", source, "-o", args.out / "bench_process"], check=True)
    binaries = dict(lab=sha(args.lab), praat=sha(args.praat))
    defaults = args.out / "defaults.json"
    if not defaults.exists():
        subprocess.run([args.lab, "ma", "--write-defaults", defaults], check=True)
    config = json.loads(defaults.read_text())
    require(config.get("measurement_profile") == "praat", "Expected the Praat compatibility build")
    for case in args.case or CASES:
        run_case(args, case, script, files, config, binaries)


if __name__ == "__main__":
    main()
