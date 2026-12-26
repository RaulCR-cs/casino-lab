import unittest

import numpy as np

import surveillance as s


def table_of(players=3, rounds=700, seed=5):
    tc, res, shoe_id = s.deal(players, rounds, seed)
    pos = np.array([[i - int(np.argmax(row == row[i])) for i in range(rounds)] for row in shoe_id])
    return tc, res, shoe_id, pos, s.count_moves(tc, pos)


def slow_score(bets, tc, shoe_id, pos, moves, last_shoe, table):
    """the same score as scores(), one round at a time"""
    near = np.ones_like(bets) if table else (bets > 0).astype(float)
    seen = [i for i in range(len(tc)) if shoe_id[i] <= last_shoe]
    avg = sum(bets[i] for i in seen) / sum(near[i] for i in seen)
    total = sum((bets[i] - avg * near[i]) * tc[i] for i in seen)
    var = 0.0
    for j in seen:
        rest = sum(bets[i] - avg * near[i] for i in seen if shoe_id[i] == shoe_id[j] and i >= j)
        var += moves[pos[j]] * rest * rest
    return total / var ** 0.5 if var > 1e-6 else 0.0


class Casino(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tc, cls.res, cls.shoe_id, cls.pos, cls.moves = table_of()

    def score(self, bets, table=True):
        return s.scores(bets, self.tc, self.shoe_id, self.pos, self.moves, table=table)

    def test_score_matches_a_round_by_round_loop(self):
        for bets in (s.ramp(self.tc), s.sit_at_plus_one(self.tc)):
            for table in (True, False):
                z = self.score(bets, table)
                for p in range(len(bets)):
                    for shoe in (s.MIN_SHOES - 1, int(self.shoe_id[p, -1]) - 1):
                        slow = slow_score(bets[p], self.tc[p], self.shoe_id[p], self.pos[p], self.moves, shoe, table)
                        self.assertAlmostEqual(z[p, shoe], slow, places=8)

    def test_a_flat_bettor_who_never_leaves_scores_nothing(self):
        z = self.score(np.ones_like(self.tc))
        judged = z > s.NEVER / 2
        self.assertTrue(judged.any())
        self.assertLess(np.abs(z[judged]).max(), 1e-6)

    def test_bets_that_ignore_the_cards_score_with_a_spread_near_one(self):
        tc, _, shoe_id, pos, moves = table_of(players=300, rounds=600, seed=21)
        bets = np.random.default_rng(3).integers(1, 9, tc.shape).astype(float)
        z = s.scores(bets, tc, shoe_id, pos, moves)[:, 9]
        self.assertAlmostEqual(float(z.std()), 1.0, delta=0.12)

    def test_nobody_is_judged_early_or_mid_shoe(self):
        z = self.score(s.ramp(self.tc))
        self.assertTrue((z[:, :s.MIN_SHOES - 1] == s.NEVER).all())
        for p in range(len(z)):
            self.assertTrue((z[p, int(self.shoe_id[p, -1]):] == s.NEVER).all())


class Players(unittest.TestCase):
    def test_streak_player_only_moves_the_way_the_last_hand_allows(self):
        tc, res, shoe_id = s.deal(2, 700, 8)
        bets = s.follow_the_streak(tc, res, shoe_id)
        inside = shoe_id[:, 1:] == shoe_id[:, :-1]
        step = bets[:, 1:] - bets[:, :-1]
        last = res[:, :-1]
        self.assertTrue((last[inside & (step > 0)] > 0).all())
        self.assertTrue((last[inside & (step < 0)] < 0).all())

    def test_doubling(self):
        res = np.array([[1.0, 1.0, 0.0, 1.0, 1.0, 1.0, -1.0, 1.0]])
        self.assertEqual(s.press(res, 1)[0].tolist(), [1, 2, 4, 4, 8, 8, 8, 1])
        self.assertEqual(s.press(res, -1)[0].tolist(), [1, 1, 1, 1, 1, 1, 1, 2])

    def test_caught_reports_the_first_shoe_over_the_line(self):
        ends = np.array([[40, 80, 120, 150], [50, 100, 150, 150]])
        z = np.array([[0.0, 4.0, 5.0, s.NEVER], [1.0, 2.0, s.NEVER, s.NEVER]])
        won = np.array([[1.0, 3.0, 6.0, 7.0], [-1.0, -2.0, -3.0, -3.0]])
        hit, when, money = s.caught(z, ends, won, 3.5, 150)
        self.assertEqual(hit.tolist(), [True, False])
        self.assertEqual(when.tolist(), [80, 150])
        self.assertEqual(money.tolist(), [3.0, -3.0])


if __name__ == "__main__":
    unittest.main()
