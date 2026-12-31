import json
import math
import pathlib
import unittest

import numpy as np

import blackjack
import counting
import indexes
import penetration
import wonging
from bankroll import kelly_table


class Rules(unittest.TestCase):
    def test_blackjack_rules(self):
        blackjack.self_test()

    def test_counting_shoe(self):
        counting.self_test()

    def test_index_plays(self):
        indexes.self_test()

    def test_penetration(self):
        penetration.self_test()

    def test_back_counter_only_plays_hot_rounds(self):
        tcs = np.array([-2.5, 0.4, 1.2, 3.7])
        res = np.array([-1.0, -1.0, 1.0, 1.0])
        r = penetration.score(tcs, res)
        self.assertEqual(r["wong"]["share_played"], 0.5)
        self.assertAlmostEqual(r["wong"]["per_unit_bet_pct"], 100.0)   # won both rounds it played

    def test_wonging_totals(self):
        wonging.self_test()

    def test_wonging_matches_round_by_round(self):
        # scoring from the totals by count has to give the same answer as scoring each round
        tcs = np.array([-7.2, -0.5, 0.3, 1.9, 2.4, 9.1])
        res = np.array([-1.0, 1.5, -1.0, 2.0, -0.5, 1.0])
        g = np.clip(np.floor(tcs), wonging.LO, wonging.HI).astype(int) - wonging.LO
        k = len(wonging.COUNTS)
        cnt = np.bincount(g, minlength=k).astype(float)
        tot = np.bincount(g, res, minlength=k)
        sq = np.bincount(g, res ** 2, minlength=k)
        units = np.clip(np.floor(tcs), 1, 8)
        for entry in (None, 0, 2):
            play = np.ones(6, bool) if entry is None else np.floor(tcs) >= entry
            won = np.where(play, units * res, 0.0)
            s = wonging.score(cnt, tot, sq, entry)
            self.assertAlmostEqual(s["per_100_dealt"], won.mean() * 100)
            self.assertAlmostEqual(s["sd_per_round_dealt"], won.std())
            self.assertAlmostEqual(s["share_played"], play.mean())

    def test_insurance_only_when_asked(self):
        class Fixed:
            def __init__(self, cards): self.cards = list(cards)
            def draw(self): return self.cards.pop(0)
        # dealer shows an ace and has blackjack: without insurance the hand just loses
        self.assertEqual(blackjack.play_round(blackjack.full_basic, Fixed([10, 7, 11, 10])), -1.0)
        self.assertEqual(blackjack.play_round(blackjack.full_basic, Fixed([10, 7, 11, 10]),
                                              insure=lambda: False), -1.0)


class Bankroll(unittest.TestCase):
    def test_kelly_is_edge_over_variance(self):
        tcs = np.array([3.2, 3.5, -1.2, -1.6])
        res = np.array([1.0, -1.0, 1.0, -1.0])            # variance 1 in each bucket
        edges = {b: 0.0 for b in range(counting.TC_MIN, counting.TC_MAX + 1)}
        edges[3], edges[-2] = 1.5, -1.0
        rows = {r["tc"]: r for r in kelly_table(tcs, res, edges)}
        self.assertEqual(set(rows), {-2, 3})
        self.assertAlmostEqual(rows[3]["kelly_pct"], 1.5)
        self.assertAlmostEqual(rows[3]["half_kelly_pct"], 0.75)
        self.assertEqual(rows[-2]["kelly_pct"], 0.0)     # no bet without an edge

    def test_constant_returns_cannot_size_a_positive_bet(self):
        with self.assertRaisesRegex(ValueError, "count 3"):
            kelly_table(np.array([3.2, 3.5]), np.ones(2), {3: 1.5})


class SavedRuin(unittest.TestCase):
    def test_saved_formula_matches_the_page_curve(self):
        data = pathlib.Path(__file__).resolve().parents[1] / "docs" / "data"
        spread = json.loads((data / "counting.json").read_text())["spreads"]["1-8"]
        for row in json.loads((data / "bankroll.json").read_text())["ruin"]:
            curve = math.exp(-2 * spread["per_round"] * row["bankroll"] / spread["sd_per_round"] ** 2)
            self.assertAlmostEqual(row["formula_forever"], curve, places=9)


class Simulation(unittest.TestCase):
    def test_short_index_run_is_paired(self):
        tcs, basic, index = indexes.run((3000, 1))
        self.assertEqual(len(tcs), 3000)
        # both versions see the same cards, so most rounds end the same way
        self.assertGreater(np.mean(basic == index), 0.9)


if __name__ == "__main__":
    unittest.main()
