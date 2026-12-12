"""Draws assets/blackjack.png (and a dark-mode version) from the results blackjack.py saves.

  python blackjack.py 3000000     # writes out/blackjack.json
  python chart_blackjack.py       # writes assets/blackjack.svg, assets/blackjack.png, assets/blackjack-dark.png

The chart is plain SVG built from the numbers; Playwright (pip install playwright,
then `playwright install chromium`) turns it into PNGs, 400px wide at 3x.
"""
import json
import pathlib

LABELS = {
    "full basic + surrender": "Full basic strategy with late surrender",
    "full basic, no surrender": "Full basic strategy",
    "simplified (Dec 10)": "Simplified (no splits or soft doubles)",
    "copy the dealer": "Copy the dealer (hit below 17)",
}

THEMES = {
    "light": dict(surface="#ffffff", ink="#191919", ink2="#666666", grid="#e7e7e7", base="#c2c2c2", series="#257de0"),
    "dark": dict(surface="#191919", ink="#efefef", ink2="#9c9c9c", grid="#303030", base="#474747", series="#338ced"),
}

W, LEFT, RIGHT = 400, 16, 372          # CSS px; the plot runs from LEFT to RIGHT, zero at RIGHT
XMIN = -7.0                            # leaves room for the value label left of the longest bar
BAR, ROW = 18, 44                      # bar thickness and row pitch


def x(v):
    return RIGHT + (v / -XMIN) * (RIGHT - LEFT)


def fmt(v):
    return f"{v:.2f}%".replace("-", "−")


def bar_path(x_end, y, h, x0=RIGHT, r=4):
    """Bar growing left from the zero baseline: rounded at the data end, square at the baseline."""
    r = min(r, (x0 - x_end) / 2, h / 2)
    return (f"M{x0},{y} H{x_end + r:.2f} A{r},{r} 0 0 0 {x_end:.2f},{y + r} "
            f"V{y + h - r} A{r},{r} 0 0 0 {x_end + r:.2f},{y + h} H{x0} Z")


def svg(data, t):
    rows = data["results"]
    top = 86                                    # first row's label baseline area
    plot_bottom = top + ROW * len(rows) - 6
    H = plot_bottom + 58
    n = data["hands"]
    hands = f"{n / 1e6:g} million" if n >= 1_000_000 else f"{n:,}"
    font = "font-family=\"'Segoe UI', system-ui, -apple-system, sans-serif\""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {font}>',
           f'<rect width="{W}" height="{H}" fill="{t["surface"]}"/>',
           f'<text x="{LEFT}" y="24" font-size="15" font-weight="600" fill="{t["ink"]}">Blackjack: average return per hand</text>',
           f'<text x="{LEFT}" y="43" font-size="11.5" fill="{t["ink2"]}">{hands} hands per strategy with an infinite deck.</text>',
           f'<text x="{LEFT}" y="59" font-size="11.5" fill="{t["ink2"]}">The dealer stands on 17 and blackjack pays 3:2.</text>']
    # gridlines and ticks
    for v in (-6, -4, -2):
        out.append(f'<line x1="{x(v):.2f}" x2="{x(v):.2f}" y1="{top - 8}" y2="{plot_bottom}" stroke="{t["grid"]}" stroke-width="1"/>')
    for v in (-6, -4, -2, 0):
        lab = "0" if v == 0 else f"−{-v}%"
        out.append(f'<text x="{x(v):.2f}" y="{plot_bottom + 16}" font-size="11" text-anchor="middle" fill="{t["ink2"]}">{lab}</text>')
    out += [f'<text x="{LEFT}" y="{plot_bottom + 36}" font-size="11" fill="{t["ink2"]}">Share of the first bet won or lost on each hand.</text>',
            f'<text x="{LEFT}" y="{plot_bottom + 51}" font-size="11" fill="{t["ink2"]}">Below zero means the player loses. Thin lines show the 95% range.</text>']
    # rows
    for i, r in enumerate(rows):
        y0 = top + i * ROW
        by = y0 + 6
        cy = by + BAR / 2
        m, e = r["mean"], r["ci95"]
        out.append(f'<text x="{LEFT}" y="{y0}" font-size="12" fill="{t["ink"]}" stroke="{t["surface"]}" stroke-width="4" paint-order="stroke">{LABELS.get(r["name"], r["name"])}</text>')
        out.append(f'<path d="{bar_path(x(m), by, BAR)}" fill="{t["series"]}"/>')
        lo, hi = x(m - e), min(x(m + e), RIGHT)
        out += [f'<line x1="{lo:.2f}" x2="{hi:.2f}" y1="{cy}" y2="{cy}" stroke="{t["ink"]}" stroke-width="1.5"/>',
                f'<line x1="{lo:.2f}" x2="{lo:.2f}" y1="{cy - 4}" y2="{cy + 4}" stroke="{t["ink"]}" stroke-width="1.5"/>',
                f'<line x1="{hi:.2f}" x2="{hi:.2f}" y1="{cy - 4}" y2="{cy + 4}" stroke="{t["ink"]}" stroke-width="1.5"/>']
        out.append(f'<text x="{lo - 6:.2f}" y="{cy + 4}" font-size="12" font-weight="600" text-anchor="end" fill="{t["ink"]}">{fmt(m)}</text>')
    out.append(f'<line x1="{RIGHT}" x2="{RIGHT}" y1="{top - 8}" y2="{plot_bottom}" stroke="{t["base"]}" stroke-width="1"/>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    data = json.loads(pathlib.Path("out/blackjack.json").read_text())
    img = pathlib.Path("assets"); img.mkdir(exist_ok=True)
    svgs = {mode: svg(data, t) for mode, t in THEMES.items()}
    (img / "blackjack.svg").write_text(svgs["light"], encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for mode, s in svgs.items():
            page = b.new_page(viewport={"width": W, "height": 300}, device_scale_factor=3)
            page.set_content(f"<!doctype html><meta charset='utf-8'><style>body{{margin:0}}svg{{display:block}}</style>{s}")
            name = "blackjack.png" if mode == "light" else "blackjack-dark.png"
            page.locator("svg").screenshot(path=str(img / name))
            print("saved", img / name)
        b.close()


if __name__ == "__main__":
    main()
