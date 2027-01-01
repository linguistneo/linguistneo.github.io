"""AcousticsLab with measurement profiles. Lessons use the same WAV and TextGrid as validation."""

import validation
from chapters import chapter, download, guide, section
from ui import capture, demo, gallery_view, git, graph, lab, product_overview

basics = section(
    lab,
    "getting-started",
    "Getting started",
    "folder-open",
    "Choose a build and turn three seconds of synthetic vowels into a measurement table.",
)
alignment = section(
    lab,
    "forced-alignment",
    "Forced alignment",
    "audio-lines",
    "Match transcripts to recordings, inspect a model and check word and phone tiers.",
)
analysis = section(
    lab,
    "mass-analysis",
    "Mass analysis",
    "chart-spline",
    "Measure labeled phones or sample a WAV at regular time steps.",
)
measures = section(
    lab,
    "measurements",
    "Measurement reference",
    "table-2",
    "Read frequency, intensity, voice and spectral columns and choose a formant ceiling.",
)
wrangling = section(
    lab,
    "data-wrangling",
    "Data wrangling",
    "filter",
    "Repair labels, normalize formants, filter contexts and reshape trajectories.",
    f"""For advanced graphing and visualization, open [LingSheets](/lingsheets/).
    Its [graphing guide]({graph}) covers vowel plots, trajectories and other ways to explore your exported table.""",
)
cli = section(
    lab,
    "command-line",
    "Command line",
    "file-code",
    "Repeat the sample, save settings and check a batch report.",
)
sample_download = download("acousticslab/sample.zip", "Download the sample project")
midpoints = download("acousticslab/midpoints.csv", "Download the 12 midpoint rows")

chapter(
    basics,
    "Install AcousticsLab",
    "Choose the build for your system and check the measurement profile.",
    f"""## Choose a build

Check [public releases]({git}) for AcousticsLab. Choose one installer or one portable build. Check your processor in Windows **Settings → System → About**, **About This Mac** or the output of `uname -m` on Linux.

| System | Processor | Installer or portable build | Desktop requirements |
| --- | --- | --- | --- |
| Windows | x64 or ARM64 | Setup EXE or standalone EXE | WebView2 Runtime |
| macOS | Apple silicon or Intel | PKG or unzipped app | Matching processor build |
| Linux | amd64 or arm64 | DEB or extracted tar.gz | GTK 3 and WebKitGTK 4.1 |

Compare the package’s SHA-256 with the release checksum list. Windows builds are unsigned and Mac builds lack notarization. If installation is blocked, follow your system’s security policy.

## Check your work

Launch the app. You should see **Forced alignment**, **Mass analysis** and **Data wrangling**. Processing runs locally. The compiled analyzer works without a separate Praat, MFA, Python or Rust installation. Only the alignment stage needs a dictionary and model.

For the [validated measurements]({lab.extra}), open **Mass analysis → Measurements** and look for **Measurement profile → Praat compatibility**. The current source build and the earlier installer both display 0.6.0. The profile menu identifies the build used in this guide.

In a terminal, try `acoustics-lab --version` and `acoustics-lab --diagnose`. See [command paths]({cli}sample/) for installed and portable builds.""",
    "install",
)

