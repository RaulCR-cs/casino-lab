"""Wonging: at what true count should a back-counter sit down?

penetration.py showed that a counter who only plays at true count +1 or more makes far
more per dollar bet than one who plays every round. But the rounds they watch still take
time at the table. Here every option is scored per round dealt, played or not, which is
the fair way to compare them if time is what the counter is short of.

The entry counts tried are: play every round, then sit in at 0, +1, +2, +3 and +4. Same
counter as penetration.py (Hi-Lo, full basic strategy with surrender, 1 to 8 spread, no
index plays) at the same four cut card depths.

Instead of keeping every round, each worker adds up the rounds by true count (rounded
down), keeping the count, the total result and the total of squared results. The bet is
the same for every round in a group, so any entry count and any spread up to 1 to 8 can be
scored from those totals exactly. The interactive page uses the same totals.

  python wonging.py            # 2 million rounds per depth, about a minute
  python wonging.py 40000000   # the run in THEORY.md
"""
import json
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

from blackjack import full_basic, play_round
from counting import DECKS, CountingShoe
from penetration import CAP, DEPTHS

LO, HI = -6, 8                         # true counts at or below -6 share a group, and so do +8 and up
COUNTS = list(range(LO, HI + 1))
ENTRIES = [None, 0, 1, 2, 3, 4]        # None means play every round


def run(args):
    """Plays n rounds at one depth; returns rounds, total result and total squared result by true count."""
    n, depth, seed = args
    shoe = CountingShoe(DECKS, depth, seed)
    k = len(COUNTS)
    cnt, tot, sq = np.zeros(k), np.zeros(k), np.zeros(k)
    for _ in range(n):
        if shoe.i >= shoe.cut:
            shoe.shuffle()
        g = int(np.clip(np.floor(shoe.true_count()), LO, HI)) - LO
        r = play_round(full_basic, shoe)
        cnt[g] += 1
        tot[g] += r
        sq[g] += r * r
    return cnt, tot, sq


def score(cnt, tot, sq, entry, cap=CAP):
    """Scores one entry count from the totals. Rounds below the entry are watched, not played.

    Everything here is per round dealt, so watching costs the same time as playing.
    """
    tc = np.array(COUNTS)
    units = np.clip(tc, 1, cap)
    play = np.ones(len(tc), bool) if entry is None else tc >= entry
    n = cnt.sum()
    won = (units * tot)[play].sum()
    won_sq = (units ** 2 * sq)[play].sum()
    bet = (units * cnt)[play].sum()
    mean = won / n
    var = won_sq / n - mean ** 2
    return {
        "entry": entry,
        "share_played": cnt[play].sum() / n,
        "per_unit_bet_pct": won / bet * 100,
        "per_100_dealt": mean * 100,
        "per_100_dealt_ci95": 1.96 * (var / n) ** 0.5 * 100,
        "sd_per_round_dealt": var ** 0.5,
        # rounds dealt until the expected win is 1.645 standard deviations above zero,
        # so about 95% of counters would be ahead (same rule as counting.py)
        "rounds_to_95pct_ahead": 1.645 ** 2 * var / mean ** 2 if mean > 0 else None,
    }


def self_test():
    # every round lands in exactly one group, and no round wins or loses more than 8 units
    cnt, tot, sq = run((3000, 0.75, 5))
    assert cnt.sum() == 3000 and np.all(np.abs(tot) <= 8 * cnt) and np.all(sq <= 64 * cnt)
    # made-up totals where the answer is easy to work out by hand
    cnt, tot, sq = np.zeros(len(COUNTS)), np.zeros(len(COUNTS)), np.zeros(len(COUNTS))
    i0, i2 = COUNTS.index(0), COUNTS.index(2)
    cnt[i0], tot[i0], sq[i0] = 80, -8, 80       # 80 rounds at count 0, lose 0.1 each on average
    cnt[i2], tot[i2], sq[i2] = 20, 4, 20        # 20 rounds at count +2, bet 2 units, win 0.2 per unit
    s = score(cnt, tot, sq, 1)
    assert abs(s["share_played"] - 0.2) < 1e-12
    assert abs(s["per_100_dealt"] - 8.0) < 1e-9          # 2 units * 4 / 100 rounds dealt
    assert abs(s["per_unit_bet_pct"] - 20.0) < 1e-9
    a = score(cnt, tot, sq, None)
    assert abs(a["per_100_dealt"] - 0.0) < 1e-9          # -8 + 8 over 100 rounds
    print("wonging checks passed")


def main():
    self_test()
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000_000
    workers = 24
    rows = []
    with Pool(workers) as pool:
        for d in DEPTHS:
            parts = pool.map(run, [(N // workers, d, 1300 + w) for w in range(workers)])
            cnt = sum(p[0] for p in parts)
            tot = sum(p[1] for p in parts)
            sq = sum(p[2] for p in parts)
            scores = [score(cnt, tot, sq, e) for e in ENTRIES]
            rows.append({"dealt": d, "decks_dealt": d * DECKS, "rounds": int(cnt.sum()),
                         "by_count": {"count": cnt.tolist(), "total": tot.tolist(), "total_sq": sq.tolist()},
                         "entries": scores})
            print(f"\n{d * DECKS:.1f} of {DECKS} decks dealt, {int(cnt.sum()):,} rounds")
            print("  sit in at   plays   % of bet   units per 100 dealt        rounds to 95% ahead")
            for s in scores:
                name = "every round" if s["entry"] is None else f"{s['entry']:+d} or more"
                r95 = s["rounds_to_95pct_ahead"]
                print(f"  {name:<11} {s['share_played']:6.1%}   {s['per_unit_bet_pct']:+6.2f}%   "
                      f"{s['per_100_dealt']:+.3f} (+/- {s['per_100_dealt_ci95']:.3f})      "
                      + (f"{r95:>12,.0f}" if r95 else "      losing"))

    out = pathlib.Path("out"); out.mkdir(exist_ok=True)
    (out / "wonging.json").write_text(json.dumps(
        {"decks": DECKS, "spread_cap": CAP, "counts": COUNTS, "depths": rows}, indent=1))
    print("\nsaved out/wonging.json")


if __name__ == "__main__":
    main()
