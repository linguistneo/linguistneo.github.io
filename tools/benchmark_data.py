"""Package completed AcousticsLab trials or check the published record offline."""

import argparse
import csv
import io
import json
import math
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from benchmark_acousticslab import CASES, FS, TRACKS, compare, sha
from validate_acousticslab import DATA, PMA, require

BUNDLE = "benchmark.zip"
CSV = "performance.csv"
SCRIPTS = ("benchmark_acousticslab.py", "validate_acousticslab.py", "bench_process.c")
TOOLS = {"lab": "AcousticsLab", "pma": "Praat Mass Analyzer"}
SOURCE = "7d646e173fdcbe094c5e4f3a51424940c2ebf58bc38490d7d6df96d075bc69c6"
SOURCE_TREE = "664d3419a82247c29264ceb589afcd427f6d760b477b2657fdf9a4d42eea2403"


def check_case(case, ref, config, checks, trials):
    copies, joined = CASES[case]
    require(ref["case"] == case and not ref["smoke"] and ref["pma_revision"] == PMA, "Wrong workload")
    require((ref["repeats"], ref["sets_per_join"]) == (copies, joined), "Wrong grouping")
    require(ref["files"] == (copies // joined if joined else 3 * copies), "Wrong file count")
    require(ref["samples"] == 309888 * copies and ref["expected_rows"] == 18 * copies, "Unexpected input")
    require(config["measurement_profile"] == "praat" and config["number_of_cpu_cores"] == 1, "Wrong profile")
    require(all(config[k.rstrip("$").lower()] == v for k, v in ref["pma_settings"].items()),
            "Analyzers have inconsistent settings")
    expected = [(i, n, k) for i in (1, 2, 3)
                for n, k in enumerate(("pma", "lab") if i == 2 else ("lab", "pma"), 1)]
    actual = [(int(t["trial"]), int(t["order"]), t["tool"]) for t in trials]
    require(actual == expected, f"{case}: need three alternating pairs")
    for t in trials:
        require(t["case"] == case, "Wrong trial label")
        times = [float(t[k]) for k in ("wall_s", "user_s", "system_s")]
        require(all(math.isfinite(x) and x >= 0 for x in times) and times[0] > 0, "Invalid timing")
        require(int(t["peak_rss_kib"]) > 0 and int(t["csv_bytes"]) > 0, "Empty trial")
    for c in checks:
        require(c["rows"] == copies * 18, "Wrong row count")
        require(c["shared_acoustic_columns"] == (679 if case == "full" else 99), "Wrong feature count")
        for matched, unpaired in zip(c["paired_f0_f3"], c["unpaired_f0_f3"], strict=True):
            require(matched > 0 and unpaired >= 0 and matched + unpaired <= 9 * c["rows"], "Bad track counts")
        require(c["paired_f0_f3"] == checks[0]["paired_f0_f3"] and
                c["unpaired_f0_f3"] == checks[0]["unpaired_f0_f3"], "Review trial-specific counts")


def records(read):
    """Build the public trial CSV from the timer records and paired CSV checks."""
    rows = []
    refs = {}
    for case in CASES:
        ref = refs[case] = json.loads(read(f"{case}/reference.json"))
        config = json.loads(read(f"{case}/analysis.json"))
        checks = [json.loads(read(f"{case}/check-{i}.json")) for i in (1, 2, 3)]
        trials = list(csv.DictReader(io.StringIO(read(f"{case}/trials.csv").decode())))
        check_case(case, ref, config, checks, trials)
        for trial in trials:
            key = trial["tool"]
            check = checks[int(trial["trial"]) - 1]
            rows.append(dict(case=case, tool=TOOLS[key], trial=trial["trial"], order=trial["order"],
                             files=ref["files"], audio_s=ref["samples"] / FS, rows=check["rows"],
                             shared_acoustic_columns=check["shared_acoustic_columns"],
                             csv_columns=check[key + "_columns"], wall_s=trial["wall_s"],
                             user_s=trial["user_s"], system_s=trial["system_s"],
                             peak_rss_kib=trial["peak_rss_kib"], csv_bytes=trial["csv_bytes"],
                             csv_sha256=trial["csv_sha256"]))
    for k in ("binary_sha256", "cpu", "kernel", "affinity"):
        require(all(ref[k] == refs["short"][k] for ref in refs.values()), f"Inconsistent {k}")
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode()


def unpaired_positions(work, trial):
    """Keep the row and time point for every one-sided reading, including its direction."""
    with (work / f"{trial}-lab.csv").open() as a, (work / f"{trial}-pma.csv").open() as b:
        for x, y in zip(csv.DictReader(a), csv.DictReader(b), strict=True):
            for col in TRACKS:
                if bool(x[col]) != bool(y[col]):
                    yield [trial, x["file_name"], x["phone_id"], x["phoneme"], x["start_time"],
                           x["end_time"], col, x[col], y[col]]


def collect(folder):
    """Re-open all exports and compare them again before publishing any measurements."""
    files = {name: Path(__file__).with_name(name).read_bytes() for name in SCRIPTS}
    files["versions.json"] = (json.dumps({
        "acousticslab": "0.6.0 with measurement profiles",
        "source_revision": SOURCE,
        "source_tree": SOURCE_TREE,
        "praat": "6.4.48",
        "pma_revision": PMA,
    }, indent=2) + "\n").encode()
    for case in CASES:
        source = folder / case
        for name in ("analysis.json", "reference.json", "trials.csv", *(f"check-{i}.json" for i in (1, 2, 3))):
            files[f"{case}/{name}"] = (source / name).read_bytes()
        work = source / "work"
        for t in csv.DictReader(files[f"{case}/trials.csv"].decode().splitlines()):
            path = work / f"{t['trial']}-{t['tool']}.csv"
            require(sha(path) == t["csv_sha256"] and path.stat().st_size == int(t["csv_bytes"]),
                    f"Export changed: {path.name}")
        gaps = io.StringIO()
        writer = csv.writer(gaps, lineterminator="\n")
        writer.writerow(["trial", "file_name", "phone_id", "phoneme", "start_s", "end_s", "field", "lab_hz", "pma_hz"])
        for i in (1, 2, 3):
            c = compare(work / f"{i}-lab.csv", work / f"{i}-pma.csv", CASES[case][0] * 18, case == "full")
            require(c == json.loads(files[f"{case}/check-{i}.json"]), f"Check changed for {case} trial {i}")
            if any(c["unpaired_f0_f3"]):
                writer.writerows(unpaired_positions(work, i))
        files[f"{case}/unpaired.csv"] = gaps.getvalue().encode()
    files[CSV] = records(files.__getitem__)
    with ZipFile(DATA / BUNDLE, "w") as z:
        for name, content in files.items():
            z.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
    (DATA / CSV).write_bytes(files[CSV])


def check():
    with ZipFile(DATA / BUNDLE) as z, ZipFile(DATA / "validation.zip") as validation:
        versions = json.loads(z.read("versions.json"))
        require(versions["source_revision"] == SOURCE and versions["source_tree"] == SOURCE_TREE,
                "Review the benchmark source version")
        require(records(z.read) == z.read(CSV) == (DATA / CSV).read_bytes(), "Trial summary changed")
        archived = json.loads(validation.read("reference.json"))["linux_binary_sha256"]
        measured = json.loads(z.read("short/reference.json"))["binary_sha256"]
        require(measured == {"lab": archived["acoustics-lab"], "praat": archived["praat_barren"]},
                "Benchmark and validation used different executables")
        for case in CASES:
            gaps = list(csv.DictReader(z.read(f"{case}/unpaired.csv").decode().splitlines()))
            for trial in (1, 2, 3):
                items = [r for r in gaps if int(r["trial"]) == trial]
                counts = json.loads(z.read(f"{case}/check-{trial}.json"))["unpaired_f0_f3"]
                actual = [sum(r["field"].startswith(f"f{i}_") for r in items) for i in range(4)]
                require(actual == counts, "Unpaired track counts changed")
                if case == "joined":
                    require(len(items) == 42 and len({r["file_name"] for r in items}) == 14 and
                            all(r["phoneme"] == "D" and r["field"] in {"f0_30", "f0_40", "f0_50"}
                                and r["lab_hz"] and not r["pma_hz"] for r in items),
                            "Review the joined-recording availability note")
                else:
                    require(not items, "Review short-recording availability")
        for name in SCRIPTS:
            require(z.read(name) == Path(__file__).with_name(name).read_bytes(), f"Refresh bundled {name}")
    print("Checked 18 timed processes, nine paired exports and three benchmark workloads.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", type=Path, help="completed run directory, including the exports")
    args = parser.parse_args()
    if args.collect:
        collect(args.collect)
    check()