sample = chapter(
    basics,
    "Measure twelve vowels",
    "Run your first analysis with a WAV and TextGrid that already line up.",
    f"""{demo("al-sample")}

{sample_download}

## In Mass analysis

1. Extract the archive. Open the `sample` folder and confirm that `vowels.wav` and `vowels.TextGrid` sit together. The grid has four repetitions of *aiu*, each with three 250 ms phones.
2. Choose **Mass analysis → Files & output**. Use `sample` for both input folders. Set **Export format** to **Parquet** and choose a new `measurements.parquet` in the sample folder.
3. Set word tier **1**, phone tier **2** and one CPU core. Under **Analysis settings**, use channel **1**. Under **Measurements**, keep **Praat compatibility** and the default measurement groups.
4. Click **Run analysis**. Check for **12 rows**. If you see 300, the app sampled the recording without its grid.

## In Data wrangling

1. Open **Data wrangling**. Confirm the Parquet path and click **Inspect file**. With the defaults, expect 748 columns and three phone labels.
2. Under **Vowel spacing** choose **Yes** for `a`, `i` and `u`. Keep four formants. Leave row filters and outlier variables blank.
3. Choose **Export** and check the new filename. Click **Save processed file**. The demonstration uses CSV for the processed table. You can also keep Parquet.

## Check your work

Both tables have 12 rows, four word IDs and twelve phone IDs. Each row has nine F1 estimates. Compare the first three midpoints with this run, rounded to two decimals.

| Phone ID | Label | Start (s) | End (s) | F1 (Hz) | F2 (Hz) |
| --- | --- | ---: | ---: | ---: | ---: |
| vowels_1 | a | 0.00 | 0.25 | 887.26 | 1269.76 |
| vowels_2 | i | 0.25 | 0.50 | 345.79 | 2151.68 |
| vowels_3 | u | 0.50 | 0.75 | 828.01 | 847.38 |

{midpoints}

The small CSV keeps selected columns from the processed table. These are measurements of a synthetic signal. See the [Praat comparison]({lab.extra}) for the same sample and three recorded examples.""",
    "sample",
    "quick start tutorial",
)

chapter(
    basics,
    "Choose a starting point",
    "Use only the stages your files need.",
    f"""## What do you have?

| Input | First tool | Result |
| --- | --- | --- |
| WAV and transcript, with a pronunciation dictionary and compatible model | [Forced alignment]({alignment}) | TextGrid with word and phone boundaries |
| WAV and a matching interval TextGrid | [Mass analysis]({analysis}textgrids/) | One row per retained phone |
| WAV alone | [Regular sampling]({analysis}time-steps/) | One row per time step |
| Measurement CSV or Parquet | [Data wrangling]({wrangling}) | A new analysis table |

## Keep the stages separate

Use one folder for originals, another for alignments and another for results. Give recordings distinct names across speakers. Keep a copy of each settings file and the report beside the raw output. A finished TextGrid batch supplies folder paths to Mass analysis. A completed measurement run supplies the table path to Data wrangling.

## Check your work

Before a large run, follow one recording from the source file to a single row. Check the recording name, tier labels, start and end in seconds, and selected channel. An utterance transcript still needs word and phone boundaries.""",
    "workflow",
)

prepare = chapter(
    alignment,
    "Pair audio and transcripts",
    "Prepare one recording per file and match its name to the text.",
    f"""{capture("al-alignment", "Batch alignment separates source and destination folders from the dictionary, model and decoder settings.")}

## Arrange a small corpus

```text
audio/
  speaker01.wav
  speaker02.wav
text/
  speaker01.lab
  speaker02.lab
models/
  pronunciation.dict
  acoustic.zip
```

1. Put the words spoken in `speaker01.wav` in `speaker01.lab`. Plain `.txt` also works. Use a matching filename stem and mirror subfolders under `text`.
2. For long recordings, provide utterance intervals in a TextGrid. Use one interval tier per speaker and check the channel assignment. The aligner needs an existing transcript.
3. In **Forced alignment → Batch** set **WAV folder** to `audio`, **TextGrid or transcript folder** to `text` and **Aligned output folder** to a new folder, such as `aligned`. Leave the transcript field blank if the text sits beside each WAV.

## Check your work

List the stems in both input folders. Each recording needs its own transcript. Keep **Skip unmatched recordings** off for the first pass so a missing partner is visible. Already have word and phone intervals? Go straight to [Mass analysis]({analysis}textgrids/).""",
    "prepare",
)

