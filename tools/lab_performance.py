"""Build AcousticsLab's performance pages and overview from the archived trials."""

import csv
import json
from statistics import median
from zipfile import ZipFile

from benchmark_data import BUNDLE, CSV, SOURCE, TOOLS
from chapters import chapter, download, page
from ui import btn, lab, lab_perf
from validate_acousticslab import DATA, PMA

TITLES = {
    "short": "1,680 short recordings",
    "joined": "14 longer recordings",
    "full": "All shared measurement groups",
}
with (DATA / CSV).open() as stream:
    trials = list(csv.DictReader(stream))
with ZipFile(DATA / BUNDLE) as archive:
    checks = {
        case: [json.loads(archive.read(f"{case}/check-{i}.json")) for i in (1, 2, 3)]
        for case in TITLES
    }


def runs(case, tool=None):
    return [r for r in trials if r["case"] == case and (not tool or r["tool"] == TOOLS[tool])]


def stats(case, tool):
    rows = runs(case, tool)
    wall = median(float(r["wall_s"]) for r in rows)
    return {
        "wall": wall,
        "rate": int(rows[0]["rows"]) / wall,
        "rss": median(int(r["peak_rss_kib"]) for r in rows) / 1024,
        "cpu": median(float(r["user_s"]) + float(r["system_s"]) for r in rows),
    }


def metrics(case, compact=False):
    other = "" if compact else "<th>Phones/s</th><th>CPU time</th>"
    table = f"""<div class="tablewrap lab-timing" tabindex="0" role="region" aria-label="{TITLES[case]}">
    <table><thead><tr><th>Tool</th><th>Time to CSV</th><th>Peak memory</th>{other}</tr></thead><tbody>"""
    for tool, name in TOOLS.items():
        a = stats(case, tool)
        other = "" if compact else f'<td>{a["rate"]:,.1f}</td><td>{a["cpu"]:,.2f} s</td>'
        label = f"<strong>{name}</strong>" if tool == "lab" else name
        table += f'<tr><td>{label}</td><td>{a["wall"]:,.2f} s</td><td>{a["rss"]:,.1f} MiB</td>{other}</tr>'
    return table + "</tbody></table></div>"


def trial_table(case):
    lines = [
        "| Trial | Order | Tool | Elapsed (s) | CPU (s) | Peak RSS (MiB) |",
        "| ---: | ---: | --- | ---: | ---: | ---: |",
    ]
    for r in runs(case):
        cpu = float(r["user_s"]) + float(r["system_s"])
        lines.append(
            f'| {r["trial"]} | {r["order"]} | {r["tool"]} | {float(r["wall_s"]):.3f} '
            f'| {cpu:.3f} | {int(r["peak_rss_kib"]) / 1024:.2f} |'
        )
    return "\n".join(lines)


def difference(case):
    a, b = stats(case, "lab"), stats(case, "pma")
    time = 100 * (a["wall"] / b["wall"] - 1)
    memory = 100 * (a["rss"] / b["rss"] - 1)
    return (
        f'AcousticsLab took **{abs(time):.1f}% {"less" if time < 0 else "more"} time** and used '
        f'**{abs(memory):.1f}% {"less" if memory < 0 else "more"} peak memory** than Praat Mass Analyzer.'
    )


def time_range(case, tool):
    times = [float(row["wall_s"]) for row in runs(case, tool)]
    return f"{min(times):.2f}–{max(times):.2f} s"


def track_check(case):
    counts = checks[case][0]["paired_f0_f3"]
    missing = checks[case][0]["unpaired_f0_f3"][0]
    pitch = max(row["max_abs_hz_f0_f3"][0] for row in checks[case])
    formants = max(max(row["max_abs_hz_f0_f3"][1:]) for row in checks[case])
    return (f'| {TITLES[case]} | {counts[0]:,} | {missing:,} | {pitch:.6f} '
            f'| {sum(counts[1:]):,} | {formants:.6f} |')


def overview():
    return f"""<section class="widecopy"><div class="eyebrow">Performance</div>
    <h2>From 10,080 phone intervals to a CSV</h2>
    <p>We measured pitch and formants across 65 minutes 35 seconds of speech and silence. Both tools read the same 1,680 WAV and TextGrid pairs, made by repeating three recordings from Julian Vargo’s test set.</p>
    {metrics("short", compact=True)}
    <p>Each figure is the median of three runs with one file worker on Linux. Peak memory is the highest resident memory used by the analysis process in each run.</p>
    {btn(lab_perf, "See results and methods", "arrow-right", "text")}</section>"""


trials_csv = download("acousticslab/" + CSV, "Download all 18 trials (CSV)")
bundle = download("acousticslab/" + BUNDLE, "Download scripts, settings and output checks (ZIP)")
methods = lab_perf + "benchmarks/"

