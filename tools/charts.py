"""Build the very same Plot + Spec snapshots used by LingSheets' HTML exporter."""

import gzip
import json
import math
import shutil
import subprocess

import numpy as np
import pandas as pd
from catalog import kinds, layers, root, slug, source
from scipy import stats
from scipy.ndimage import gaussian_filter

data = root / "assets/data"
charts = root / "assets/charts"
for d in (data, charts):
    d.mkdir(parents=True, exist_ok=True)
shutil.copyfile(source / "assets/viewer.wasm.gz", charts / "viewer.gz")


def load(name):
    return pd.read_csv(next((source / "toy data").glob(name + "*.csv"))).dropna()


v = load("muhsic_vowels_sample")
v.to_csv(data / "muhsic.csv", index=False)
p = load("pitch_countour")
w = load("washington")
n = load("us_spanish")
t = load("venezuelan")
vowels = "MUHSIC vowels"
pitch = "Pitch contours"
wash = "Washington map"
liquid = "Venezuelan liquid trajectories"
palette = ["#168C69", "#DF6850", "#6169D1", "#D79C23", "#269BCD", "#C85893", "#80BD60"]
scale = ["#3A387C", "#286CAF", "#1D9993", "#55C98F", "#FFDC65"]
meta = {}
grid, ex, ey = np.histogram2d(v.f2_50, v.f1_50, bins=15)
xc, yc = [(a[1:] + a[:-1]) / 2 for a in [ex, ey]]
height = gaussian_filter(grid, 1.15)
gx, gy = np.gradient(height)
bins = pd.DataFrame(
    [
        dict(F2=x, F1=y, count=grid[i, j], height=height[i, j], u=gx[i, j], v=gy[i, j], a=i, b=j)
        for i, x in enumerate(xc)
        for j, y in enumerate(yc)
    ]
)
centers = v.groupby("phoneme", sort=False).mean(numeric_only=True).reset_index()
track = t.assign(window=(t.time / 50).round() * 50)
interval = track.groupby(["phoneme", "window"]).F2.agg(["mean", "std", "count"]).reset_index()
interval = interval[interval["count"] >= 3].copy()
half = stats.t.ppf(0.975, interval["count"] - 1) * interval["std"] / np.sqrt(interval["count"])
interval["lower"] = interval["mean"] - half
interval["upper"] = interval["mean"] + half
ball = v.assign(ms=v.duration * 1000)
ball = ball[ball.ms <= 300].groupby("phoneme", sort=False).head(28)
freq = v.phoneme.value_counts().rename_axis("phoneme").reset_index(name="tokens")
st = v.groupby(["phoneme", "stress"]).size().reset_index(name="tokens")
grid_info = "Bin midpoint F2 and F1 into a 15 × 15 grid. Smooth the counts with a Gaussian kernel of 1.15 cells. The download includes the grid indices and both finite differences."


def mapping(**kw):
    return {k.replace("_", " "): a for k, a in kw.items() if a}


def map_data(regional):
    shapes = []
    if regional:
        z = w.assign(ix=np.floor(w.longitude), iy=np.floor(w.latitude))
        rows = []
        for (x, y), g in z.groupby(["ix", "iy"]):
            name = f"{int(x)}_{int(y)}"
            rows.append([name, g.degree_of_raising.mean(), len(g)])
            shapes.append(
                dict(
                    lines=[[[x, y], [x + 1, y], [x + 1, y + 1], [x, y + 1], [x, y]]],
                    polygon=True,
                    properties=dict(id=name),
                )
            )
        (data / "washington-grid.geojson").write_text(
            json.dumps(
                dict(
                    type="FeatureCollection",
                    features=[
                        dict(
                            type="Feature",
                            properties=a["properties"],
                            geometry=dict(type="Polygon", coordinates=a["lines"]),
                        )
                        for a in shapes
                    ],
                )
            )
        )
        frame = pd.DataFrame(rows, columns=["cell", "mean_raising", "places"])
        key = "id"
    else:
        obj = next(
            o
            for o in json.loads((source / "assets/states.geojson").read_text())["features"]
            if o["properties"]["postal"] == "WA"
        )["geometry"]
        for a in obj["coordinates"] if obj["type"] == "MultiPolygon" else [obj["coordinates"]]:
            shapes.append(dict(lines=a, polygon=True, properties=dict(name="Washington")))
        frame = w
        key = "name"
    return frame, dict(
        features=dict(source="Washington", shapes=shapes, fields=[key]),
        region=key,
        aspect=1.3,
        grid=False,
        outline="#30776A",
        fill="#E1F3EC",
        opacity=0.88,
        resolution=28,
    )