chapter(
    alignment,
    "Inspect a model and vocabulary",
    "Verify that the model, dictionary and transcript use compatible units.",
    """## Choose language resources

1. Under **Language resources**, choose a pronunciation dictionary in `.dict` or `.txt` and a compatible MFA GMM-HMM acoustic model ZIP. **Local models** lists files you already have.
2. Click **Inspect model**. The reader expects a Kaldi binary `final.mdl`, a `tree`, `meta.json` and a phone map from `phones.txt`, `phones.sym` or metadata. Neural models and some MFA archive variants are unsupported.
3. Choose **Validate corpus** in Batch. Check unknown words against the recording and dictionary. Review punctuation, capitalization and the symbols in the pronunciation entries before changing decoder settings.

## Check your work

Correct one unknown word and validate again. A transcription error belongs in the transcript. A missing pronunciation belongs in a working copy of the dictionary, using phones the model knows. Keep the model and dictionary version numbers with the run.""",
    "model-and-dictionary",
)

chapter(
    alignment,
    "Align and inspect a recording",
    "Check a few boundaries by ear before processing the full corpus.",
    f"""## Try one file

1. Select **Forced alignment → Single recording**. Choose a WAV, its transcript and a fresh output path ending in `.TextGrid`.
2. Select the dictionary and model. Choose **Long TextGrid**. For multichannel audio check **Channel override**, which counts from one. **Show command** displays the equivalent terminal invocation.
3. Click **Run alignment**. Open the grid with the WAV in Praat. Listen around a stop release, a vowel onset and a pause. Check that the words agree with the transcript and the phone intervals align with the signal.

## Run a batch

Use **Batch** with the [paired folders]({prepare}). Start with **Concurrent files** set to 1. Enable **Export quality reports** for utterance and interval diagnostics. Leave **Replace matching alignments** off unless you intend to replace existing results.

## Check your work

Check the order and names of the word and phone tiers for each speaker before setting the tier numbers in Mass analysis. Long and short TextGrids work as input. CSV and JSON are alternative alignment exports. For a nested corpus, analyze each matching subfolder separately.""",
    "run",
)

grid = chapter(
    analysis,
    "Read a WAV and TextGrid",
    "Keep the original interval numbers while selecting the phones you need.",
    f"""{capture("al-sample-0", "Files & output pairs vowels.wav and vowels.TextGrid by the shared name vowels.")}

## In Mass analysis

1. Choose **Files & output**. Set **Input folder** to the folder of WAVs. Select the corresponding **TextGrid folder** or leave it blank to search beside the recordings. Only the top level is read.
2. Choose CSV or Parquet and a new filename with the matching extension. CSV is convenient for inspection. Parquet preserves column types and supports selective reading.
3. Count interval tiers from one. The [sample]({sample}) uses word tier 1 and phone tier 2. Set the word tier to 0 to omit it. Two optional miscellaneous tiers can carry labels such as speaker and task. These labels and the word come from the phone midpoint.
4. Under **Analysis settings** choose the primary channel. Leave **Phonemes to be analyzed** blank for all eligible phones. The analyzer skips empty labels, `sil` and `<unk>`. **Clean phone-tier whitespace** removes whitespace within phone labels.

## Check your work

Run the sample with `i` in the phone field. Expect `vowels_2`, `vowels_5`, `vowels_8` and `vowels_11` as phone IDs. The original interval indices survive filtering. Each retained row has `a` before it and `u` after it.

The analysis field tests whether the complete phone label occurs within the supplied string, with case preserved. For exact lists of overlapping labels, measure all phones and [filter the table]({wrangling}filters/) afterward.""",
    "textgrids",
)

chapter(
    analysis,
    "Sample a WAV without a grid",
    "Create a time series with one observation every 10 ms.",
    f"""## In Mass analysis

1. Copy just `vowels.wav` from the [sample project]({sample}) to a new folder. Leave its TextGrid in the original folder.
2. Choose the new folder as **Input folder**. Clear **TextGrid folder**. An explicit folder with no matching grid produces an error.
3. Under **Analysis settings** set **Analysis timestep** to `0.01` s and **Analysis window** to `0.04` s. Use channel 1.
4. Choose a new CSV path and click **Run analysis**.

## Check your work

The three-second file gives **300 rows**, from 0.00 to 2.99 s. Look for `f0` and `f1` without percentage suffixes. Some estimators need extra audio around the center, so edge measurements can be blank.

| time_s | window_start | window_end | word_id |
| ---: | ---: | ---: | --- |
| 0.00 | 0.00 | 0.02 | vowels_1 |
| 0.01 | 0.00 | 0.03 | vowels_2 |
| 0.02 | 0.00 | 0.04 | vowels_3 |

The window clips at the file boundaries. Here `word_id` counts sample positions. In a batch mixing paired and unpaired recordings, check `analysis_mode` for `textgrid` or `time_step`. The time-step fields gain a `sample_` prefix in that table.""",
    "time-steps",
    "unaligned regular sampling",
)

