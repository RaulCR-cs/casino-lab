import json
import pathlib
import re
import shutil
import subprocess
import unittest

DOCS = pathlib.Path(__file__).parent.parent / "docs"
PAGE = (DOCS / "index.html").read_text(encoding="utf-8")


class CoinTool(unittest.TestCase):
    def test_growth_is_shown_as_a_real_percentage(self):
        self.assertIn("Math.expm1(g)", PAGE)

    def test_the_axis_note_says_the_bankroll_is_the_log_part(self):
        self.assertNotIn("round (log scale)", PAGE)
        self.assertNotIn("start, log scale)", PAGE)


class CasinoTool(unittest.TestCase):
    def test_every_button_has_sample_players_to_show(self):
        data = json.loads((DOCS / "data" / "surveillance.json").read_text())
        buttons = re.findall(r'\["(\w+)", "[^"]+"\]', PAGE.split("function casinoTool")[1].split("const row")[0])
        self.assertEqual(len(buttons), 5)
        for key in buttons:
            self.assertTrue(data["samples"][key], key)


# runs the page's coin chart with a stand-in for the page, and hands back what it drew
STUB = """
const drawn = [], nodes = {"#p": {value: P}, "#f": {value: F}};
const $ = s => nodes[s] || (nodes[s] = {});
const el = (tag, attrs, parent, text) => drawn.push({tag, attrs, text});
const fit = () => 700, C = n => n, redraw = [];
"""


@unittest.skipUnless(shutil.which("node"), "needs node to run the page's javascript")
class CoinChart(unittest.TestCase):
    TOP, BOTTOM = 10, 290 - 44

    def draw(self, p, f):
        code = [re.search(r"^const minus = .*$", PAGE, re.M).group(),
                re.search(r"^function coinTool\(.*?^}$", PAGE, re.M | re.S).group()]
        js = "\n".join([f"const P = '{p}', F = '{f}';", STUB, *code, "coinTool(); console.log(JSON.stringify(drawn))"])
        out = subprocess.run(["node", "-e", js], capture_output=True, text=True, encoding="utf-8", check=True).stdout
        drawn = json.loads(out)
        paths = [[float(point.split(",")[1]) for point in re.split("[ML]", d["attrs"]["d"])[1:]]
                 for d in drawn if d["tag"] == "path"]
        labels = [(d["attrs"]["y"], d["text"]) for d in drawn if d["tag"] == "text" and d["attrs"]["x"] == 56]
        return paths, labels

    def check(self, p, f):
        paths, labels = self.draw(p, f)
        self.assertEqual(len(paths), 101)
        ys = [y for path in paths for y in path]
        self.assertGreaterEqual(min(ys), self.TOP)
        self.assertLessEqual(max(ys), self.BOTTOM)
        for edge in (self.TOP, self.BOTTOM):     # only the most extreme player may touch an edge
            self.assertLessEqual(sum(abs(path[-1] - edge) < 0.05 for path in paths[:-1]), 2, edge)
        self.assertTrue(3 <= len(labels) <= 8, labels)
        self.assertIn("1x", [text for _, text in labels])
        heights = sorted(y for y, _ in labels)
        self.assertGreaterEqual(min(b - a for a, b in zip(heights, heights[1:])), 14)

    def test_big_winners_stay_on_the_chart(self):
        self.check(60, 20)

    def test_big_losers_stay_on_the_chart(self):
        self.check(50, 40)

    def test_small_bets_and_the_opening_settings(self):
        self.check(55, 1)
        self.check(55, 10)


if __name__ == "__main__":
    unittest.main()
