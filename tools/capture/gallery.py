"""Render graph editor, method and appearance examples from the toy workbooks."""

import sys

from driver import Screen, plots


def graphs(d):
    for key in plots:
        d.plot(key)
        d.snap(key)
    d.plot("g0")
    d.send(panel="viewer")
    d.snap("hero", frames=16)
    for p in ["full", "workflow"]:
        d.plot("g0", workflow=True)
        d.snap("pane-" + p, panel=p, frames=10)
    for n in range(1, 7):
        d.plot("g0", theme=n)
        d.snap("theme-" + str(n), panel="viewer", frames=15)
    for n in [1, 2]:
        d.start(width=960, height=580, split=n)
        d.snap("split-" + str(n))
    for p in ["hardware", "keys", "variables", "save", "functions"]:
        d.start(width=960, height=740, panel=p)
        d.snap(p)


def statistics(d, subset=None):
    """Derive discrete, count, fraction and paired fields only from the sample tokens."""
    import csv
    from pathlib import Path

    from driver import assets

    path = Path(d.tmp.name) / "measurements.csv"
    with (assets / "data/vowels.csv").open() as src, path.open("w") as dest:
        r = csv.reader(src)
        w = csv.writer(dest)
        w.writerow(
            next(r)
            + [
                "is_primary",
                "is_IY",
                "is_IH",
                "F1_F2_ratio",
                "F1_band",
                "stress_rank",
                "duration_ms",
                "is_long",
            ]
        )
        for row in r:
            phoneme, stress, t, f1, f2 = row
            w.writerow(
                row
                + [
                    int(stress == "primary"),
                    int(phoneme == "IY"),
                    int(phoneme == "IH"),
                    round(float(f1) / float(f2), 5),
                    int(float(f1) // 100),
                    ["none", "secondary", "primary"].index(stress),
                    round(float(t) * 1000),
                    int(float(t) >= 0.1),
                ]
            )
    counts = path.with_name("counts.csv")
    with (assets / "data/vowels.csv").open() as src, counts.open("w") as dest:
        tokens = list(csv.DictReader(src))
        w = csv.writer(dest)
        w.writerow(["mean_duration", "primary_count"])
        for n in range(0, len(tokens) - 3, 4):
            block = tokens[n : n + 4]
            w.writerow(
                [
                    round(sum(float(t["duration"]) for t in block) / 4, 6),
                    sum(t["stress"] == "primary" for t in block),
                ]
            )
    estimates = path.with_name("estimates.csv")
    with (assets / "data/forest-plot.csv").open() as src, estimates.open("w") as dest:
        w = csv.writer(dest)
        w.writerow(["group", "estimate", "standard_error"])
        for record in csv.DictReader(src):
            w.writerow(
                [record["phoneme"], record["mean"], (float(record["upper"]) - float(record["lower"])) / 3.92]
            )
    for i in range(108) if subset is None else subset:
        values = {}
        opts = {}
        if i in [0, 1, 2, 79, 99, 100, 101, 102]:
            values.update(x="D, E")
        if i == 102:
            values.update(vowel="A", anchors=["IY", "AA"])
        if i == 2:
            values.update(group="A", remove=False)
        if i in [3, 4, 5, 6, 7, 8, 9, 10, 14, 15, 16, 17, 18, 22, 23, 25, 26, 27, 58, 78] or i >= 103:
            y = {4: "F", 6: "I", 9: "J", 22: "K", 23: "K", 25: "G, H"}.get(min(i, 9) if i >= 103 else i, "D")
            values.update(x="C" if i in [3, 4, 5, 6, 9, 10, 26, 27, 78] or i >= 103 else "C, E", y=y)
        if i >= 103:
            opts.update(count=i - 102)
        if i in [11, 34, 45, 50, 51, 52, 65, 66, 67, 69, 70]:
            values.update(x="C", group="A")
        if i in [30, 32, 64, 76]:
            values.update(x="D", group="F")
        if i in [12, 13]:
            values.update(x="D, E", group="F" if i == 13 else "A")
        if i in [19, 20, 21, 41, 42, 43, 54, 57, 59, 60]:
            values.update(x="C, D, E")
        if i == 24:
            values.update(x="D", y="E")
        if i in [27, 78]:
            values.update(group="A")
        if i == 28:
            values.update(x="D, E", grouped="A")
        if i in [29, 47, 62, 63]:
            values.update(x="D", null=400)
        if i in [31, 33, 35, 36, 68]:
            values.update(x="D, E")
        if i in [37, 49, 77]:
            values.update(x="A, B")
        if i in [38, 48, 71, 73, 75]:
            values.update(x="F, G")
        if i == 39:
            values.update(x="F", event="1")
        if i in [40, 46]:
            values.update(x="A")
        if i in [44, 53]:
            values.update(x="C", y="D, E" if i == 53 else "D", group="A")
        if i == 52:
            values.update(x="D", group="F", y="M")
        if i == 55:
            values.update(x="B, C")
            opts.update(csv=str(estimates), name="Estimates")
        if i == 56:
            values.update(x="A", y="B")
            opts.update(csv=str(assets / "data/kaplan-meier.csv"), name="Follow-up")
        if i == 61:
            values.update(x="C, D", y="F")
        if i == 36:
            values.update(x="C, D, E")
        if i == 67:
            values.update(categorical="B")
        if i == 71:
            values.update(strata="M")
        if i == 72:
            values.update(x="F, G, H")
        if i in [4, 6, 9, 13, 39, 22, 23, 25, 30, 32, 38, 48, 52, 61, 64, 71, 72, 73, 75, 76, 98]:
            opts.update(csv=str(path), name="Measurements")
        if i == 9 or i >= 103:
            opts.update(csv=str(counts), name="Token counts")
            values.update(x="A", y="B")
        if i == 80:
            opts.update(lab=dict(kind=0, outcome="D", predictors="C", absorb="A, B"))
        if i == 81:
            nodes = [
                dict(name=n, column=j + 2, pos=pos)
                for j, (n, pos) in enumerate(
                    [("duration", [0.16, 0.66]), ("f1_50", [0.5, 0.2]), ("f2_50", [0.84, 0.66])]
                )
            ]
            paths = [
                {"from": start, "to": end, "covariance": False} for start, end in [(0, 1), (1, 2), (0, 2)]
            ]
            opts.update(lab=dict(kind=1, nodes=nodes, paths=paths))
        d.start(
            width=940,
            height=940 if i in [11, 30, 32, 34, 44, 45, 50, 52, 53, 65, 66, 67, 68, 69, 70] else 850,
            method=9 if i >= 103 else i,
            values=values,
            **opts,
        )
        if i not in [0, 1, 80, 81, *range(82, 103)] and not any(t == "Run analysis" for t, x, y in d.labels):
            d.send(at=[400, 190], wheel=-40, frames=20)
        d.snap(f"s{i}", frames=6)
        if any(t == "Advanced" for t, x, y in d.labels):
            y = d.pos("Advanced")[1]
            primary = min((x, y) for t, x, v in d.labels if 142 < x < 315 and abs(v - y) < 4)
            d.click("Advanced")
            d.snap(f"advanced{i}")
            d.click(primary)
        if i in (0, 1, 99, 100, 101, 102):
            d.click("Normalize")
            d.snap(f"o{i}", panel="sheets", select=[1, 6], width=1260, height=540)
        if 82 <= i <= 98:
            d.click("Variables")
            d.snap(f"variables{i}")
            d.click("Models")
            d.click("Train and evaluate")
            d.snap(f"o{i}", width=1240, height=820, frames=12)
        if 2 <= i <= 81 or i >= 103:
            d.click("Run analysis")
            d.send(width=1220, height=770, frames=6)
            if i == 2:
                d.send(panel="sheets", select=[1, 8], height=588)
            d.snap(f"o{i}", frames=10)


if __name__ == "__main__":
    d = Screen()
    for job in sys.argv[1:] or ["graphs", "statistics"]:
        {"graphs": graphs, "statistics": statistics}[job](d)
    d.close()
