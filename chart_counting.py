"""Draws assets/counting.png (and a dark-mode version) from the results counting.py saves.

  python counting.py 40000000   # writes out/counting.json
  python chart_counting.py      # writes assets/counting.svg, assets/counting.png, assets/counting-dark.png

Same look as chart_blackjack.py: plain SVG from the numbers, Playwright for the PNGs.
"""
import json
import pathlib

from chart_blackjack import THEMES

W = 400
LEFT, RIGHT = 44, 388                  # plot area in CSS px
TOP, PLOT_H = 92, 210                  # top of the plot and its height
YMIN, YMAX = -5.0, 4.0                 # player edge in %
BAR = 16


def y(v):
    return TOP + (YMAX - v) / (YMAX - YMIN) * PLOT_H


def minus(s):
    return s.replace("-", "−")


def bar_path(cx, v, r=4):
    """Bar from the zero line to v: rounded at the data end, square at zero."""
    x0, x1, y0, y1 = cx - BAR / 2, cx + BAR / 2, y(0), y(v)
    r = min(r, abs(y1 - y0) / 2, BAR / 2)
    if v >= 0:
        return (f"M{x0:.2f},{y0:.2f} V{y1 + r:.2f} A{r},{r} 0 0 1 {x0 + r:.2f},{y1:.2f} "
                f"H{x1 - r:.2f} A{r},{r} 0 0 1 {x1:.2f},{y1 + r:.2f} V{y0:.2f} Z")
    return (f"M{x0:.2f},{y0:.2f} V{y1 - r:.2f} A{r},{r} 0 0 0 {x0 + r:.2f},{y1:.2f} "
            f"H{x1 - r:.2f} A{r},{r} 0 0 0 {x1:.2f},{y1 - r:.2f} V{y0:.2f} Z")


def svg(data, t):
    rows = data["buckets"]
    step = (RIGHT - LEFT) / len(rows)
    bottom = TOP + PLOT_H
    H = bottom + 92
    n = data["rounds"]
    slope = data["fit"]["slope"]
    font = "font-family=\"'Segoe UI', system-ui, -apple-system, sans-serif\""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {font}>',
           f'<rect width="{W}" height="{H}" fill="{t["surface"]}"/>',
           f'<text x="16" y="24" font-size="15" font-weight="600" fill="{t["ink"]}">Blackjack: player edge by Hi-Lo true count</text>',
           f'<text x="16" y="43" font-size="11.5" fill="{t["ink2"]}">{n / 1e6:g} million rounds from a 6-deck shoe, full basic strategy.</text>',
           f'<text x="16" y="59" font-size="11.5" fill="{t["ink2"]}">Each +1 of true count adds about {slope:.2f}% for the player.</text>']
    for v in (-4, -2, 2, 4):
        if YMIN <= v <= YMAX:
            out.append(f'<line x1="{LEFT}" x2="{RIGHT}" y1="{y(v):.2f}" y2="{y(v):.2f}" stroke="{t["grid"]}" stroke-width="1"/>')
    for v in (-4, -2, 0, 2, 4):
        if YMIN <= v <= YMAX:
            lab = "0" if v == 0 else minus(f"{v:+d}%")
            out.append(f'<text x="{LEFT - 6}" y="{y(v) + 4:.2f}" font-size="11" text-anchor="end" fill="{t["ink2"]}">{lab}</text>')
    for i, r in enumerate(rows):
        cx = LEFT + step * (i + 0.5)
        m, e = r["edge"], r["ci95"]
        out.append(f'<path d="{bar_path(cx, m)}" fill="{t["series"]}"><title>true count {r["tc"]:+d}: '
                   f'{minus(f"{m:+.2f}")}% (± {e:.2f}%), {r["share"]:.1%} of rounds</title></path>')
        lo, hi = y(m - e), y(m + e)
        out += [f'<line x1="{cx:.2f}" x2="{cx:.2f}" y1="{lo:.2f}" y2="{hi:.2f}" stroke="{t["ink"]}" stroke-width="1.5"/>',
                f'<line x1="{cx - 3:.2f}" x2="{cx + 3:.2f}" y1="{lo:.2f}" y2="{lo:.2f}" stroke="{t["ink"]}" stroke-width="1.5"/>',
                f'<line x1="{cx - 3:.2f}" x2="{cx + 3:.2f}" y1="{hi:.2f}" y2="{hi:.2f}" stroke="{t["ink"]}" stroke-width="1.5"/>']
        lab = f"{r['tc']:+d}" if r["tc"] else "0"
        if r["tc"] == rows[0]["tc"]:
            lab = f"≤{r['tc']}"
        elif r["tc"] == rows[-1]["tc"]:
            lab = f"≥+{r['tc']}"
        out.append(f'<text x="{cx:.2f}" y="{bottom + 16}" font-size="11" text-anchor="middle" fill="{t["ink"]}">{minus(lab)}</text>')
        out.append(f'<text x="{cx:.2f}" y="{bottom + 31}" font-size="9.5" text-anchor="middle" fill="{t["ink2"]}">{r["share"] * 100:.0f}%</text>')
    # value labels only at the two ends
    for r, i in ((rows[0], 0), (rows[-1], len(rows) - 1)):
        cx = LEFT + step * (i + 0.5)
        m, e = r["edge"], r["ci95"]
        ty = y(m - e) + 14 if m < 0 else y(m + e) - 6
        out.append(f'<text x="{cx:.2f}" y="{ty:.2f}" font-size="11.5" font-weight="600" text-anchor="middle" fill="{t["ink"]}">{minus(f"{m:+.1f}%")}</text>')
    out.append(f'<line x1="{LEFT}" x2="{RIGHT}" y1="{y(0):.2f}" y2="{y(0):.2f}" stroke="{t["base"]}" stroke-width="1"/>')
    out += [f'<text x="{LEFT - 6}" y="{bottom + 16}" font-size="10" text-anchor="end" fill="{t["ink2"]}">count</text>',
            f'<text x="{LEFT - 6}" y="{bottom + 31}" font-size="9.5" text-anchor="end" fill="{t["ink2"]}">rounds</text>',
            f'<text x="16" y="{bottom + 56}" font-size="11" fill="{t["ink2"]}">Average return per hand at each true count, and how often that</text>',
            f'<text x="16" y="{bottom + 71}" font-size="11" fill="{t["ink2"]}">count comes up. Thin lines show the 95% range.</text>']
    out.append("</svg>")
    return "\n".join(out)


def main():
    data = json.loads(pathlib.Path("out/counting.json").read_text())
    img = pathlib.Path("assets"); img.mkdir(exist_ok=True)
    svgs = {mode: svg(data, t) for mode, t in THEMES.items()}
    (img / "counting.svg").write_text(svgs["light"], encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for mode, s in svgs.items():
            page = b.new_page(viewport={"width": W, "height": 400}, device_scale_factor=3)
            page.set_content(f"<!doctype html><meta charset='utf-8'><style>body{{margin:0}}svg{{display:block}}</style>{s}")
            name = "counting.png" if mode == "light" else "counting-dark.png"
            page.locator("svg").screenshot(path=str(img / name))
            print("saved", img / name)
        b.close()


if __name__ == "__main__":
    main()
