import json
import pathlib
import re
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


if __name__ == "__main__":
    unittest.main()