chapter(
    analysis,
    "Read a measurement row",
    "Distinguish a point in a phone from a bin spanning part of it.",
    f"""## Locate the phone

In [the sample]({sample}), filter to `phone_id = vowels_2`. The row represents `i` from 0.25 to 0.50 s. The three phones in the first word share `word_id = vowels_1`. Keep the ID columns separate even when their values happen to match.

## Read the suffixes

For start $s$, end $e$ and percentage $p$, the corresponding time is

$$t_p=s+(e-s)p/100.$$

| Column | Interpretation | In this row |
| --- | --- | --- |
| `f1_50` | F1 at the midpoint | 0.375 s, about 345.79 Hz |
| `f0_90` | Pitch at 90% | 0.475 s |
| `intensity_50` | Mean intensity for the fifth tenth | 0.350–0.375 s |
| `rms_100` | RMS amplitude in the final tenth | 0.475–0.500 s |
| `jitter_50` | Local absolute jitter around the midpoint | 0.350–0.400 s |
| `n_zero_crossings` | Count across the phone | 0.250–0.500 s |

## Check your work

Expect nine columns per pitch or formant track, from 10 to 90. A ten-bin measure ends at 100. Leave missing estimates blank when calculating a mean. If you need duration in milliseconds, subtract `start_time` from `end_time` and multiply by 1,000. This row lasts 250 ms.""",
    "columns",
    "column names units deciles duration",
)

pitch = chapter(
    measures,
    "Pitch and formants",
    "Choose a pitch range and a formant ceiling before comparing speakers.",
    f"""{capture("al-sample-1", "In Measurements, select the Praat compatibility profile for a fixed ceiling.")}

## Inputs

Select **Pitch** and **Formants**. In **Analysis settings**, the defaults are a 50–500 Hz pitch range, a 5,500 Hz formant ceiling and a 0.025 s formant window. The pitch ceiling limits the search for the fundamental. The formant ceiling sets the upper limit for the resonance analysis.

## Choose a measurement profile

Under **Measurements → Measurement profile**, choose the method for your study. Save the profile with your results.

- **Praat compatibility** uses a fixed ceiling, resamples the recording to twice that frequency and centers the Burg frames on Praat’s time grid. Use this default for the [numerical comparison]({lab.extra}).
- **FastTrack** searches for a ceiling for each interval and samples the winning formant track. See [FastTrack settings]({measures}fasttrack/) for the search range and fit checks.
- **newFAVE-style** searches 40 ceilings and samples fitted F1–F3 curves. With a TextGrid it keeps recognized vowels longer than 50 ms. It implements the initial per-vowel search and omits corpus-level speaker optimization.

All three use the same main pitch track. AcousticsLab evaluates candidates at regular intervals over the whole recording. Dynamic programming penalizes large frequency jumps and applies the same cost to entering and leaving a voiced stretch.

## Output

| Columns | Units | What to inspect |
| --- | --- | --- |
| `f0_10` … `f0_90` | Hz | Gaps, sudden doubling or halving across a voiced stretch |
| `f1_50` … `f5_50` | Hz | Midpoint resonances ordered by frequency |
| `bw1_50` … `bw5_50` | Hz | Bandwidths of the corresponding estimates |

## Check a track

Take a long vowel. Compare its 40%, 50% and 60% columns with the surrounding signal and spectrogram. A blank pitch can indicate that no voiced candidate was accepted. Record the chosen settings before rerunning. Compare a phone with the [interactive Praat tracks]({lab.extra}) at each of the nine positions.""",
    "pitch-and-formants",
    "Burg LPC F0 F1 F2 F3 F4 F5 bandwidth",
)