page(
    lab_perf,
    "Performance",
    "Compare AcousticsLab and Julian Vargo’s Praat Mass Analyzer on processing time, peak memory and the number of phones measured per second.",
    f"""## Pitch and formants for 10,080 phones

{difference("short")} Both tools measured the same 10,080 phone intervals and wrote their results to CSV.

The batch contained **1,680 WAV and TextGrid pairs** totaling 65 minutes 35 seconds. We repeated three recordings from [Vargo’s test set](https://github.com/julian-vargo/Praat-Mass-Analyzer/tree/{PMA}/developer_tools/test_dataset/input_folder) to test how the tools handle a large batch. The repetitions add work without adding new speakers.

{metrics("short")}

Each column reports the median of three warm-cache runs on Linux x86-64. Both tools processed one file at a time with access to the same four logical CPUs. Timing starts at launch and ends after CSV export. Peak memory is the process’s maximum resident set size (RSS).

{trials_csv}

## The same audio in 14 longer recordings

We joined the same clips into **14 files of about 4 minutes 41 seconds each**, preserving all 10,080 labeled intervals and the original pauses. This changes how much audio each application handles at once.

{metrics("joined")}

{difference("joined")} Across the three trials, AcousticsLab took {time_range("joined", "lab")} and Praat Mass Analyzer took {time_range("joined", "pma")}.

All intervals matched. At 42 of 90,720 pitch positions, AcousticsLab returned a value and Praat Mass Analyzer left a blank. These positions came from the same consonant repeated across the 14 files. See the [export checks]({methods}#check-the-exports).

## All shared measurement groups

For a broader analysis we enabled all eleven measurement switches in Vargo’s script, including harmonicity, jitter, shimmer, spectral measurements, voice analysis and MFCCs. Both exports contained **679 shared acoustic columns**. AcousticsLab also calculated four extra ten-bin measures. This smaller batch contained 168 short files, 6 minutes 34 seconds of audio and 1,008 phones.

{metrics("full")}

{difference("full")} Compare elapsed times within each table. Phones per second accounts for the different row counts across tables.

## What peak memory includes

RSS includes resident code, libraries, data and working buffers. It excludes temporary disk space and the operating system’s separate file cache. A lower RSS can still involve substantial disk activity.

AcousticsLab reads audio in ranges and uses temporary files for long resampling transforms. The [Praat script](https://github.com/julian-vargo/Praat-Mass-Analyzer/blob/{PMA}/mass_analyzer.praat#L307-L370) loads a sound and creates analysis objects for the recording. The longest recording can therefore matter as much as the number of files in the folder.

## CPU time and measurement checks

CPU time adds user and system time across threads. It can exceed elapsed time when threads run together. The tests cover one file worker per tool and exclude the desktop interface, forced alignment and data wrangling.

For every pair of exports we checked interval boundaries, phone and word labels, and neighboring phones. We compared pitch and F1–F3 at nine positions in each phone. See the [measurement checks and individual trials]({methods}) for the results, and [numerical validation]({lab.extra}) for other measures.

{bundle}""",
)


def output_table():
    lines = [
        "| Batch | Shared acoustic columns | AcousticsLab CSV | Praat Mass Analyzer CSV |",
        "| --- | ---: | ---: | ---: |",
    ]
    for case, title in TITLES.items():
        fields = checks[case][0]["shared_acoustic_columns"]
        sizes = []
        for tool in TOOLS:
            rows = runs(case, tool)
            mib = median(int(row["csv_bytes"]) for row in rows) / 2**20
            sizes.append(f'{rows[0]["csv_columns"]} columns, {mib:.2f} MiB')
        lines.append(f'| {title} | {fields} | {" | ".join(sizes)} |')
    return "\n".join(lines)


