"""Card counting: can the Hi-Lo count beat a real 6-deck shoe?

blackjack.py uses an infinite deck, where every card is a fresh draw and counting is
useless. A real shoe remembers what has been dealt. When lots of small cards are gone,
the rest is rich in 10s and aces, and that helps the player (more blackjacks paid 3:2,
better doubles, the dealer busts more).

Hi-Lo: +1 for 2 to 6, 0 for 7 to 9, -1 for 10s and aces. Running count divided by the
decks left is the true count. Rule of thumb from counting books: each +1 of true count
is worth about +0.5% to the player. This script checks that, then tests bet spreads.

Same rules as blackjack.py (S17, 3:2, DAS, split to 4, late surrender), full basic
strategy with surrender, no count-based changes to how hands are played.
Shoe: 6 decks, reshuffled once 75% has been dealt. One player at the table.

  python counting.py            # 2 million rounds, about 10 seconds
  python counting.py 20000000   # the run in THEORY.md (8 processes)
"""
import json
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

from blackjack import full_basic, play_round

DECK = [2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11] * 4
HI_LO = {2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 0, 8: 0, 9: 0, 10: -1, 11: -1}
DECKS, PENETRATION = 6, 0.75
TC_MIN, TC_MAX = -5, 6           # true counts past these are grouped into the end buckets


class CountingShoe:
    """A finite shoe that keeps the Hi-Lo running count of every card dealt."""
    def __init__(self, decks, penetration, seed):
        self.rng = np.random.default_rng(seed)
        self.cards = DECK * decks
        self.cut = int(len(self.cards) * penetration)
        self.shuffle()

    def shuffle(self):
        self.rng.shuffle(self.cards)
        self.i, self.running = 0, 0

    def draw(self):
        c = self.cards[self.i]   # a round never needs more than the 78 cards behind the cut
        self.i += 1
        self.running += HI_LO[c]
        return c

    def true_count(self):
        return self.running / ((len(self.cards) - self.i) / 52)


def run(args):
    """Plays n rounds; returns the true count before each round and the round's result."""
    n, seed = args
    shoe = CountingShoe(DECKS, PENETRATION, seed)
    tcs, results = np.empty(n), np.empty(n)
    for k in range(n):
        if shoe.i >= shoe.cut:
            shoe.shuffle()
        tcs[k] = shoe.true_count()
        results[k] = play_round(full_basic, shoe)
    return tcs, results


def self_test():
    shoe = CountingShoe(6, 0.75, 0)
    assert sum(HI_LO[c] for c in shoe.cards) == 0        # the count is balanced
    assert len(shoe.cards) == 312 and shoe.cut == 234
    for _ in range(52):
        shoe.draw()
    assert shoe.true_count() == shoe.running / 5         # 5 decks left
    # every card dealt from a full shoe brings the count back to 0
    shoe.shuffle()
    for _ in range(312):
        shoe.draw()
    assert shoe.running == 0
    print("counting checks passed")


def spread_stats(units, results):
    """units: bet in units for each round; results: result per unit bet."""
    won = units * results
    mean, sd = won.mean(), won.std()
    return {
        "avg_bet": units.mean(),
        "per_round": mean,
        "per_round_ci95": 1.96 * sd / len(won) ** 0.5,
        "per_unit_bet_pct": won.sum() / units.sum() * 100,
        "sd_per_round": sd,
        # rounds until the expected win is 1.645 standard deviations above zero,
        # so about 95% of players would be ahead
        "rounds_to_95pct_ahead": (1.645 * sd / mean) ** 2 if mean > 0 else None,
    }


if __name__ == "__main__":
    self_test()
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000_000
    workers = 8
    with Pool(workers) as pool:
        parts = pool.map(run, [(N // workers, 500 + w) for w in range(workers)])
    tcs = np.concatenate([p[0] for p in parts])
    res = np.concatenate([p[1] for p in parts])
    N = len(res)

    flat = res.mean() * 100
    flat_ci = 1.96 * res.std() / N ** 0.5 * 100
    print(f"\n{N:,} rounds, 6 decks, 75% dealt before shuffling")
    print(f"flat bet (1 unit every round): {flat:+.3f}% per round (+/- {flat_ci:.3f}%)")

    bucket = np.clip(np.floor(tcs), TC_MIN, TC_MAX).astype(int)
    rows = []
    print("\ntrue count  share of rounds  player edge")
    for b in range(TC_MIN, TC_MAX + 1):
        r = res[bucket == b]
        m, e = r.mean() * 100, 1.96 * r.std() / len(r) ** 0.5 * 100
        rows.append({"tc": b, "share": len(r) / N, "n": len(r), "edge": m, "ci95": e})
        print(f"  {b:+3d}{'+' if b == TC_MAX else '-' if b == TC_MIN else ' '}      {len(r) / N:7.2%}        {m:+6.2f}% (+/- {e:.2f}%)")

    # straight line through the inner buckets, weighted by how many rounds each has
    inner = [r for r in rows if TC_MIN < r["tc"] < TC_MAX]
    x = np.array([r["tc"] for r in inner]) + 0.5   # middle of each floor bucket
    y = np.array([r["edge"] for r in inner])
    w = np.array([1 / r["ci95"] ** 2 for r in inner])
    slope, intercept = np.polyfit(x, y, 1, w=np.sqrt(w))
    print(f"\nfit: edge = {intercept:+.2f}% + {slope:.2f}% per true count")
    print(f"     break-even true count about {-intercept / slope:+.1f}")

    # bet spreads: 1 unit at true count +1 or lower, then one more unit per count, up to a cap.
    # Bet size doesn't change which cards come out, so every spread is scored on the same rounds.
    spreads = {}
    tc_floor = np.floor(tcs)
    for cap in (1, 4, 8, 12):
        units = np.clip(tc_floor, 1, cap)
        s = spread_stats(units, res)
        spreads[f"1-{cap}"] = s
        r95 = s["rounds_to_95pct_ahead"]
        print(f"spread 1-{cap:<2d}: avg bet {s['avg_bet']:.2f} units, {s['per_round']:+.4f} units per round "
              f"(+/- {s['per_round_ci95']:.4f}), {s['per_unit_bet_pct']:+.2f}% of money bet"
              + (f", {r95:,.0f} rounds to be 95% sure of being ahead" if r95 else ""))

    out = pathlib.Path("out"); out.mkdir(exist_ok=True)
    (out / "counting.json").write_text(json.dumps({
        "rounds": N, "decks": DECKS, "penetration": PENETRATION,
        "flat": {"edge": flat, "ci95": flat_ci},
        "buckets": rows, "fit": {"slope": slope, "intercept": intercept},
        "spreads": spreads}, indent=1))
    print("saved out/counting.json")
