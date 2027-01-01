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
    body = f'<div class="report"><div class="simtitle">{ico("chart-spline")} Pitch comparison</div><table><tr><th>Input</th><th>Paired</th><th>Mean absolute difference</th></tr>'
    for key, title in [("recorded", "Speech"), ("synthetic", "Synthetic vowels")]:
        r = results[key, "f0"]
        body += f"""<tr><td>{title}</td><td>{r["paired"]} / {r["total"]}</td><td>{float(r["mean_absolute"]):.4g} Hz</td></tr>"""
    return body + "</table></div>"


def comparison(dataset):
    def number(value):
        n = float(value)
        return f"{n:,.2f}" if abs(n) >= 0.1 else f"{n:.3g}"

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
                [round(float(r[c]), 6) if r[c] else None for c in cols] for r in [row, b[key]]
            ]
    data = escape(json.dumps(series, ensure_ascii=False, separators=(",", ":")))
    return f"""<div class="comparison" data-tracks="{data}" hidden>
    <div class="track-controls"><label>Phone interval<select></select></label><label>Measurement<select></select></label></div>
    <svg role="img" aria-label="AcousticsLab and Praat Mass Analyzer tracks"></svg>
    <div class="track-key"><span>AcousticsLab</span><span>Praat Mass Analyzer</span></div>
    <details><summary>Show values and differences</summary><div class="tablewrap"><table><thead><tr><th>Position</th><th>AcousticsLab</th><th>Praat Mass Analyzer</th><th>Difference</th></tr></thead><tbody></tbody></table></div></details>
    </div><script defer src="/assets/comparison.js"></script>"""


page(
    lab.extra,
    "Numerical validation",
    "How closely does AcousticsLab 0.6.0 agree with Julian Vargo’s Praat Mass Analyzer on the same phone intervals?",
    f"""## What agreed

Both tools returned **30 matching intervals** with the same phone, word and neighbor labels. On the twelve synthetic vowels the mean absolute pitch difference was **0.0055 Hz**. On the three speech recordings it was **23.34 Hz** where both returned pitch, and the programs differed on whether to report pitch at 34 of 162 positions.

For a study that combines outputs, check voicing decisions and large track jumps on your own recordings first. The comparison measures agreement with a second implementation. Neither program supplies ground truth.

## Inspect one interval

In `audio2`, the vowel **UW1** illustrates a near-octave split. At 60% AcousticsLab reports 63.32 Hz and Praat Mass Analyzer reports 126.72 Hz. Compare it with `vowels_1`, the first synthetic *a*. Gaps indicate missing estimates. Intensity positions mark the end of each averaging bin.

{tracks()}

## How to read the tables

Each pair uses the same phone and the same column in both exports. **Bias** is the mean of AcousticsLab minus Praat Mass Analyzer. The next three columns summarize the absolute differences in the units shown. The denominator counts every requested position. Only finite pairs contribute to differences. Repeated positions in a phone are correlated.

### Recorded speech

Three distinct mono WAVs at 44.1 kHz from [Vargo’s test dataset](https://github.com/julian-vargo/Praat-Mass-Analyzer/tree/{PMA}/developer_tools/test_dataset/input_folder) provide 18 intervals. They include vowels and consonants. The files `audio1`, `audio2` and `caught` contribute 8, 7 and 3 rows. We excluded `caught2` because both its audio and its grid duplicate `caught` byte for byte.

{comparison("recorded")}

- **Pitch coverage.** Both tools returned a value at 79 positions, AcousticsLab alone at 32 and Praat Mass Analyzer alone at 2. Both left 49 blank. Treating blanks as zero would change the comparison.
- **Formant tracking.** Half the F1 differences were below 0.46 Hz, but a few were large. At 90% of D in `audio2`, the estimates were 294.83 and 1,748.21 Hz. Inspect consonants and transitions before interpreting a pooled average as a vowel result.
- **Harmonicity.** At 20% of Y in `audio1`, the exports give −0.77 and −224.59 dB. We retained this finite pair. It contributes to the large gap between the median and mean.

### Recorded vowel midpoints

For a vowel plot, narrow the same speech data to **one midpoint per vowel**. The labels `AO1`, `IY0`, `OW0`, `AH1` and `UW1` identify nine intervals. This subset reuses the recorded phones above.

{comparison("recorded_vowels")}

F2 differed by less than 5 Hz at all nine midpoints. F1 was more sensitive to a single phone. Switch the chart to `audio2_6` and **F1**. At 50%, AcousticsLab reports 367.88 Hz and Praat Mass Analyzer reports 240.46 Hz. That pair accounts for most of the absolute F1 difference in this subset.

### Synthetic vowels

The [practice recording]({lab.docs}getting-started/sample/) is a three-second, 16 kHz mono WAV. Four repetitions of *a i u* give twelve intervals of 250 ms each. The four groups were synthesized at 112, 118, 124 and 130 Hz.

{comparison("synthetic")}

RMS amplitude agreed to within $2 \\times 10^{{-15}}$ on the synthetic bins. For intensity, Praat Mass Analyzer left the first two and last two bins of the recording blank. The intensity comparison uses the 116 remaining pairs.

AcousticsLab counted more zero crossings on all 30 phones. On the first *a* the counts were 656 and 328. Keep the tool and version with these values. A single conversion factor would miss the variation across the speech recordings.

## Method and scope

1. We ran the Linux x64 release of **Acoustics Laboratory 0.6.0** and **[Praat 6.4.48](https://github.com/praat/praat/releases/tag/v6.4.48)** with Vargo’s [mass_analyzer.praat at {PMA[:8]}](https://github.com/julian-vargo/Praat-Mass-Analyzer/blob/{PMA}/mass_analyzer.praat). Both read the same four WAV and TextGrid pairs. The driver sets Vargo’s command-line variables above the main script. It leaves the measurement code intact.
2. We used channel 1, word tier 1, phone tier 2, one worker, all shared measurement options, phone whitespace cleanup and no phone filter. Pitch bounds were 50–500 Hz. The fixed Burg ceiling was 5,500 Hz with a 25 ms window. FastTrack was off. Both used 12 MFCCs and a voiced/unvoiced cost of 0.14.
3. We matched unique rows by filename stem, phone label and both boundaries rounded to 0.0001 s, the precision of Vargo’s output. We checked word and neighboring labels separately. We matched all 679 acoustic columns by name, mapping `cogSD_` to `cog_sd_`. No normalization, outlier rejection or manual replacement of values was applied.
4. We grouped the columns into 99 measures per dataset by removing the final percentage suffix. Pitch and formants have nine positions per phone, intensity and spectral moments have ten bins, and crossing counts cover whole phones. In the downloads, `lab_only` and `pma_only` count values present in just one export.

AcousticsLab estimates pitch in local windows. Vargo’s script queries a Praat Pitch object for the whole recording. The intensity averaging, pulse detection and spectral windows also differ. Shared column names alone cannot establish interchangeable measurements. This small test does not evaluate forced alignment, FastTrack, normalization, speaker generalization or clinical accuracy.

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