chapter(
    measures,
    "Try a FastTrack ceiling search",
    "Compare a fixed Burg ceiling with a ceiling selected from fitted trajectories.",
    f"""{capture("al-fasttrack", "FastTrack settings show the candidate range and trajectory controls. Choose the profile under Measurements.")}

## In Mass analysis

1. Save a fixed-ceiling run first. Choose **Measurements → Measurement profile → FastTrack** and give the second export a different name.
2. Open **FastTrack settings**. The default search spans 4,700–7,550 Hz over 20 candidates. Candidates above half the sampling rate are skipped.
3. Start with three formants, five coefficients and a 0.002 s step. The search compares fitted trajectories and applies the enabled heuristics. Keep a record of the frequency and bandwidth checks you change.

## Check your work

Match the outputs by `phone_id`. Inspect `fasttrack_ceiling` in Hz and `fasttrack_error` for the selected fit. A `fasttrack_fallback` of 1 indicates that the search fell back to the fixed ceiling. Inspect short intervals and the per-file fallback count in the report.

The search follows [Barreda’s Fast Track approach](https://doi.org/10.1515/lingvan-2020-0051). The [Praat comparison]({lab.extra}) uses fixed ceilings throughout.""",
    "fasttrack",
)

chapter(
    measures,
    "Intensity, harmonicity and voice",
    "Pick a time scale before interpreting a change in level or periodicity.",
    f"""## Intensity

**Intensity** exports ten bin means in dB. Compare `intensity_min` and `intensity_max` across each phone. The value in `intensity_difference` subtracts the previous analyzed phone’s minimum from the current maximum. The first analyzed row in a file has no predecessor. Calibration and recording gain matter when comparing levels across files.

## Voice

| Selection | Example | Interpretation |
| --- | --- | --- |
| Harmonicity | `harmonicity_50` | Estimated ratio of harmonic energy to noise in dB at the midpoint |
| Jitter and shimmer | `jitter_50`, `shimmer_50` | Absolute period variation in seconds and relative amplitude variation around 50% |
| Voice analysis | `voice_pitch_mean`, `voice_pulses_n` | Interval pitch summary in Hz and estimated pulse count |
| Cepstral peak prominence | `cpp_50` | Periodic peak height above the fitted background in dB |
| Zero crossing rate | `zero_crossing_rate` | Count divided by duration in seconds |

## Check your work

Under **Voice settings** review the voicing and silence thresholds. Very short or aperiodic regions may contain too few usable pulses for jitter or shimmer. Report how many observations remain. Jitter and shimmer use waveform pulses tracked across the recording. AcousticsLab marks silent harmonicity frames as missing before interpolation and counts zero crossings in both directions. See the [Praat comparison]({lab.extra}) for the definitions and results.""",
    "voice",
)

chapter(
    measures,
    "Spectra and cepstral coefficients",
    "Locate fricative moments, vowel peaks and MFCCs in the export.",
    """## Spectral moments

Choose **Spectral moments**. The ten bins summarize the distribution of spectral energy. For the first bin, `cog_10` gives the center of gravity in Hz and `cog_sd_10` its spread in Hz. Skewness describes asymmetry. Kurtosis here is excess kurtosis. Check segmentation and background noise before comparing fricatives.

## Spectral peaks

**Advanced spectral parameters** also enables pitch and formants. Inspect frequencies such as `ltas_f1_50` alongside peak amplitudes such as `a1_50`. For a nasality analysis document the P0 search rule, for example `pa0_via_250_450_50` for a peak amplitude from 250–450 Hz. The A1 / P0 option applies no formant correction.

The **Spectral peaks within 40 dB** option counts local peaks relative to the strongest one. The `snr` fields contain the **subharmonic-to-harmonic ratio**. Avoid interpreting that abbreviation as a signal-to-noise measurement.

## MFCCs

Choose **MFCCs** and set the coefficient count in **Analysis settings**. With 12 coefficients and ten bins, expect 120 fields from `mfcc1_10` through `mfcc12_100`. Compare like coefficients and bin positions. Window and filter choices affect their scale, even when another program uses the same column names.""",
    "spectra",
    "mel frequency MFCC center of gravity skewness kurtosis A1 P0 nasal",
)