chapter(
    lab_perf,
    "Benchmark methods and trials",
    "Reproduce the three batches, check the CSV exports and inspect each timing and memory reading.",
    f"""## Software and machine

- **AcousticsLab** used the optimized Linux x86-64 build of 0.6.0 with measurement profiles, source revision `{SOURCE[:12]}`. The selected profile was **Praat compatibility**.
- **[Praat Mass Analyzer](https://github.com/julian-vargo/Praat-Mass-Analyzer/blob/{PMA}/mass_analyzer.praat)** used revision `{PMA[:12]}` and [Praat 6.4.48](https://github.com/praat/praat/releases/tag/v6.4.48) in its headless Linux build. The driver sets command-line variables above the main script and leaves Vargo’s analysis code unchanged.
- **Host** was a Linux x86-64 virtual machine on an AMD EPYC 9V74 with a 16 GiB memory limit. Both processes had the same four logical CPUs available. Each used one file worker. Praat could use additional threads within a file. The two analyzers ran sequentially.

## Build the inputs

We used `audio1`, `audio2` and `caught` from [Vargo’s test folder](https://github.com/julian-vargo/Praat-Mass-Analyzer/tree/{PMA}/developer_tools/test_dataset/input_folder). These are mono 16-bit WAV files at 44.1 kHz. The driver checks the source files against their SHA-256 hashes and excludes `caught2`, which duplicates `caught` and its TextGrid. One set contains 309,888 audio samples and 18 labeled phones.

| Batch | Source sets | WAV files | Audio duration | Phone rows |
| --- | ---: | ---: | ---: | ---: |
| Short files | 560 | 1,680 | 65 min 35 s | 10,080 |
| Joined files | 560 | 14 | 65 min 35 s | 10,080 |
| All groups | 56 | 168 | 6 min 34 s | 1,008 |

For the joined batch, we concatenated 40 sets per WAV in the order listed above. We shifted word and phone boundaries by the cumulative sample count, preserving pauses and adding no padding. The two large batches each contain 173,537,280 samples. Joining files changes the context at recording boundaries, so we compare measurements between tools **within** each batch.

## Match the settings

Both tools read channel 1, word tier 1 and phone tier 2. We kept the phone filter empty and enabled whitespace cleanup. Pitch bounds were 50–500 Hz. Burg analysis used five formants, a fixed 5,500 Hz ceiling and a 25 ms effective window. FastTrack and newFAVE-style extraction were off.

The two large batches exported pitch, F1–F5 and their five bandwidths at 10% through 90% of each phone. That gives 99 shared fields per row, or **997,920 requested acoustic values** per batch, including blanks. The all-groups batch enabled every measurement switch in Vargo’s command-line block and the corresponding AcousticsLab settings. It requested **684,432 shared values** across 679 columns.

## Measure time and memory

The driver reads every input before each launch to warm the filesystem cache. It starts a new process for each run. AcousticsLab ran first in trials 1 and 3. Praat Mass Analyzer ran first in trial 2. Each trial wrote new CSV files. Both tools were tested on the same local storage.

- **Elapsed time** uses the Linux monotonic clock from just before process creation through exit. It includes startup, reading WAV and TextGrid files, extraction, CSV output, and AcousticsLab’s run report. File generation, cache warming, post-run checks and the desktop interface are outside the timer.
- **Peak RSS** uses the maximum resident set size returned by `wait4` for that process, divided by 1,024 to convert KiB to MiB. The small C launcher isolates each reading from the Python driver. The measurement includes the loaded application and libraries. We did not subtract a baseline.
- **CPU time** sums the process’s user and system seconds for each run. Phones per second is the verified row count divided by median elapsed time. For each workload we compare independent medians across the three runs, with Praat Mass Analyzer as the percentage baseline.

## Individual trials

### Short files

{trial_table("short")}

### Joined files

{trial_table("joined")}

### All shared measurement groups

{trial_table("full")}

{trials_csv}

## Check the exports

Every pair matched on recording name, phone label, word, neighboring phones and interval boundaries at the precision of Vargo’s CSV. The table gives paired finite values **per trial** and the largest absolute difference over all three trials. An unpaired pitch position has a value from just one tool. Positions that both tools left blank contribute to neither count.

| Batch | F0 pairs | Unpaired F0 | Max. F0 gap (Hz) | F1–F3 pairs | Max. formant gap (Hz) |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(track_check(case) for case in TITLES)}

In each joined recording, AcousticsLab returned pitch for **30%, 40% and 50% of one D interval** near 262.84 s where Praat Mass Analyzer returned blanks. Repeating the recording 14 times produced 42 such positions per trial. The ZIP lists them in `joined/unpaired.csv`. Both tools had the same pitch coverage on the short recordings and the same F1–F3 coverage in every workload.

The checks above cover pitch and the first three formants. The [numerical validation report]({lab.extra}) covers other measurements and explains the different conventions for harmonicity and zero crossings.

{output_table()}

The file sizes are medians. Each tool wrote its native CSV at its usual precision. AcousticsLab included word and phone IDs and 20 channel fields in all three workloads. Its all-groups export also included ten bins each for `cpp`, `soe`, `nPeaks40dB` and `snr`. The timings include this extra work. The trial CSV gives the exact byte counts and output hashes.

## Repeat the benchmark

{bundle}

Extract the ZIP in a new directory on Linux. It contains the input generator, C timer, per-run measurements, settings, checks, and binary hashes. Obtain the two builds listed above. The commands use Python 3.12 with the standard library, Git and a C compiler called `cc`. Use a new output directory for each benchmark.

```sh
git clone https://github.com/julian-vargo/Praat-Mass-Analyzer.git
git -C Praat-Mass-Analyzer checkout {PMA}
python3 benchmark_acousticslab.py --pma Praat-Mass-Analyzer --lab ./acoustics-lab --praat ./praat_barren --out results
```

Use `--case short`, `--case joined` or `--case full` to run one workload. Add `--smoke` for a small installation check. The driver keeps inputs, exports and logs in each workload’s `work` directory. Compare `trials.csv` and `check-1.json` through `check-3.json` with the archived files. Local CPU scheduling, storage, free memory and recording characteristics affect the results.""",
    "benchmarks",
    "RSS runtime throughput CPU wall clock CSV timing memory usage",
)
