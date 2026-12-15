"""Draws assets/wonging.png (and a dark-mode version) from the results wonging.py saves.

  python wonging.py 40000000   # writes out/wonging.json
  python chart_wonging.py      # writes assets/wonging.svg, assets/wonging.png, assets/wonging-dark.png

Same look as the other charts: plain SVG from the numbers, Playwright for the PNGs.
"""
import json
import math
import pathlib

from chart_blackjack import THEMES
from chart_counting import minus

W = 400
LEFT, RIGHT = 44, 336
TOP, PLOT_H = 80, 220
GOLD = {"light": "#a7802f", "dark": "#c49a45"}
# one blue per depth, pale for the shallowest shoe and dark for the deepest
RAMP = {"light": ["#a9cbf3", "#6aa3e8", "#257de0", "#0d4a94"],
        "dark": ["#24507f", "#2f71bd", "#4f9ef0", "#a6cff8"]}
LABELS = ["always", "0", "+1", "+2", "+3", "+4"]


def scale(rows):
    vals = [e["per_100_dealt"] for r in rows for e in r["entries"]]
    lo = min(-0.25, min(vals) - 0.05)
    hi = math.ceil((max(vals) + 0.05) * 2) / 2     # top of the axis on a labelled half unit
    return lo, hi


def svg(data, mode):
    t = THEMES[mode]
    gold, ramp = GOLD[mode], RAMP[mode]
    rows = data["depths"]
    lo, hi = scale(rows)
    y = lambda v: TOP + (hi - v) / (hi - lo) * PLOT_H
    step = (RIGHT - LEFT) / (len(LABELS) - 1)
    x = lambda i: LEFT + i * step
    bottom = TOP + PLOT_H
    H = bottom + 92
    n = rows[0]["rounds"]
    font = "font-family=\"'Segoe UI', system-ui, -apple-system, sans-serif\""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {font}>',
           f'<rect width="{W}" height="{H}" fill="{t["surface"]}"/>',
           f'<text x="16" y="24" font-size="15" font-weight="600" fill="{t["ink"]}">When should a card counter sit down?</text>',
           f'<text x="16" y="43" font-size="11.5" fill="{t["ink2"]}">Units won per 100 rounds dealt, counting the rounds a back-counter</text>',
           f'<text x="16" y="59" font-size="11.5" fill="{t["ink2"]}">only watches. Hi-Lo, 1 to 8 spread, {round(n / 1e6, 1):g} million rounds per shoe depth.</text>']
    v = 0.0
    ticks = []
    while v <= hi:
        ticks.append(v); v += 0.25
    v = -0.25
    while v >= lo:
        ticks.append(v); v -= 0.25
    for v in ticks:
        out.append(f'<line x1="{LEFT}" x2="{RIGHT}" y1="{y(v):.2f}" y2="{y(v):.2f}" '
                   f'stroke="{t["base"] if v == 0 else t["grid"]}" stroke-width="1"/>')
        if abs(v * 2 - round(v * 2)) < 1e-9:
            lab = "0" if v == 0 else minus(f"{v:+.1f}")
            out.append(f'<text x="{LEFT - 6}" y="{y(v) + 4:.2f}" font-size="11" text-anchor="end" fill="{t["ink2"]}">{lab}</text>')
    for i, lab in enumerate(LABELS):
        out.append(f'<text x="{x(i):.2f}" y="{bottom + 16}" font-size="11" text-anchor="middle" fill="{t["ink"]}">{lab}</text>')
    for r, colour in zip(rows, ramp):
        vals = [e["per_100_dealt"] for e in r["entries"]]
        pts = " ".join(f"{x(i):.2f},{y(v):.2f}" for i, v in enumerate(vals))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="2" stroke-linejoin="round"/>')
        best = max(range(len(vals)), key=lambda i: vals[i])
        for i, (v, e) in enumerate(zip(vals, r["entries"])):
            fill = gold if i == best else colour
            rad = 4.5 if i == best else 3
            out.append(f'<circle cx="{x(i):.2f}" cy="{y(v):.2f}" r="{rad}" fill="{fill}" stroke="{t["surface"]}" stroke-width="1.5">'
                       f'<title>{r["decks_dealt"]:g} decks, sit down at {LABELS[i]}: {minus(f"{v:+.3f}")} '
                       f'(± {e["per_100_dealt_ci95"]:.3f}) units per 100 rounds dealt</title></circle>')
        out.append(f'<text x="{RIGHT + 8}" y="{y(vals[-1]) + 4:.2f}" font-size="11" fill="{t["ink"]}">{r["decks_dealt"]:g} decks</text>')
    out += [f'<text x="{(LEFT + RIGHT) / 2:.2f}" y="{bottom + 34}" font-size="11" text-anchor="middle" fill="{t["ink2"]}">true count to sit down at</text>',
            f'<circle cx="21" cy="{bottom + 57}" r="4.5" fill="{gold}"/>',
            f'<text x="31" y="{bottom + 61}" font-size="11" fill="{t["ink2"]}">best choice for each depth (decks dealt out of 6 before</text>',
            f'<text x="31" y="{bottom + 76}" font-size="11" fill="{t["ink2"]}">the shuffle). The 95% range is about ± {max(e["per_100_dealt_ci95"] for r in rows for e in r["entries"]):.2f} units per point.</text>']
    out.append("</svg>")
    return "\n".join(out)


def main():
    data = json.loads(pathlib.Path("out/wonging.json").read_text())
    img = pathlib.Path("assets"); img.mkdir(exist_ok=True)
    svgs = {mode: svg(data, mode) for mode in THEMES}
    (img / "wonging.svg").write_text(svgs["light"], encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for mode, s in svgs.items():
            page = b.new_page(viewport={"width": W, "height": 500}, device_scale_factor=3)
            page.set_content(f"<!doctype html><meta charset='utf-8'><style>body{{margin:0}}svg{{display:block}}</style>{s}")
            name = "wonging.png" if mode == "light" else "wonging-dark.png"
            page.locator("svg").screenshot(path=str(img / name))
            print("saved", img / name)
        b.close()


if __name__ == "__main__":
    main()