chapter(
    wrangling,
    "Inspect a table and clean labels",
    "Protect the original measurements while repairing selected text fields.",
    f"""{
        gallery_view(
            [
                (
                    "al-sample-3",
                    "Inspect file",
                    "",
                    "The analyzer passes the measurement table to Data wrangling.",
                ),
                ("al-sample-4", "Clean columns", "", "Choose only the text columns that need repair."),
            ]
        )
    }

## In Data wrangling

1. Browse to a flat CSV or Parquet table and choose **Inspect file**. Confirm the number of rows, columns and distinct phone labels. Inspect again if you change the file.
2. Under **Clean columns** choose the fields to change, such as `phoneme`, `preceding_phone` and `following_phone`. Leave identifiers alone. CSV import tries UTF-8 and falls back to Windows-1252.
3. Review the cleaning options. Removing digits collapses `AY1` and `AY0` to `AY`. Removing the dental diacritic changes `t̪` to `t`. Turn off any change that discards a contrast you study.
4. Choose **Review output** and inspect the new path. Use **Save processed file** to write a separate table.

For advanced graphing and visualization, choose **Advanced graphing in LingSheets**. This opens the [LingSheets website](/lingsheets/) in your browser. Your data stays on your computer. Open the exported table in LingSheets and follow the [graphing guide]({graph}).

## Check your work

Compare a few labels and IDs in the original and processed files. Keep genuine numeric zeros, especially time 0. If a source uses 99999 or −99999 as a missing code, select the corresponding option. Use [the vowel sample]({
        sample
    }) with no cleaning selections to practice the next step.""",
    "inspect",
)

spacing = chapter(
    wrangling,
    "Normalize vowel formants",
    "Estimate average formant spacing ΔF within a recording, then scale its formants.",
    rf"""{capture("al-sample-5", "All three reference labels are selected for the vowel sample.")}

## Inputs

Inspect the [twelve-vowel table]({sample}) and open **Vowel spacing**. Choose **Yes** for `a`, `i` and `u`. Keep **Number of formants used for spacing** at 4. A reference token needs all four midpoint values. The minimum setting is 3. An empty vowel selection skips normalization.

## Calculation

For reference token $j$ and $N$ formants, first average its scaled midpoint frequencies. Then average those spacings over the $m$ complete reference tokens in the file.

$$d_j=\frac{{1}}{{N}}\sum_{{i=1}}^N \frac{{F_{{i,j}}(50\%)}}{{i-0.5}},\qquad
\Delta F=\frac{{1}}{{m}}\sum_{{j=1}}^m d_j.$$

By default each `file_name` defines a group. Only pool language suffixes when the corresponding files really belong to the same speaker. The app estimates spacing before filtering rows. Groups without complete reference tokens have missing normalized values.

## Check your work

The twelve complete sample tokens give `delta_f` of about 1,067.51 Hz. For the first *a*, dividing 887.26 Hz by 1,067.51 Hz gives `delta_f_f1_50` of about **0.8312**. The ratio is dimensionless. Keep the raw Hz columns for comparison.

{midpoints}

In [LingSheets](/lingsheets/), create a [vowel plot]({graph}vowels/) and group points by `phoneme`. Use either two raw formants or two ratios and label the axes accordingly.""",
    "vowel-spacing",
    "normalization delta f vocal tract length",
)

