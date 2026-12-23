"""draws assets/hopping.png (and a dark one) from results/hopping.json

  python hopping.py
  python chart_hopping.py
"""
import json
import math
import pathlib

from chart_blackjack import THEMES
from chart_wonging import GOLD, RAMP
from wonging import ENTRIES

W = 400
LEFT, RIGHT = 40, 326
TOP, PLOT_H = 80, 220
PLUS_ONE = ENTRIES.index(1)

def svg(data, mode):
    t, gold, ramp = THEMES[mode], GOLD[mode], RAMP[mode]
    value = lambda d, k: d["tables"][k]["entries"][PLUS_ONE]["per_100_dealt"]
    walked = data["walked"]["tables"]
    hi = math.ceil(max(max(value(d, 2) for d in data["depths"]),
                       max(w["per_100_dealt"] + w["per_100_dealt_ci95"] for w in walked)))
    y = lambda v: TOP + (hi - v) / hi * PLOT_H
    x = lambda k: LEFT + 20 + k * (RIGHT - LEFT - 40) / 2
    bottom = TOP + PLOT_H
    H = bottom + 76
    font = "font-family=\"'Segoe UI', system-ui, -apple-system, sans-serif\""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {font}>',
           f'<rect width="{W}" height="{H}" fill="{t["surface"]}"/>',
           f'<text x="16" y="24" font-size="15" font-weight="600" fill="{t["ink"]}">Does watching more tables pay?</text>',
           f'<text x="16" y="43" font-size="11.5" fill="{t["ink2"]}">Units won per 100 rounds, for a card counter who walks to the</text>',
           f'<text x="16" y="59" font-size="11.5" fill="{t["ink2"]}">highest count and sits down at +1. Hi-Lo, 1 to 8 spread.</text>']
    for v in range(hi + 1):
        out.append(f'<line x1="{LEFT}" x2="{RIGHT}" y1="{y(v):.2f}" y2="{y(v):.2f}" '
                   f'stroke="{t["base"] if v == 0 else t["grid"]}" stroke-width="1"/>')
        out.append(f'<text x="{LEFT - 6}" y="{y(v) + 4:.2f}" font-size="11" text-anchor="end" fill="{t["ink2"]}">{v}</text>')
    for k, lab in enumerate(["1 table", "2 tables", "3 tables"]):
        out.append(f'<text x="{x(k):.2f}" y="{bottom + 17}" font-size="11" text-anchor="middle" fill="{t["ink"]}">{lab}</text>')
    for d, colour in zip(data["depths"], ramp):
        pts = " ".join(f"{x(k):.2f},{y(value(d, k)):.2f}" for k in range(3))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="2" stroke-linejoin="round"/>')
        for k in range(3):
            out.append(f'<circle cx="{x(k):.2f}" cy="{y(value(d, k)):.2f}" r="3.5" fill="{colour}" stroke="{t["surface"]}" stroke-width="1.5">'
                       f'<title>{d["decks_dealt"]:g} decks, {k + 1} tables: {value(d, k):.2f}</title></circle>')
        out.append(f'<text x="{RIGHT + 6}" y="{y(value(d, 2)) + 4:.2f}" font-size="11" fill="{t["ink"]}">{d["decks_dealt"]:g} decks</text>')
    for k, w in enumerate(walked):     # the check, drawn a little to the side so it doesn't hide the dot
        cx, v, ci = x(k) + 9, w["per_100_dealt"], w["per_100_dealt_ci95"]
        out.append(f'<line x1="{cx:.2f}" x2="{cx:.2f}" y1="{y(v + ci):.2f}" y2="{y(v - ci):.2f}" stroke="{gold}" stroke-width="1.5"/>')
        out.append(f'<circle cx="{cx:.2f}" cy="{y(v):.2f}" r="3.5" fill="{t["surface"]}" stroke="{gold}" stroke-width="1.5">'
                   f'<title>walked between real shoes, 4.5 decks, {k + 1} tables: {v:.2f} (± {ci:.2f})</title></circle>')
    out += [f'<circle cx="21" cy="{bottom + 39}" r="3.5" fill="{t["surface"]}" stroke="{gold}" stroke-width="1.5"/>',
            f'<text x="31" y="{bottom + 43}" font-size="11" fill="{t["ink2"]}">check at 4.5 decks: 2 million rounds walking between</text>',
            f'<text x="31" y="{bottom + 58}" font-size="11" fill="{t["ink2"]}">shoes dealt card by card, with its 95% range</text>',
            "</svg>"]
    return "\n".join(out)

def main():
    data = json.loads(pathlib.Path("results/hopping.json").read_text())
    img = pathlib.Path("assets")
    svgs = {mode: svg(data, mode) for mode in THEMES}
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for mode, s in svgs.items():
            page = b.new_page(viewport={"width": W, "height": 500}, device_scale_factor=3)
            page.set_content(f"<!doctype html><meta charset='utf-8'><style>body{{margin:0}}svg{{display:block}}</style>{s}")
            name = "hopping.png" if mode == "light" else "hopping-dark.png"
            page.locator("svg").screenshot(path=str(img / name))
            print("saved", img / name)
        b.close()

if __name__ == "__main__":
    main()
