"""Render the comparison from the archived measurements, without rerunning either analyzer."""

import csv
import json
from html import escape
from zipfile import ZipFile

from chapters import download, page
from ui import ico, lab
from validate_acousticslab import DATA, PMA, read_export

with (DATA / "comparison.csv").open() as stream:
    results = {(row["dataset"], row["measure"]): row for row in csv.DictReader(stream)}
with ZipFile(DATA / "validation.zip") as archive:
    for row in csv.DictReader(archive.read("recorded-midpoints.csv").decode().splitlines()):
        results[row["dataset"], row["measure"]] = row


def preview():
    body = f"""<div class="report"><div class="simtitle">{ico("chart-spline")} Pitch comparison</div>
    <table><tr><th>Input</th><th>Pitch pairs</th><th>Mean absolute difference (Hz)</th></tr>"""
    for key, title in [("recorded", "Speech"), ("synthetic", "Synthetic vowels")]:
        r = results[key, "f0"]
        body += f"""<tr><td>{title}</td><td>{r["paired"]}</td><td>{float(r["mean_absolute"]):.6f}</td></tr>"""
    return body + "</table></div>"


def comparison(dataset):
    def number(value):
        n = float(value)
        if n == 0:
            return "0"
        if abs(n) < 0.000001:
            return f"{n:.3g}"
        return f"{n:,.2f}" if abs(n) >= 0.1 else f"{n:.6f}"

    rows = [
        "| Measure | Pairs / total | Bias | Mean abs. | Median abs. | Max. abs. |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    frequencies = [
        ("f0", "Pitch (Hz)"),
        ("f1", "F1 (Hz)"),
        ("f2", "F2 (Hz)"),
        ("f3", "F3 (Hz)"),
        ("f4", "F4 (Hz)"),
        ("f5", "F5 (Hz)"),
    ]
    other = [
        ("bw1", "F1 bandwidth (Hz)"),
        ("intensity", "Intensity (dB)"),
        ("harmonicity", "Harmonicity (dB)"),
        ("cog", "Spectral center (Hz)"),
        ("jitter", "Absolute jitter (s)"),
        ("shimmer", "Shimmer (ratio)"),
        ("rms", "RMS amplitude"),
        ("n_zero_crossings", "Zero crossings (count)"),
    ]
    measures = (
        [(key + "_50", label) for key, label in frequencies]
        if dataset == "recorded_vowels"
        else frequencies + other
    )
    for key, label in measures:
        row = results[dataset, key]
        stats = [
            number(row[name])
            for name in ("mean_difference", "mean_absolute", "median_absolute", "max_absolute")
        ]
        rows.append(f"| {label} | {row['paired']} / {row['total']} | " + " | ".join(stats) + " |")
    return "\n".join(rows)


def tracks():
    with ZipFile(DATA / "validation.zip") as z:
        a, _ = read_export(z.read("lab.csv"))
        b, _ = read_export(z.read("pma.csv"))
    series = {}
    names = {
        "f0": "Pitch (Hz)",
        "f1": "F1 (Hz)",
        "f2": "F2 (Hz)",
        "f3": "F3 (Hz)",
        "intensity": "Intensity (dB)",
        "harmonicity": "Harmonicity (dB)",
    }
    for key, row in a.items():
        label = f"{row['phone_id']} · {row['phoneme']}"
        series[label] = {}
        for field, title in names.items():
            cols = [f"{field}_{p}" for p in range(10, 101, 10) if f"{field}_{p}" in row]
            series[label][title] = [
                [float(r[c]) if r[c] else None for c in cols] for r in [row, b[key]]
            ]
    data = escape(json.dumps(series, ensure_ascii=False, separators=(",", ":")))
    return f"""<div class="comparison" data-tracks="{data}" hidden>
    <div class="track-controls"><label>Phone interval<select></select></label><label>Measurement<select></select></label></div>
    <svg role="img" aria-label="AcousticsLab and Praat Mass Analyzer tracks"></svg>
    <div class="track-key"><span>AcousticsLab</span><span>Praat Mass Analyzer</span></div>
    <p class="track-summary" aria-live="polite"></p>
    <details><summary>Show values and differences</summary><div class="tablewrap"><table><thead><tr><th>Position</th><th>AcousticsLab</th><th>Praat Mass Analyzer</th><th>Difference</th></tr></thead><tbody></tbody></table></div></details>
    </div><script defer src="/assets/comparison.js"></script>"""