chapter(
    wrangling,
    "Filter phones and contexts",
    "Keep the four instances of i between a and u.",
    f"""## In Filter rows

1. Inspect the [sample table]({sample}). To normalize against all three vowels, select them under **Vowel spacing** before filtering.
2. Set **Phoneme to keep** to `i`. Enter `a` under **Preceding phones** and `u` under **Following phones**.
3. Enter `^vowels$` for **Filename regular expression**. The anchors require the exact stem. With your own corpus, `^speaker0[1-3]$` keeps speaker01 through speaker03.
4. Choose **Export**. Save a new CSV and compare it with the input.

## Check your work

Four rows survive. The first phone starts at 0.25 s and the last at 2.50 s. All four retain the spacing estimated from the twelve reference tokens. To keep more than one phone, use comma-separated exact labels in **Type one or more phonemes**. The typed labels and the radio selection are combined.""",
    "filters",
)

chapter(
    wrangling,
    "Reshape trajectories and check outliers",
    "Decide whether each row represents a whole phone or one sampled point.",
    f"""## Stack a trajectory

1. Inspect the [sample]({sample}) with no filters. Under **Outlier removal** choose **Reshape trajectories to one row per timestamp**, then **Apply layout and refresh columns**.
2. Leave the numeric variable selection empty for this practice run. Export to a new CSV.
3. Locate `vowels_1` in `phone_id`. Read `f1` on the row with `timestamp` 50. It should equal the original `f1_50`.

There are **108 rows**. Each phone contributes nine positions, 10 through 90. The layout omits the 100 suffix. To retain all ten bins of an intensity track, keep the wide layout.

## Set an outlier rule

Use a separate run. Choose numeric variables and a grouping, such as **Each phoneme**, then review **Remove rows missing a selected measurement**. With $p$ variables the app compares squared Mahalanobis distance to a chi-square quantile with $p$ degrees of freedom. The default probability is 0.975. With two variables the cutoff is about 7.378.

## Check your work

A distance above the cutoff removes the row. Small groups or singular covariance matrices keep complete rows when a distance cannot be fitted. Compare retained IDs and counts by group before accepting the exclusions. Blank variables or a blank probability skip the test.""",
    "trajectories-and-outliers",
    "long format",
)

run_sample = chapter(
    cli,
    "Run the sample in a terminal",
    "Use the desktop executable with the two sample JSON files.",
    rf"""{sample_download}

## Find the executable

Use the command for your installation in place of `acoustics-lab` below. With a portable copy, use the path to the extracted executable.

| System | Command |
| --- | --- |
| Windows PowerShell | `& "$env:LOCALAPPDATA\Programs\Acoustics Laboratory\acoustics-lab.exe" --version` |
| macOS | `"/Applications/Acoustics Laboratory.app/Contents/MacOS/acoustics-lab" --version` |
| Linux DEB | `acoustics-lab --version` |
| Linux archive | `./acoustics-lab --version` from its extracted folder |

## Run the two stages

Extract the ZIP and open a terminal in the **parent** of `sample`. The JSON paths are relative to your current directory. Use a fresh extraction if you already ran the desktop example.

```sh
acoustics-lab ma --validate sample/analysis.json
acoustics-lab ma --config sample/analysis.json
acoustics-lab dw --inspect sample/measurements.parquet
acoustics-lab dw --config sample/wrangle.json
```

## Check your work

The measurement run creates `sample/measurements.parquet` and `sample/measurements.parquet.run.json`. The processing settings select three reference labels and write `sample/measurements_processed.csv`. Expect 12 rows in both tables. Compare the first [normalized value]({spacing}) before changing any settings.""",
    "sample",
    "CLI",
)

chapter(
    cli,
    "Repeat a batch with JSON settings",
    "Record the exact measurement options alongside the table.",
    """## Generate a configuration

```sh
acoustics-lab ma --write-defaults analysis.json
acoustics-lab dw --write-defaults processing.json
```

Edit the paths in the generated files. For a small analysis with default measurements, this is a complete alternative `analysis.json`.

```json
{
  "input_folder": "audio",
  "textgrid_folder": "aligned",
  "output_file_path": "measurements.parquet",
  "export_format": "parquet",
  "number_of_cpu_cores": 1
}
```

Use forward slashes or double backslashes in Windows JSON paths. Run `acoustics-lab ma --validate analysis.json` to check the configuration. Confirm the files are paired before running `acoustics-lab ma --config analysis.json`.

## Align from the command line

For existing transcripts in a separate folder, run the following from the parent of `audio`, `text` and `models`. Use your own compatible resources.

```sh
acoustics-lab fa model inspect models/acoustic.zip
acoustics-lab fa validate audio models/pronunciation.dict models/acoustic.zip --transcript_directory text
acoustics-lab fa align audio models/pronunciation.dict models/acoustic.zip aligned --transcript_directory text --num_jobs 1
```

## Check your work

Review the resulting tiers before measuring. For the processing step, edit `input`, `output` and `format` in `processing.json`, then use `acoustics-lab dw --config processing.json`. Keep the settings with the new table.""",
    "settings",
)

