"""Penetration: how much does it hurt a counter when the casino shuffles early?

counting.py deals 75% of a 6-deck shoe before shuffling. The casino picks that number
(where the dealer puts the cut card), and it's the cheapest defence they have: big true
counts only show up late in the shoe, once enough cards are gone for the mix to be lopsided.

This plays the same counter (Hi-Lo, full basic strategy, 1 to 8 spread, no index plays)
at several cut card depths and compares what's left of the edge. It also scores a counter
who only sits down when the true count is +1 or higher (back-counting, or "wonging", after
Stanford Wong), since that's the usual answer to a shoe that's shuffled early.

  python penetration.py            # 2 million rounds per depth, about a minute
  python penetration.py 40000000   # the run in THEORY.md
"""
import json
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

from blackjack import full_basic, play_round
from counting import DECKS, CountingShoe, spread_stats

# share of the shoe dealt before the shuffle. Above about 85% a round with several splits
# could run past the end of the shoe, so the deepest setting is 5 decks out of 6.
DEPTHS = [0.50, 2 / 3, 0.75, 5 / 6]
CAP = 8                                # the 1 to 8 spread from counting.py


def run(args):
    """Plays n rounds at one cut card depth; returns the true count before each round and its result."""
    n, depth, seed = args
    shoe = CountingShoe(DECKS, depth, seed)
    tcs, results = np.empty(n), np.empty(n)
    for k in range(n):
        if shoe.i >= shoe.cut:
            shoe.shuffle()
        tcs[k] = shoe.true_count()
        results[k] = play_round(full_basic, shoe)
    return tcs, results


def score(tcs, res):
    """Everything the README and chart need for one depth."""
    tc = np.floor(tcs)
    units = np.clip(tc, 1, CAP)
    spread = spread_stats(units, res)
    hot = tc >= 1                          # rounds the back-counter plays
    wong = spread_stats(units[hot], res[hot])
    n = len(res)
    return {
        "rounds": n,
        "flat_pct": res.mean() * 100,
        "flat_ci95": 1.96 * res.std() / n ** 0.5 * 100,
        "share_tc_plus1": hot.mean(),
        "share_tc_plus4": (tc >= 4).mean(),
        "spread": spread,
        "wong": {**wong, "share_played": hot.mean()},
    }


def self_test():
    for d in DEPTHS:
        shoe = CountingShoe(DECKS, d, 0)
        # at least 52 cards stay behind the cut, more than any one round can use
        assert len(shoe.cards) - shoe.cut >= 52, d
    tcs, res = run((2000, 0.5, 1))
    assert len(tcs) == 2000 and np.all(np.abs(res) <= 8)
    # a shoe cut at half way can't reach the extreme counts a deep one can
    shallow, _ = run((20000, 0.5, 2))
    deep, _ = run((20000, 5 / 6, 2))
    assert np.abs(shallow).max() < np.abs(deep).max()
    print("penetration checks passed")


if __name__ == "__main__":
    self_test()
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000_000
    workers = 24
    rows = []
    with Pool(workers) as pool:
        for d in DEPTHS:
            parts = pool.map(run, [(N // workers, d, 900 + w) for w in range(workers)])
            tcs = np.concatenate([p[0] for p in parts])
            res = np.concatenate([p[1] for p in parts])
            r = {"dealt": d, "decks_dealt": d * DECKS, **score(tcs, res)}
            rows.append(r)
            s, w = r["spread"], r["wong"]
            r95 = s["rounds_to_95pct_ahead"]
            print(f"\n{d:.0%} dealt ({d * DECKS:.1f} of {DECKS} decks), {r['rounds']:,} rounds")
            print(f"  flat bet: {r['flat_pct']:+.3f}% (+/- {r['flat_ci95']:.3f}%)")
            print(f"  true count +1 or more in {r['share_tc_plus1']:.1%} of rounds, +4 or more in {r['share_tc_plus4']:.2%}")
            print(f"  spread 1-{CAP}: {s['per_round']:+.4f} units per round (+/- {s['per_round_ci95']:.4f}), "
                  f"{s['per_unit_bet_pct']:+.2f}% of money bet"
                  + (f", {r95:,.0f} rounds to be 95% sure of being ahead" if r95 else ", losing"))
            print(f"  back-counting (plays {w['share_played']:.1%} of rounds): {w['per_unit_bet_pct']:+.2f}% of money bet, "
                  f"{w['per_round']:+.4f} units per round played (+/- {w['per_round_ci95']:.4f})")

    out = pathlib.Path("out"); out.mkdir(exist_ok=True)
    (out / "penetration.json").write_text(json.dumps({"decks": DECKS, "spread_cap": CAP, "depths": rows}, indent=1))
    print("\nsaved out/penetration.json")
