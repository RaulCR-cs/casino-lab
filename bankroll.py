"""how big a bankroll does a counter need, and how much to bet at each count?

kelly bets by true count, then risk of ruin for a flat 1 to 8 spread (2,000 bankrolls, 100k rounds each).
the edges come from the 40 million round run in counting.py, a few million rounds is too noisy.

  python bankroll.py
"""
import json
import pathlib
import sys
from multiprocessing import Pool

import onethread  # noqa: F401  has to come before numpy
import numpy as np

from counting import TC_MAX, TC_MIN, run
from split import shares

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
    """share of bankrolls that hit zero within ROUNDS rounds, resampling rounds from `won`"""
    level = np.zeros(PATHS)
    low = np.zeros(PATHS)
    for start in range(0, ROUNDS, CHUNK):
        steps = won[rng.integers(0, len(won), (PATHS, min(CHUNK, ROUNDS - start)))]
        path = level[:, None] + np.cumsum(steps, axis=1)
        low = np.minimum(low, path.min(axis=1))
        level = path[:, -1]
    return {b: float((low <= -b).mean()) for b in bankrolls}, level


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4_000_000
    workers = 8
    with Pool(workers) as pool:
        parts = pool.map(run, [(k, 700 + w) for w, k in enumerate(shares(n, workers))])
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
    spread = big["spreads"]["1-8"]
    # same mean and swing as the page curve, so both give one answer
    mu, var = spread["per_round"], spread["sd_per_round"] ** 2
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