chapter(
    cli,
    "Check a run report",
    "Find failed files, mixed input modes and unexpected row counts before analysis.",
    f"""## Read the report

Open the file ending in `.run.json` beside the measurement table. Check **errors**, **rows**, the settings and the file list. Each file records its mode, channel count, number of rows and FastTrack fallback count. Confirm the results against your input list, especially with **Continue on error** enabled.

| Symptom | What to check |
| --- | --- |
| Hundreds of rows for one short recording | Check the filename stem and whether the file’s mode is `time_step`. |
| A tier is missing | Count interval tiers from one. Check for point tiers and utterance-only transcripts. |
| A selected channel is absent | Verify channel counts across the batch. |
| An output already exists | Choose a fresh filename or move the previous output and report together. |
| Memory or disk runs low | Start with one worker. Reduce **Rows per batch** under **Processing** and choose a local temporary folder with free space. |

## Long recordings

Workers process files concurrently. Space is also needed near the destination. For unusually long bins, spectral estimates use at most the central second. The voice report uses up to two central seconds. Pitch tracking and pulse detection for jitter and shimmer span the recording. FastTrack fits at most 4,096 frames per candidate.

## Stop or repeat

Click **Cancel** or press **Ctrl+C**. Check the destination for completed files before restarting. Use [the synthetic sample]({sample}) to reproduce a problem without sharing participant recordings or private paths.""",
    "reports",
    "troubleshooting",
)

guide(
    lab,
    "Go from a speech recording to a table of phonetic measurements. Use the Praat compatibility profile to reproduce the validation results.",
    "Measure twelve vowels",
    "Use a paired WAV and TextGrid, then normalize the formants in a second table.",
    sample,
    "Run the sample",
    "pitch",
)


def overview():
    product_overview(
        lab,
        "Align transcripts, measure speech and prepare a table for analysis on your computer.",
        ("al-sample-1", 1200, 800),
        "Choose which measurements to include in the analysis of the vowel sample.",
        [
            (
                "Mass analysis",
                "Measure twelve vowels.",
                "Start with the three-second sample. Pair a WAV with its TextGrid to measure each phone or sample a recording at regular time steps.",
                sample,
                "Run the sample",
                demo("al-sample"),
            ),
            (
                "Forced alignment",
                "Already have a transcript?",
                "Pair recordings with existing text, check the dictionary against a local acoustic model and export word and phone boundaries.",
                prepare,
                "Prepare a corpus",
                capture("al-alignment", "Choose audio, transcripts and language resources for a batch."),
            ),
            (
                "Data wrangling",
                "Compare vowels across files.",
                'Choose the reference vowels for each recording, calculate formant spacing and keep the original frequencies beside their normalized values. For advanced graphing and visualization, open <a href="/lingsheets/">LingSheets</a>.',
                spacing,
                "Normalize formants",
                capture("al-sample-5", "All three labels contribute to the sample’s average spacing."),
            ),
            (
                "Validation",
                "Numerical accuracy on 30 phone intervals.",
                "The Praat compatibility profile matched Julian Vargo’s Praat Mass Analyzer on every voicing decision. Paired pitch and F1–F3 estimates agreed within 0.01 Hz across the recorded speech and synthetic vowels.",
                lab.extra,
                "Read the comparison",
                validation.preview(),
            ),
        ],
    )
