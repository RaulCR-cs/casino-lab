import unittest

import numpy as np

import everything as ev


def made_up():
    """80 cold rounds losing 1 unit, 20 hot rounds winning 2"""
    h = np.zeros((2, ev.SIZE))
    h[0, ev.slot(-1)] = 80
    h[1, ev.slot(2)] = 20
    return h


class Everything(unittest.TestCase):
    def test_a_round_you_sit_out_counts_as_nothing(self):
        h = ev.dealt(made_up(), sit=True)
        self.assertEqual(h[ev.slot(0)], 80)
        self.assertEqual(h[ev.slot(2)], 20)
        self.assertEqual(h.sum(), 100)
        self.assertAlmostEqual(ev.stats(h)["per_100_dealt"], 40)

    def test_playing_every_round_keeps_the_cold_ones(self):
        self.assertAlmostEqual(ev.stats(ev.dealt(made_up(), sit=False))["per_100_dealt"], -40)

    def test_ruin_when_the_result_is_certain(self):
        lose, win = np.zeros(ev.SIZE), np.zeros(ev.SIZE)
        lose[ev.slot(-1)] = 1
        win[ev.slot(1)] = 1
        rng = np.random.default_rng(0)
        self.assertEqual(ev.ruin(lose, (100, 2000), rng, paths=10, rounds=1000), {100: 1.0, 2000: 0.0})
        self.assertEqual(ev.ruin(win, (100,), rng, paths=10, rounds=1000), {100: 0.0})

    def test_both_ways_of_playing_see_the_same_counts(self):
        out = ev.deal((3000, 5 / 6, 11))
        self.assertEqual(out.shape, (2, 2, ev.SIZE))
        self.assertEqual(out[0].sum(), 3000)
        self.assertEqual(out[1].sum(), 3000)
        self.assertEqual(out[0, 1].sum(), out[1, 1].sum())


if __name__ == "__main__":
    unittest.main()
