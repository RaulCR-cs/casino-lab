import pathlib
import unittest

PAGE = (pathlib.Path(__file__).parent.parent / "docs" / "index.html").read_text(encoding="utf-8")


class CoinTool(unittest.TestCase):
    def test_growth_is_shown_as_a_real_percentage(self):
        self.assertIn("Math.expm1(g)", PAGE)

    def test_the_axis_note_says_the_bankroll_is_the_log_part(self):
        self.assertNotIn("round (log scale)", PAGE)
        self.assertNotIn("start, log scale)", PAGE)


if __name__ == "__main__":
    unittest.main()