page(
    lab.extra,
    "Numerical validation",
    "The Praat compatibility profile reproduced Praat Mass Analyzer’s pitch and first three formants to within 0.01 Hz on the tested recordings.",
    f"""## Accuracy on the test recordings

AcousticsLab and [Julian Vargo’s Praat Mass Analyzer](https://github.com/julian-vargo/Praat-Mass-Analyzer) returned **30 matching phone intervals**. The phone, word and neighboring labels matched in every row.

On the recorded speech, both tools made the same voicing decision at **all 162 pitch positions**. They returned 81 pitch estimates and left the same 81 positions blank. The mean absolute difference between the paired estimates was **{float(results["recorded", "f0"]["mean_absolute"]):.6f} Hz**. Each of F1, F2 and F3 had a mean absolute difference below 0.0002 Hz across all 162 positions.

To use these settings, choose **Mass analysis → Measurements → Measurement profile → Praat compatibility**. The tables measure numerical agreement with Praat Mass Analyzer on this sample. They do not establish the true vocal fold frequency or vocal tract resonances of a speaker.

## Inspect one interval

Start with **UW1** in `audio2_8`. At 60% of the vowel, both tools report **126.72 Hz**. The lines overlap wherever estimates are close. The filled point marks AcousticsLab and the ring marks Praat Mass Analyzer. Expand **Show values and differences** for more precision. Gaps mark missing estimates. For intensity, each position marks the end of an averaging bin.

{tracks()}

## How to read the tables

Each pair uses the same phone and the same column in both exports. **Bias** is the mean of AcousticsLab minus Praat Mass Analyzer. The next three columns summarize the absolute differences in the units shown. The denominator counts every requested position. Only finite pairs contribute to differences. Repeated positions in a phone are correlated.

### Recorded speech

Three distinct mono WAVs at 44.1 kHz from [Vargo’s test dataset](https://github.com/julian-vargo/Praat-Mass-Analyzer/tree/{PMA}/developer_tools/test_dataset/input_folder) provide 18 intervals. They include vowels and consonants. The files `audio1`, `audio2` and `caught` contribute 8, 7 and 3 rows. We excluded `caught2` because both its audio and its grid duplicate `caught` byte for byte.

{comparison("recorded")}

- **Jitter and shimmer** use waveform pulses located across the recording. Both programs found enough cycles at the same 45 positions for jitter and 32 for shimmer. A blank indicates that the measurement was unavailable.
- **Harmonicity** depends on how the programs handle Praat’s −200 dB silence code. AcousticsLab marks silent frames as missing before interpolation. Vargo’s script checks the interpolated value for the code. This leaves 26 extra values in the script’s export. Applying the AcousticsLab rule to Praat’s original frames gives the same 68 usable positions and a mean absolute difference of 0.00501 dB. The table shows the unmodified exports.
- **Zero crossings** count both rising and falling crossings in AcousticsLab. On these inputs, the [script’s command](https://github.com/julian-vargo/Praat-Mass-Analyzer/blob/{PMA}/mass_analyzer.praat#L745-L801) with quoted direction flags returned the rising count in Praat 6.4.48. Use a consistent direction rule when comparing counts.

### Recorded vowel midpoints

For a vowel plot, narrow the same speech data to **one midpoint per vowel**. The labels `AO1`, `IY0`, `OW0`, `AH1` and `UW1` identify nine intervals. This subset reuses the recorded phones above.

{comparison("recorded_vowels")}

Both tools returned F1, F2 and F3 for all nine vowels. The largest absolute difference across these 27 estimates was below 0.0002 Hz. Seven of the nine midpoints had a pitch estimate in both exports.

### Synthetic vowels

The [practice recording]({lab.docs}getting-started/sample/) is a three-second, 16 kHz mono WAV. Four repetitions of *a i u* give twelve intervals of 250 ms each. The four groups were synthesized at 112, 118, 124 and 130 Hz.

{comparison("synthetic")}

Both programs returned pitch and F1–F5 at all 108 positions. Their estimates agreed within 0.00005 Hz. Both left the first two and last two intensity bins blank, leaving 116 paired measurements.

## Method and scope

1. We ran the Linux x64 build of **AcousticsLab 0.6.0 with measurement profiles** (source revision `4edd081a2b20`) and **[Praat 6.4.48](https://github.com/praat/praat/releases/tag/v6.4.48)** with Vargo’s [mass_analyzer.praat at {PMA[:8]}](https://github.com/julian-vargo/Praat-Mass-Analyzer/blob/{PMA}/mass_analyzer.praat). The archive includes executable hashes and the exact settings. Both tools read the same four WAV and TextGrid pairs. The driver sets Vargo’s command-line variables above the main script. It leaves the measurement code intact.
2. We used channel 1, word tier 1, phone tier 2, one worker, all shared measurement options, phone whitespace cleanup and no phone filter. The Praat compatibility profile uses whole-recording pitch tracking. Pitch bounds were 50–500 Hz and the voiced/unvoiced transition cost was 0.14. The fixed Burg ceiling was 5,500 Hz with a 25 ms window. Both tools used 12 MFCCs.
3. We matched unique rows by filename stem, phone label and both boundaries rounded to 0.0001 s, the precision of Vargo’s output. We checked word and neighboring labels separately. We matched all 679 acoustic columns by name, mapping `cogSD_` to `cog_sd_`. No normalization, outlier rejection or manual replacement of values was applied.
4. We grouped the columns into 99 measures per dataset by removing the final percentage suffix. Pitch and formants have nine positions per phone, intensity and spectral moments have ten bins, and crossing counts cover whole phones. In the downloads, `lab_only` and `pma_only` count values present in just one export.

These results apply to the **Praat compatibility** profile. [FastTrack and newFAVE-style extraction]({lab.docs}measurements/pitch-and-formants/) use their own ceiling selection methods. This test does not evaluate forced alignment, normalization or clinical accuracy.

## Download and reproduce

{download("acousticslab/comparison.csv", "Download all 99 measures by dataset")}

{download("acousticslab/validation.zip", "Download both exports, settings, column and midpoint results")}

<a class="download" download href="/tools/validate_acousticslab.py">{ico("download")}Download the comparison script</a>

Place `comparison.csv`, `validation.zip` and `validate_acousticslab.py` in one directory. Leave the ZIP intact. Run this check with Python 3.12 using only the standard library.

```sh
python3 validate_acousticslab.py --data . --check
```

To repeat the measurements, put a fresh copy of the [sample ZIP](/assets/data/acousticslab/sample.zip) in a separate directory named `run` as `sample.zip`. Use the Linux binaries above and adjust their paths below. The script checks the source and sample hashes before running either tool. It writes new results under `run`.

```sh
git clone https://github.com/julian-vargo/Praat-Mass-Analyzer.git
git -C Praat-Mass-Analyzer checkout {PMA}
python3 validate_acousticslab.py --data run --pma Praat-Mass-Analyzer --lab ./acoustics-lab --praat ./praat_barren
```

**Reference.** Vargo, Julian (2026). [Praat Mass Analyzer](https://github.com/julian-vargo/Praat-Mass-Analyzer) [Computer software]. Department of Spanish & Portuguese, University of California, Berkeley.""",
)
