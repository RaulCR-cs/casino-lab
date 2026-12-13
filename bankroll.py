"""How big a bankroll does a card counter need, and how much should they bet at each count?

Two questions, both answered from simulated rounds of the 6-deck game in counting.py.

1. Kelly bet by true count. Kelly says bet edge / variance of your bankroll. The edge comes
   from the count, the variance is about 1.3 for a blackjack hand (doubles and splits make
   it more than 1). Half Kelly is the usual choice: about three quarters of the growth for
   half the swings.

2. Risk of ruin with a fixed 1 to 8 spread. The textbook formula, for playing forever, is
   exp(-2 * win per round * bankroll / variance per round). The simulation checks it by
   playing 2,000 bankrolls for 100,000 rounds each (about 1,000 hours at a busy table),
   drawing rounds at random from the simulated ones.

Edges and the spread's win per round come from the 40 million round run in counting.py
(out/counting.json), because a few million rounds is too few to pin them down. This
script's own rounds supply the variance and the shape of the results, shifted so their
average matches the 40 million round figure.

  python bankroll.py
"""
import json
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

from counting import TC_MAX, TC_MIN, run

BANKROLLS = (100, 250, 500, 1000, 2000)
PATHS, ROUNDS, CHUNK = 2000, 100_000, 5000


def kelly_table(tcs, res, edges):
    bucket = np.clip(np.floor(tcs), TC_MIN, TC_MAX).astype(int)
    rows = []
    for b in range(TC_MIN, TC_MAX + 1):
        samples = res[bucket == b]
        if samples.size == 0:
            continue
        edge, var = edges[b] / 100, samples.var()
        if edge > 0 and (not np.isfinite(var) or var == 0):
            raise ValueError(f"Cannot estimate a Kelly bet at count {b}. Check the sample variance.")
        rows.append({"tc": b, "edge_pct": edge * 100, "variance": var,
                     "kelly_pct": edge / var * 100 if edge > 0 else 0.0,
                     "half_kelly_pct": edge / var * 50 if edge > 0 else 0.0})
    return rows


def ruin(won, bankrolls, rng):
    """Share of bankrolls that hit zero within ROUNDS rounds, resampling rounds from `won`."""
    level = np.zeros(PATHS)
    low = np.zeros(PATHS)
    for _ in range(ROUNDS // CHUNK):
        steps = won[rng.integers(0, len(won), (PATHS, CHUNK))]
        path = level[:, None] + np.cumsum(steps, axis=1)
        low = np.minimum(low, path.min(axis=1))
        level = path[:, -1]
    return {b: float((low <= -b).mean()) for b in bankrolls}, level


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4_000_000
    workers = 8
    with Pool(workers) as pool:
        parts = pool.map(run, [(n // workers, 700 + w) for w in range(workers)])
    tcs = np.concatenate([p[0] for p in parts])
    res = np.concatenate([p[1] for p in parts])

    big = json.loads(pathlib.Path("out/counting.json").read_text())
    table = kelly_table(tcs, res, {r["tc"]: r["edge"] for r in big["buckets"]})
    print(f"{len(res):,} simulated rounds\n\ntrue count  edge    variance  full Kelly  half Kelly (% of bankroll)")
    for r in table:
        print(f"  {r['tc']:+3d}     {r['edge_pct']:+5.2f}%   {r['variance']:.2f}     "
              f"{r['kelly_pct']:5.2f}%      {r['half_kelly_pct']:5.2f}%")

    units = np.clip(np.floor(tcs), 1, 8)
    won = units * res
    mu, var = big["spreads"]["1-8"]["per_round"], won.var()
    won = won - won.mean() + mu
    formula = {b: float(np.exp(-2 * mu * b / var)) for b in BANKROLLS}
    sim, final = ruin(won, BANKROLLS, np.random.default_rng(3))
    print(f"\nspread 1-8: {mu:+.4f} units per round, variance {var:.2f}")
    print("bankroll (units)   ruined within 100k rounds (sim)   ruined ever (formula)")
    for b in BANKROLLS:
        print(f"  {b:6d}              {sim[b]:6.1%}                          {formula[b]:6.1%}")
    print(f"after 100k rounds the average bankroll is up {final.mean():+.0f} units, "
          f"and {np.mean(final < 0):.0%} of players are behind (ignoring ruin)")

    pathlib.Path("out").mkdir(exist_ok=True)
    pathlib.Path("out/bankroll.json").write_text(json.dumps({
        "rounds": int(len(res)), "kelly": table,
        "spread_1_8": {"per_round": float(mu), "variance": float(var)},
        "ruin": [{"bankroll": b, "sim_100k": sim[b], "formula_forever": formula[b]} for b in BANKROLLS],
        "after_100k": {"mean": float(final.mean()), "behind": float(np.mean(final < 0))},
    }, indent=1))
    print("saved out/bankroll.json")


if __name__ == "__main__":
    main()
