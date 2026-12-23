import unittest

import numpy as np

import hopping
import wonging

def two_counts():
    """80 rounds at count 0 losing 0.1 each, 20 rounds at count +2 winning 0.2 per unit"""
    k = len(wonging.COUNTS)
    cnt, tot, sq = np.zeros(k), np.zeros(k), np.zeros(k)
    i0, i2 = wonging.COUNTS.index(0), wonging.COUNTS.index(2)
    cnt[i0], tot[i0], sq[i0] = 80, -8, 80
    cnt[i2], tot[i2], sq[i2] = 20, 4, 20
    return cnt, tot, sq

class Hopping(unittest.TestCase):
    def test_one_table_changes_nothing(self):
        for got, want in zip(hopping.hop(*two_counts(), 1), two_counts()):
            np.testing.assert_allclose(got, want)

    def test_two_tables_take_the_higher_count(self):
        # both cold 0.8 * 0.8 of the time, so the counter gets a +2 table in 36 rounds of 100
        cnt, tot, sq = hopping.hop(*two_counts(), 2)
        i0, i2 = wonging.COUNTS.index(0), wonging.COUNTS.index(2)
        self.assertAlmostEqual(cnt[i0], 64)
        self.assertAlmostEqual(cnt[i2], 36)
        self.assertAlmostEqual(tot[i2] / cnt[i2], 0.2)     # a round at +2 is worth the same as before

    def test_walking_between_real_shoes_matches_the_odds(self):
        one, two = hopping.walk((40000, 0.75, 2, 7))
        hot = wonging.COUNTS.index(1)
        p = one[0][hot:].sum() / one[0].sum()
        self.assertEqual(two[0].sum(), 40000)
        self.assertAlmostEqual(two[0][hot:].sum() / 40000, 1 - (1 - p) ** 2, delta=0.02)

if __name__ == "__main__":
    unittest.main()
