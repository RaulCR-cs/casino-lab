"""draws assets/surveillance.png (and a dark one) from results/surveillance.json

  python surveillance.py
  python chart_surveillance.py
"""
import json
import pathlib

from chart_blackjack import THEMES
from chart_wonging import GOLD

W = 400
LEFT, RIGHT = 34, 388
TOP, PLOT_H = 80, 250
LOW, HIGH = -4, 9


def svg(data, mode):
    t, gold = THEMES[mode], GOLD[mode]
    tr, line = data["trace"], data["lines"]["table"]
    rows = {r["key"]: r for r in data["styles"]}
    last = tr["rounds"][-1]
    x = lambda v: LEFT + v / last * (RIGHT - LEFT)
    y = lambda v: TOP + (HIGH - v) / (HIGH - LOW) * PLOT_H
    pts = lambda vals: " ".join(f"{x(r):.1f},{y(v):.1f}" for r, v in zip(tr["rounds"], vals))
    bottom = TOP + PLOT_H
    H = bottom + 130
    font = "font-family=\"'Segoe UI', system-ui, -apple-system, sans-serif\""

    def text(x_, y_, words, size=11, fill=None, anchor="start", weight=400):
        return (f'<text x="{x_:.1f}" y="{y_:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
                f'fill="{fill or t["ink2"]}">{words}</text>')

    def curve(vals, colour, dash=""):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        return (f'<polyline points="{pts(vals)}" fill="none" stroke="{colour}" stroke-width="2" '
                f'stroke-linejoin="round" stroke-linecap="round"{extra}/>')

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" {font}>',
           f'<rect width="{W}" height="{H}" fill="{t["surface"]}"/>',
           text(16, 24, "Can the casino spot a card counter?", 15, t["ink"], weight=600),
           text(16, 43, f"Casino's score for the middle player of {data['players']:,}. The score grows", 11.5),
           text(16, 59, "when more money is out at high counts. Over the line is flagged.", 11.5)]
    for v in range(LOW, HIGH + 1, 2):
        out.append(f'<line x1="{LEFT}" x2="{RIGHT}" y1="{y(v):.1f}" y2="{y(v):.1f}" '
                   f'stroke="{t["base"] if v == 0 else t["grid"]}" stroke-width="1"/>')
        out.append(text(LEFT - 6, y(v) + 4, v, anchor="end"))
    for r in range(0, last + 1, 500):
        out.append(text(x(r), bottom + 16, f"{r:,}", anchor="middle" if r < last else "end"))
    out.append(text((LEFT + RIGHT) / 2, bottom + 32, "rounds watched", anchor="middle"))

    # where 98 in 100 ordinary gamblers are
    edge = [f"{x(r):.1f},{y(v):.1f}" for r, v in zip(tr["rounds"], tr["ordinary_high"])]
    edge += [f"{x(r):.1f},{y(v):.1f}" for r, v in zip(tr["rounds"][::-1], tr["ordinary_low"][::-1])]
    out.append(f'<polygon points="{" ".join(edge)}" fill="{t["base"]}" fill-opacity="0.55">'
               '<title>98 in 100 ordinary gamblers are in here</title></polygon>')
    out.append(text(x(1150), y(-1.55) + 4, "98 in 100 ordinary gamblers", fill=t["ink"], anchor="middle"))

    out.append(f'<line x1="{LEFT}" x2="{RIGHT}" y1="{y(line):.1f}" y2="{y(line):.1f}" stroke="{t["ink"]}" '
               'stroke-width="1" stroke-dasharray="6 3"/>')
    out.append(text(RIGHT, y(line) + 14, "alarm line", fill=t["ink"], anchor="end"))

    flat, spread = tr["middle"]["wong_flat table"], tr["middle"]["spread table"]
    out += [curve(spread, t["series"]), curve(flat, gold), curve(tr["middle"]["wong_flat bets"], gold, "2 4")]
    out.append(text(x(1450), y(8.3), "waits for +1, never changes bet", fill=t["ink"], anchor="end"))
    out.append(text(RIGHT, y(spread[-1]) + 31, "bets 1 to 8", fill=t["ink"], anchor="end"))
    out.append(text(x(1150), y(0) - 7, "that same player, bet sizes only", fill=t["ink"], anchor="middle"))

    def key(row, colour, words, dash=""):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        return [f'<line x1="16" x2="36" y1="{row - 4}" y2="{row - 4}" stroke="{colour}" stroke-width="2"{extra}/>',
                text(44, row, words)]

    out += key(bottom + 56, t["series"],
               f"bets 1 to 8 with the count: half flagged by round {rows['spread']['table']['median_rounds']:,.0f}")
    out += key(bottom + 73, gold,
               f"bets 1 unit at +1 or more: half flagged by round {rows['wong_flat']['table']['median_rounds']:,.0f}")
    out += key(bottom + 90, gold, f"a camera that skips the rounds they sit out: "
               f"{rows['wong_flat']['bets']['flagged']:.0%} flagged", "2 4")
    out.append(text(16, bottom + 112, f"6 decks, 4.5 dealt. The line flags at most 1 ordinary gambler in "
                    f"{1 / data['false_alarms']:.0f}.", 10.5))
    out.append("</svg>")
    return "\n".join(out)


def main():
    data = json.loads(pathlib.Path("results/surveillance.json").read_text())
    img = pathlib.Path("assets")
    svgs = {mode: svg(data, mode) for mode in THEMES}
    (img / "surveillance.svg").write_text(svgs["light"], encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for mode, s in svgs.items():
            page = b.new_page(viewport={"width": W, "height": 500}, device_scale_factor=3)
            page.set_content(f"<!doctype html><meta charset='utf-8'><style>body{{margin:0}}svg{{display:block}}</style>{s}")
            name = "surveillance.png" if mode == "light" else "surveillance-dark.png"
            page.locator("svg").screenshot(path=str(img / name))
            print("saved", img / name)
        b.close()


if __name__ == "__main__":
    main()
