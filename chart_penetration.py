"""Draws assets/penetration.png (and a dark-mode version) from the results penetration.py saves.

  python penetration.py 40000000   # writes out/penetration.json
  python chart_penetration.py      # writes assets/penetration.svg, assets/penetration.png, assets/penetration-dark.png

Same look as chart_counting.py: plain SVG from the numbers, Playwright for the PNGs.
"""
import json
import pathlib

from chart_blackjack import THEMES
from chart_counting import minus

W = 400
LEFT, RIGHT = 44, 388
TOP, PLOT_H = 108, 210
YMIN, YMAX = -0.45, 2.3                 # % of money bet
BAR, GAP = 22, 4
GOLD = {"light": "#a7802f", "dark": "#c49a45"}


def y(v):
    return TOP + (YMAX - v) / (YMAX - YMIN) * PLOT_H


def bar_path(x0, v, r=4):
    """Bar from the zero line to v, BAR wide starting at x0, rounded at the data end."""
    x1, y0, y1 = x0 + BAR, y(0), y(v)
    r = min(r, abs(y1 - y0) / 2, BAR / 2)
    if v >= 0:
        return (f"M{x0:.2f},{y0:.2f} V{y1 + r:.2f} A{r},{r} 0 0 1 {x0 + r:.2f},{y1:.2f} "
                f"H{x1 - r:.2f} A{r},{r} 0 0 1 {x1:.2f},{y1 + r:.2f} V{y0:.2f} Z")
    return (f"M{x0:.2f},{y0:.2f} V{y1 - r:.2f} A{r},{r} 0 0 0 {x0 + r:.2f},{y1:.2f} "
            f"H{x1 - r:.2f} A{r},{r} 0 0 0 {x1:.2f},{y1 - r:.2f} V{y0:.2f} Z")


def pct_of_bet(s):
    """Edge as % of money bet and its 95% range (the round's range scaled by the average bet)."""
    return s["per_unit_bet_pct"], s["per_round_ci95"] / s["avg_bet"] * 100


def svg(data, mode):
    t = THEMES[mode]
    gold = GOLD[mode]
    rows = data["depths"]
    step = (RIGHT - LEFT) / len(rows)
    bottom = TOP + PLOT_H
    H = bottom + 96
    n = rows[0]["rounds"]
    font = "font-family=\"'Segoe UI', system-ui, -apple-system, sans-serif\""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {font}>',
           f'<rect width="{W}" height="{H}" fill="{t["surface"]}"/>',
           f'<text x="16" y="24" font-size="15" font-weight="600" fill="{t["ink"]}">Card counting when the casino shuffles early</text>',
           f'<text x="16" y="43" font-size="11.5" fill="{t["ink2"]}">Hi-Lo with a 1 to 8 bet spread, 6-deck shoe, {n / 1e6:.0f} million rounds</text>',
           f'<text x="16" y="59" font-size="11.5" fill="{t["ink2"]}">at each depth. Return as a share of the money bet.</text>',
           f'<rect x="16" y="72" width="10" height="10" rx="2" fill="{t["series"]}"/>',
           f'<text x="31" y="81" font-size="11" fill="{t["ink"]}">plays every round</text>',
           f'<rect x="140" y="72" width="10" height="10" rx="2" fill="{gold}"/>',
           f'<text x="155" y="81" font-size="11" fill="{t["ink"]}">only sits in at true count +1 or more</text>']
    for v in (0.5, 1.0, 1.5, 2.0):
        out.append(f'<line x1="{LEFT}" x2="{RIGHT}" y1="{y(v):.2f}" y2="{y(v):.2f}" stroke="{t["grid"]}" stroke-width="1"/>')
    for v in (0, 1, 2):
        lab = "0" if v == 0 else f"+{v}%"
        out.append(f'<text x="{LEFT - 6}" y="{y(v) + 4:.2f}" font-size="11" text-anchor="end" fill="{t["ink2"]}">{lab}</text>')
    for i, r in enumerate(rows):
        cx = LEFT + step * (i + 0.5)
        for j, (key, colour, who) in enumerate((("spread", t["series"], "every round"),
                                                ("wong", gold, "true count +1 or more"))):
            m, e = pct_of_bet(r[key])
            x0 = cx - BAR - GAP / 2 if j == 0 else cx + GAP / 2
            bx = x0 + BAR / 2
            out.append(f'<path d="{bar_path(x0, m)}" fill="{colour}"><title>{r["dealt"]:.0%} dealt, {who}: '
                       f'{minus(f"{m:+.2f}")}% (± {e:.2f}%)</title></path>')
            lo, hi = y(m - e), y(m + e)
            out += [f'<line x1="{bx:.2f}" x2="{bx:.2f}" y1="{lo:.2f}" y2="{hi:.2f}" stroke="{t["ink"]}" stroke-width="1.5"/>',
                    f'<line x1="{bx - 3:.2f}" x2="{bx + 3:.2f}" y1="{lo:.2f}" y2="{lo:.2f}" stroke="{t["ink"]}" stroke-width="1.5"/>',
                    f'<line x1="{bx - 3:.2f}" x2="{bx + 3:.2f}" y1="{hi:.2f}" y2="{hi:.2f}" stroke="{t["ink"]}" stroke-width="1.5"/>']
            ty = y(m + e) - 5 if m >= 0 else y(m - e) + 13
            out.append(f'<text x="{bx:.2f}" y="{ty:.2f}" font-size="10" font-weight="600" text-anchor="middle" '
                       f'fill="{t["ink"]}">{minus(f"{m:+.2f}")}</text>')
        out.append(f'<text x="{cx:.2f}" y="{bottom + 16}" font-size="11" text-anchor="middle" fill="{t["ink"]}">{r["decks_dealt"]:g} of 6</text>')
        out.append(f'<text x="{cx:.2f}" y="{bottom + 31}" font-size="9.5" text-anchor="middle" fill="{t["ink2"]}">{r["share_tc_plus4"] * 100:.1f}%</text>')
    out.append(f'<line x1="{LEFT}" x2="{RIGHT}" y1="{y(0):.2f}" y2="{y(0):.2f}" stroke="{t["base"]}" stroke-width="1"/>')
    out += [f'<text x="{LEFT - 6}" y="{bottom + 16}" font-size="10" text-anchor="end" fill="{t["ink2"]}">dealt</text>',
            f'<text x="{LEFT - 6}" y="{bottom + 31}" font-size="9.5" text-anchor="end" fill="{t["ink2"]}">TC +4</text>',
            f'<text x="16" y="{bottom + 56}" font-size="11" fill="{t["ink2"]}">Decks dealt before the shuffle, and how often the true count reaches</text>',
            f'<text x="16" y="{bottom + 71}" font-size="11" fill="{t["ink2"]}">+4 or more. Thin lines show the 95% range.</text>']
    out.append("</svg>")
    return "\n".join(out)


def main():
    data = json.loads(pathlib.Path("out/penetration.json").read_text())
    img = pathlib.Path("assets"); img.mkdir(exist_ok=True)
    svgs = {mode: svg(data, mode) for mode in THEMES}
    (img / "penetration.svg").write_text(svgs["light"], encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for mode, s in svgs.items():
            page = b.new_page(viewport={"width": W, "height": 500}, device_scale_factor=3)
            page.set_content(f"<!doctype html><meta charset='utf-8'><style>body{{margin:0}}svg{{display:block}}</style>{s}")
            name = "penetration.png" if mode == "light" else "penetration-dark.png"
            page.locator("svg").screenshot(path=str(img / name))
            print("saved", img / name)
        b.close()


if __name__ == "__main__":
    main()