def example(k, L=None):
    spec = dict(
        kind=k,
        colors=palette,
        fg="#213F3F",
        grid_color="#DFEAE7",
        text=17,
        legend_size=16,
        label_size=17,
        radius=4.4,
        width=2.7,
        opacity=0.8,
        bins=18,
    )
    df = v
    src = vowels
    prep = "Use the 757-row sample. Keep the original order and the headings in row 1."
    x, y, g = "f2_50", "f1_50", "phoneme"
    size = label = z = color = endX = endY = None
    local = {}
    extras = {}
    columns = []
    cat = k in [
        5,
        6,
        7,
        8,
        12,
        15,
        46,
        49,
        58,
        62,
        63,
        68,
        69,
        70,
        71,
        84,
        85,
        86,
        88,
        89,
        105,
        109,
        110,
        111,
        112,
        116,
    ]
    if k == 0:
        spec.update(reverse=[True, True], radius=3.8, opacity=0.57)
        if L is None:
            spec.update(layers=[dict(kind=0, level=0.67, fill_alpha=0.10, width=3, tag=1)])
    if k in (1, 2, 3, 4, 14, 19, 21, 23, 24, 25, 26, 27, 40, 41, 43):
        src = pitch
        df = (
            p.assign(window=(p.time / 40).round() * 40)
            .groupby(["speaker", "window"])
            .pitch.agg(["mean", "std", "count"])
            .reset_index()
            .dropna()
        )
        x, y, g = "window", "mean", "speaker"
        prep = "Round time to the nearest 40, then calculate mean pitch and sample SD within each speaker and time bin. Drop bins without an SD."
        if k == 19:
            z = "std"
        if k in (21, 23, 24, 25):
            df = centers.iloc[[1, 0, 3, 4, 2]].copy()
            src = vowels
            x, y, g = "f2_50", "f1_50", None
            spec.update(reverse=[True, True])
            prep = "Average F2 and F1 for each phoneme. Arrange the centroids in perimeter order, starting at IY."
            if k in (24, 25):
                label = "phoneme"
        if k in (26, 27, 40, 41, 43):
            g = "phoneme"
            src = vowels
            df = centers.copy()
            x, y = "f2_50", "f1_50"
            prep = "Calculate mean F2 and F1 per vowel. Use the overall sample means as a common origin."
            df["startF2"] = v.f2_50.mean()
            df["startF1"] = v.f1_50.mean()
            if k == 40:
                prep = "Draw each vowel’s central 50% range on both axes using the first and third quartiles within the vowel."
                df = v.groupby("phoneme").quantile(0.25, numeric_only=True).reset_index()
                q = v.groupby("phoneme").quantile(0.75, numeric_only=True)
                df["upperF2"], df["upperF1"] = q.f2_50.values, q.f1_50.values
                endX, endY = "upperF2", "upperF1"
            else:
                x, y, endX, endY = "startF2", "startF1", "f2_50", "f1_50"
                if k == 43:
                    df["angle"] = np.arctan2(df.f1_50 - df.startF1, df.f2_50 - df.startF2)
                    df["length"] = np.hypot(df.f1_50 - df.startF1, df.f2_50 - df.startF2)
                    endX, endY = "angle", "length"
    if k in (5, 6, 7, 8, 12, 15, 46, 49):
        x, y, g = "phoneme", "duration", None
        df = v[v.duration <= 0.4]
        prep = "Keep durations through 0.4 seconds to inspect the main distribution. Clear this cutoff before drawing conclusions about the long tail."
        if k == 5:
            g = "stress"
        if k == 6:
            spec["error"] = 5
        if k == 12:
            df = v
            y = None
            prep = "Count all tokens in the 757-row sample."
        if k == 8:
            df = n
            x, y = "place_of_articulation", "f2"
            src = "US Spanish nasal stops"
            prep = "Use both places of articulation. Retain the original F2 scale."
        spec.update(radius=3.1, opacity=0.74)
    if k in (9, 10, 13, 17, 32, 36, 37, 44, 45):
        x, y, g = "f1_50", None, None
        spec.update(radius=2.8, bins=28)
        if k == 44:
            x = "duration"
            spec.update(exponent=1.0, coefficient=1000.0)
            local = {"Coefficient": "1000", "Exponent": "1", "Intercept": "0"}
    if k in (11, 39, 94, 95, 96, 97, 98, 99, 108):
        df = bins.copy()
        prep = grid_info
        x, y, g = "F2", "F1", None
        if k in (11, 39):
            color = "height"
            spec.update(bins=15, radius=13, opacity=1)
        if k in (94, 95, 96):
            df["warped_F1"] = df.F1 + 30 * df.height
            y = "warped_F1"
            extras = {"Grid A": "a", "Grid B": "b", "Value": "height"}
            prep += " Add 30 times the height to F1 to make the grid deformation visible."
        if k == 97:
            extras = {"Height": "height"}
        if k in (98, 108):
            df["up"] = df.v + abs(df.v.min()) + 0.1
            extras = {"U": "u", "V": "up"}
            prep += " Add a positive vertical drift of |min(v)| + 0.1 so traces cross the grid."
            spec["studio"] = dict(height=1.5, smooth=100, step=0.4)
        if k == 99:
            a = df.height / df.height.max()
            df["red"], df["green"], df["blue"] = 255 * a, 220 * np.sqrt(a), 190 - 110 * a
            extras = {"Red": "red", "Green": "green", "Blue": "blue"}
            prep += " Divide heights by the maximum to get h. Use 255h, 220√h and 190 − 110h as channels."
    if k in (16, 18, 20, 75):
        df = ball
        prep = "Convert duration to milliseconds. Keep the first 28 tokens per vowel at or below 300 ms."
        if k != 16:
            z = "ms"
        if k in (16, 75):
            size = "ms"
        spec.update(radius=4.5 if size else 5.8, yaw=32, pitch=25)
    if k in (22, 28, 29, 30, 31):
        src = liquid
        df = interval
        x, y = "window", "mean"
        extras = {"Lower": "lower", "Upper": "upper"}
        prep = "Round time to the nearest 50. For each phoneme and window with at least three tokens, compute mean F2 and a pointwise 95% Student t interval."
        spec.update(error=6, opacity=0.65)
        if k != 22:
            df = df[df.phoneme == "rhotic"]
            prep += " Keep rhotics only."
            g = None
    if k in (33, 34, 35, 47, 52, 53, 106):
        g = None
        spec.update(bins=22, colors=scale)
        if k == 53:
            spec["layers"] = [dict(kind=4, y=v.f1_50.mean()), dict(kind=5, x=v.f2_50.mean())]
    if k in (38, 48, 51):
        src = liquid
        df = track
        x, y = "time", "F2"
        spec.update(radius=2.8, opacity=0.55)
        prep = "Keep both liquid categories, with one time and F2 pair per observation."
        if k == 48:
            x = "window"
            prep += " Round time to the nearest 50 so each X has repeated measurements."
    if k in (42, 50):
        df = v.assign(F1=(v.f1_50 / 100).round() * 100, F2=(v.f2_50 / 100).round() * 100)
        x, y = "F2", "F1"
        prep = "Round both formants to the nearest 100 Hz to create repeated coordinates."
        if k == 42:
            g = None
        spec.update(jitter=7 if k == 50 else 0, radius=3.2)
    if k in [*range(54, 66), 116]:
        src = wash
        df, spec["map"] = map_data(cat)
        spec.update(coordinates=4, radius=3.4)
        x, y, g = "longitude", "latitude", None
        prep = "Use complete Washington locations in decimal degrees. Under Axes select U.S. states, focus on Washington, hide the grid and set Y / X aspect to 1.3."
        if cat:
            x, y = "cell", "mean_raising"
            spec["colors"] = scale
            prep = "Group complete locations into one-degree squares by flooring both coordinates. Load the companion GeoJSON under Axes, then join cell to id. Each square represents one occupied grid cell."
            if k == 116:
                extras = {"Second measure": "places"}
        if k in (54, 59):
            color = "degree_of_raising"
        if k in (55, 61, 64):
            size = "degree_of_raising"
            df = df.iloc[::15]
            prep += " Take every fifteenth complete location to separate the symbols."
        if k in (56, 60):
            df = df.iloc[::46].copy()
            prep += " Take every 46th complete location in file order. These connections are a drawing exercise and imply no observed travel."
            if k == 60:
                spec["radius"] = 0.08
                endX, endY = "to_lon", "to_lat"
                df[endX], df[endY] = df.longitude.shift(-1), df.latitude.shift(-1)
                df = df.dropna()
        if k == 57:
            spec["colors"] = scale
    if k in (66, 67, 72, 73, 74):
        columns = ["phoneme", "stress", "duration", "f1_50", "f2_50"]
        if k == 72:
            columns = columns[:2]
        if k in (67, 73, 74):
            columns = columns[2:]
        df = v.copy()
        prep = "Use the displayed fields in order."
        if k in (67, 73, 74):
            df = v.groupby("phoneme", sort=False).head(4 if k == 67 else 17).copy()
            df[columns] = (df[columns] - df[columns].mean()) / df[columns].std()
            prep += (
                " Take the first "
                + ("four" if k == 67 else "17")
                + " tokens per vowel and standardize the three numeric fields using their sample SDs."
            )
        if k == 67:
            label = "phoneme"
        if k == 66:
            df = df.head(20)
            prep += " Take the first 20 rows and set the page size to 10."
        spec["studio"] = dict(pages=10, decimals=3)
        x = y = g = None
    if k in (68, 69, 70, 71):
        df = st
        x, y, g = "phoneme", "tokens", None
        label = "stress"
        prep = "Count tokens for each phoneme and stress pair. Each row represents a combination with positive count."
        if k != 68:
            df = df.copy()
            df["leaf"] = df.phoneme + " " + df.stress.str[0]
            x = "leaf"
            prep += " Append the first letter of stress to each vowel so leaf labels are unique."
    if k in (76, 77, 78, 79, 80, 81, 114):
        prep = grid_info
        df = bins.copy()
        x, y, z, g = "a", "b", "height", None
        spec.update(yaw=32, pitch=28, colors=scale)
        if k == 77:
            df = df.iloc[
                [15 * i + j + d for i in range(14) for j in range(14) for d in [0, 1, 15, 1, 16, 15]]
            ]
            prep += " Split each square along a diagonal. Repeat shared vertices so each three rows describe one triangle."
        if k in (78, 79, 80, 81):
            z = "depth"
            df = pd.concat(
                [
                    df.assign(depth=i, scalar=df.height * np.exp(-(((i - 3) / 2) ** 2)), lift=0.9)
                    for i in range(7)
                ]
            )
            prep += " Stack seven slices at depth d = 0…6 and multiply heights by exp(−((d−3)/2)²). This volume illustrates the layout, with depth assigned for display."
            extras = {"Scalar field": "scalar"} if k < 80 else {"U": "u", "V": "v", "W": "lift"}
            if k >= 80:
                df = df[(df.a % 2 == 0) & (df.b % 2 == 0)]
                prep += " Use every second grid line and a vertical component of 0.9."
                spec["studio"] = dict(height=1.8, step=0.4, smooth=40)
    if k in (82, 83):
        df = p[p.speaker == "a"].sort_values("time").copy()
        df = (
            df.groupby(np.arange(len(df)) // 30)
            .pitch.agg(["first", "max", "min", "last"])
            .reset_index(names="block")
        )
        x, y, g = "block", "first", None
        extras = {"High": "max", "Low": "min", "Close": "last"}
        src = pitch
        prep = "Sort speaker a by time. Take consecutive groups of 30 pitch samples and keep the first, highest, lowest and last reading, including the final partial group."
    if k in (84, 85, 86, 87, 88, 89, 112):
        df = freq.copy()
        x, y, g = "phoneme", "tokens", None
        prep = "Count tokens per vowel, largest group first. Sorted groups illustrate the layout and do not represent successive stages."
        if k == 84:
            df["difference"] = df.tokens - df.tokens.mean()
            y = "difference"
            prep += " Subtract the mean count across the five vowels to obtain signed contributions."
        if k == 87:
            df["index"] = np.arange(len(df))
            x = "index"
            spec["studio"] = dict(min=0, max=int(df.tokens.max()), target=float(df.tokens.mean()))
            prep += " Number the rows from zero. Set the maximum to the largest count and the target to the five-group mean."
    if k in (90, 91, 93, 107):
        df = v.copy()
        g = None
        df["angle"] = np.degrees(np.arctan2(df.f1_50 - df.f1_50.mean(), df.f2_50 - df.f2_50.mean())) % 360
        df["distance"] = np.hypot(df.f1_50 - df.f1_50.mean(), df.f2_50 - df.f2_50.mean())
        x, y = "angle", "distance"
        spec["studio"] = dict(degrees=True)
        prep = "Center F2 and F1. Convert the pair to an angle in degrees and the distance from the center."
        if k == 91:
            df = df.groupby((df.angle // 30) * 30).distance.mean().reset_index()
            prep += " Average distance in each 30° sector."
        if k == 93:
            df["R"], df["X"] = df.f1_50 / 500, (df.f2_50 - 1500) / 500
            x, y = "R", "X"
            prep = "Use F1 / 500 and (F2 − 1500) / 500 as normalized display coordinates. These tokens have no electrical interpretation."
    if k in (92, 113):
        df = v.assign(ms=v.duration * 1000)
        x, y, g = "f1_50", "f2_50", None
        extras = {"C": "ms"}
        prep = "Convert duration to milliseconds for a third positive coordinate. These mixed units illustrate the geometry only. Use comparable parts for a substantive composition."
    if k in (100, 101, 109):
        df = v.assign(observed=(v.phoneme == "IY").astype(int), prediction=(v.f2_50 >= 2100).astype(int))
        x, y, g = "f2_50", "observed", None
        prep = "Code IY as 1 and other tokens as 0. Use F2 as a ranking score. This example reuses the sample and cannot estimate performance on new speakers."
        if k == 109:
            x, y, label = "observed", None, "prediction"
            prep += " Predict 1 when F2 is at least 2100 Hz and leave the optional count blank."
    if k in (102, 103):
        rows = []
        for i, (_, d) in enumerate(v.groupby(np.arange(len(v)) // 20)):
            if len(d) < 3:
                continue
            rows.append(
                [
                    i + 1,
                    math.log2(d.f1_50.mean() / v.f1_50.mean()),
                    stats.ttest_1samp(d.f1_50, v.f1_50.mean()).pvalue,
                ]
            )
        df = pd.DataFrame(rows, columns=["block", "log2_ratio", "p"])
        x, y, g = "log2_ratio" if k == 102 else "block", "p", None
        prep = "Split consecutive tokens into blocks of 20, including the last partial block. Compare each F1 mean to the full sample mean with a two-sided one-sample t test and calculate their log₂ ratio. Reusing a sample reference is for plotting practice only."
    if k == 104:
        df = v.assign(event=1)
        x, y, g = "duration", "event", None
        prep = "Treat each observed vowel ending as an event at its duration. Set event to 1 throughout so the full curve reduces to the empirical survival function."
    if k in (105, 111):
        df = v.iloc[:18].copy()
        df["end"] = df.duration.cumsum()
        df["start"] = df.end - df.duration
        x, y, g = "phoneme", "start", None
        extras = {"End": "end"}
        prep = "Concatenate the first 18 durations in file order. Use the running total as the end and subtract duration for the start. This is a constructed sequence in seconds."
    if k == 110:
        df = v.groupby("phoneme").f1_50.agg(["mean", "sem", "count"]).reset_index()
        diff = stats.t.ppf(0.975, df["count"] - 1) * df["sem"]
        df["lower"], df["upper"] = df["mean"] - diff, df["mean"] + diff
        x, y, g = "phoneme", "mean", None
        extras = {"Lower limit": "lower", "Upper limit": "upper"}
        prep = "Compute one mean F1 per vowel with a separate 95% Student t interval. Treat the intervals as a layout exercise when speakers repeat."
    if k == 115:
        df = v.assign(day=np.arange(len(v)))
        x, y, g = "day", "f1_50", None
        prep = "Number the sample rows from day zero in file order. This constructed calendar shows how the display wraps across weeks."

    if L is not None:
        opt = dict(
            kind=L, width=3, level=0.67 if L == 0 else 0.95 if L == 9 else 0.75, span=0.25, fill_alpha=0.15
        )
        if L == 0:
            opt["tag"] = 1
        if L in (3, 7, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19):
            df = track[track.phoneme == "lateral"]
            src = liquid
            x, y, g = "time", "F2", None
            prep = "Filter to lateral tokens. Each dot is one time and F2 measurement."
            if L in (13, 16, 17, 18):
                x = "window"
                prep += " Round time to the nearest 50 so the layer can summarize repeated observations."
            if L == 11:
                df = interval[interval.phoneme == "lateral"]
                x, y = "window", "mean"
                prep = "Take the mean F2 of laterals within windows of 50 time units, retaining windows with at least three observations."
            spec.update(reverse=[False, False], radius=3.8 if L != 11 else 6, opacity=0.44 if L != 11 else 1)
            opt.update(color="#C44438")
        if L == 1:
            opt.update(width=6)
        if L == 20:
            df = ball
            prep = "Keep the first 28 observations per vowel through 300 ms to inspect individual hull edges."
        if L == 8:
            df = v.copy()
            df["ms"] = df.duration * 1000
            df["rounded"] = df.ms.round(-2)
            df = df[df.ms < 400]
            x, y, g = "ms", "rounded", None
            prep = "Convert duration to milliseconds, keep values below 400 ms and round a second copy to the nearest 100 ms."
            spec["reverse"] = [False, False]
        if L in (2, 4, 5, 6):
            g = None
        if L in (4, 5, 6):
            opt.update(x=1500.0, y=600.0, color="#BE3D33")
        if L == 6:
            opt.update(text="1500 Hz × 600 Hz", width=2)
        if L == 12:
            spec.update(kind=1)
            df = interval[interval.phoneme == "rhotic"]
            src = liquid
            x, y, g = "window", "mean", None
            spec.update(reverse=[False, False], opacity=0.9)
            prep = "Use rhotic F2 means for windows of 50 with at least three measurements."
        if L == 21:
            df = centers
            g = None
            opt.update(column="phoneme", y=-21, width=2, text="{label}")
            prep = "Take the mean F1 and F2 for each phoneme and keep its name alongside the pair."
            local["Text from column"] = "phoneme"
        spec["layers"] = [opt]
    if k in (24, 25):
        spec.update(label_size=25)
    if k == 11:
        spec.update(radius=24)
    if k in (18, 19, 20, 75, 76, 77, 78, 79, 80, 81, 114):
        spec.setdefault("studio", {})["camera"] = 1.2
    if color:
        spec.update(colors=scale, gradient=color)
    if g:
        spec["group"] = g
    if size:
        spec["weight"] = size
    if not g:
        spec["legend"] = 4
    if label:
        spec["label"] = label
    if k in (22, 28, 29, 30, 31):
        spec.update(errcol="lower", upper="upper")
    if k == 6:
        local["Error bars"] = "95% mean CI"
    if k == 53:
        local.update({"Horizontal line": f"{df[y].mean():.4f}", "Vertical line": f"{df[x].mean():.4f}"})
    fields = mapping(X=x, Y=y, Z=z, Color_by_group=g, Point_size=size, Continuous_color=color)
    if label:
        fields[
            {68: "Destination", 109: "Predicted class", 69: "Parent", 70: "Parent", 71: "Parent"}.get(
                k, "Point labels"
            )
        ] = label
    if endX:
        fields.update({"Angle" if k == 43 else "End X": endX, "Length" if k == 43 else "End Y": endY})
    if columns:
        fields = {"Fields": ", ".join(columns), **fields}
    fields.update(extras)
    fields.update(local)
    axes = [x or "", y or ""]
    if k in (9, 12, 13, 36):
        axes[1] = "Count"
    if k in (10, 45):
        axes[1] = "Density"
    if k == 17:
        axes[1] = "Cumulative proportion"
    if k == 32:
        axes = ["Theoretical normal quantiles", x]
    if k == 44:
        axes[1] = "Milliseconds"
    if spec.get("coordinates") == 4:
        axes = ["Plate carrée", ""]
    names = list(
        dict.fromkeys(
            list(columns)
            + [
                a
                for a in (x, y, z, g, label, size, color, endX, endY, *extras.values(), *local.values())
                if a in df.columns
            ]
        )
    )
    df = df[names].dropna().round(9).reset_index(drop=True)
    key = ("l" + str(L)) if L != None else "g" + str(k)
    csv = df.to_csv(index=False)
    if csv not in cache:
        cache[csv] = slug(kinds[k] if L == None else "layer-" + layers[L]) + ".csv"
        (data / cache[csv]).write_text(csv)
    matrix = dict(names=columns, data=[], strings=[])
    if columns:
        vals = df[columns].to_numpy().ravel().tolist()
        if k in (66, 72):
            matrix["strings"] = list(map(str, vals))
        else:
            matrix["data"] = vals
    cats = list(dict.fromkeys(df[x].astype(str))) if cat else []
    keys = list(df[g].unique()) if g else [""]
    series = []
    # Leave the summarization to the app's own filter/rebuild path in WebAssembly.
    rebuild = k in (5, 6, 9, 10, 12, 13, 17, 32, 36, 42, 44, 45, 48)
    for j, name in enumerate(keys):
        group = df[df[g] == name] if g else df
        pts = []
        for i, row in enumerate(group.to_dict("records")):
            xx = cats.index(str(row[x])) if cat else (row[x] if x else i)
            yy = row[y] if y else 1
            pt = dict(x=xx, y=yy, lo=yy, hi=yy, label=str(row[label]) if label else "", size=1.0)
            if size:
                pt["size"] = 3 * math.sqrt(row[size] / df[size].max())
            if z or color:
                pt["z"] = row[z or color]
            if endX:
                pt.update(z=row[endX], size=row[endY])
                if k == 43:
                    pt.update(
                        z=xx + math.cos(row[endX]) * row[endY], size=yy + math.sin(row[endX]) * row[endY]
                    )
            if extras:
                for field, val in zip(("lo", "hi", "size"), extras.values()):
                    pt[field] = row[val]
            if L == 21:
                pt["label"] = row["phoneme"]
            pts.append(pt)
        if k not in (21, 23, 56, 60, 77, 105, 110, 111, 112) and not 66 <= k <= 74 and not 84 <= k <= 89:
            pts.sort(key=lambda a: a["x"])
        item = dict(name=name, facet=0, style=j, local=j, groups=len(keys), v=pts)
        if L == 21:
            item["labels"] = [[pt["label"] for pt in pts]]
        if rebuild:
            item.update(inputs=pts, filter=[0] * len(pts))
        series.append(item)
    xs = [pt["x"] for a in series for pt in a["v"]]
    bw = (max(xs) - min(xs)) / spec["bins"] or 1.0
    for item in series:
        item["bin"] = bw
    ramp = [color, float(df[color].min()), float(df[color].max())] if color else None
    plot = dict(
        spec=spec,
        series=series,
        cats=cats,
        matrix=matrix,
        facets=[""],
        keys=keys,
        offsets=[0],
        ramps=[ramp],
        axes=axes,
        step=1,
        count=len(df),
        rows=len(df),
        available=len(df),
        bin_width=bw,
        zname=z or "",
        filters=["All"] if rebuild else [],
    )
    (charts / (key + ".gz")).write_bytes(
        gzip.compress(json.dumps([plot, None], separators=(",", ":"), allow_nan=False).encode(), mtime=0)
    )
    meta[key] = dict(
        src=src,
        prep=prep,
        fields=fields,
        csv=cache[csv],
        rows=len(df),
        reverse=spec.get("reverse", [False])[0],
        dim3=k in (18, 19, 20, 75, 76, 77, 78, 79, 80, 81, 114),
        kind=spec["kind"],
        bins=spec["bins"],
    )


cache = {}
for k in range(len(kinds)):
    example(k)
for L in range(len(layers)):
    example(0, L)
(root / "tools/plots.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")
subprocess.run(["node", "tools/render.cjs"], cwd=root, check=True)
