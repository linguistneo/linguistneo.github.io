"""Decorative site art and the MUHSIC miniatures in the silent grid demos."""

import pandas as pd
from catalog import root, source

sample = pd.read_csv(root / "assets/data/muhsic.csv")
media = root / "assets/media"
media.mkdir(exist_ok=True)


def svg(name, w, h, inner):
    (media / (name + ".svg")).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial, sans-serif">{inner}</svg>'
    )


def scatter():
    # Trim the view to the central window of the sample. Retain true Hz positions.
    body = '<rect width="440" height="287" fill="white"/>'
    x = lambda f: 48 + (2600 - f) * 0.20
    y = lambda f: 17 + (f - 200) * 0.39
    for i in [2500, 2000, 1500, 1000]:
        body += f'<path d="M{x(i)} 15V234" stroke="#e0e9e7"/><text x="{x(i)}" y="251" fill="#4b625e" text-anchor="middle" font-size="12">{i}</text>'
    for i in [200, 300, 400, 500, 600, 700]:
        body += f'<path d="M47 {y(i)}H421" stroke="#e0e9e7"/><text x="38" y="{y(i) + 4}" fill="#4b625e" text-anchor="end" font-size="12">{i}</text>'
    body += '<path d="M47 14V234H421" stroke="#839591" fill="none"/><g font-size="13" fill="#24413a" text-anchor="middle"><text x="235" y="274">F2 (Hz)</text><text transform="translate(12 124) rotate(-90)">F1 (Hz)</text></g>'
    for phoneme, color in [
        ("IY", "#7255D9"),
        ("IH", "#159866"),
        ("AE", "#F19426"),
        ("AA", "#DD5068"),
        ("UW", "#2285EA"),
    ]:
        rows = sample[(sample.phoneme == phoneme) & (sample.stress == "primary")]
        for a, b in zip(rows.f2_50, rows.f1_50):
            if 51 < x(a) < 418 and 18 < y(b) < 230:
                body += f'<circle cx="{x(a):.1f}" cy="{y(b):.1f}" r="3.35" fill="{color}" opacity=".82"/>'
    svg("vowels", 440, 287, body)
    body = ""
    for j in range(29):
        body += f'<path d="M-90 {329 + j * 6} C187 {192 + j * 9} 325 {515 - j * 5} 577 {252 + j * 3} S 956 {-86 + j * 6} 1260 {179 - j * 11}" stroke="#80EDBD" stroke-opacity=".16" fill="none" stroke-width="1"/>'
    svg("contours", 1180, 400, body)
    tree = '<g stroke="#7496DF" stroke-width="1.8" fill="none"><path d="M140 39L72 81M149 39L195 81M190 108L154 156M203 108L245 156M70 108V156M244 181V218M150 181V218M70 181V218"/></g>'
    for a, b, s in [
        (145, 30, "S"),
        (70, 102, "NP"),
        (198, 102, "VP"),
        (70, 177, "N"),
        (151, 177, "V"),
        (245, 177, "NP"),
    ]:
        tree += f'<text x="{a}" y="{b}" text-anchor="middle" font-family="Georgia,serif" font-size="24" fill="#365DB4">{s}</text>'
    svg("tree", 277, 215, tree)
    # The acoustic motif traces the two toy speaker contours with a band of ticks.
    raw = pd.read_csv(source / "toy data/pitch_countour_gam.csv")
    b = ""
    for case in ["a", "b"]:
        q = raw[raw.speaker == case]
        seq = q.groupby((q.time / 10).round()).pitch.mean()
        pts = [(a * 3.15, 164 - z * 0.33) for a, z in seq.items()]
        b += f'<polyline stroke="#D68B0C" stroke-width="2" fill="none" stroke-linecap="round" points="{" ".join(f"{u:.1f},{v:.1f}" for u, v in pts)}"/>'
    bars = raw.groupby((raw.time / 9).round()).pitch.std().dropna()
    for a, z in bars.items():
        b += f'<path stroke="#E9A324" stroke-linecap="round" stroke-width="1.6" d="M{a * 2.8:.1f} {90 - z * 0.60:.1f}v{1.2 * z:.1f}"/>'
    svg("pitch", 260, 180, b)


scatter()
