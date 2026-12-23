"""everything at once: changed plays, a deep shoe and only sitting down at +1.

every round is dealt twice from the same spot, once with basic strategy and once with the
index plays. the bet is 1 unit up to a count of +1, then one more unit per count, up to 8.
then 2,000 made up bankrolls play 100,000 rounds each to see how many go broke.

  python everything.py             # 2 million rounds per depth, a few minutes
  python everything.py 40000000    # the run in THEORY.md
"""
import json
import pathlib
import sys
from multiprocessing import Pool

import onethread  # noqa: F401  has to come before numpy
import numpy as np

from bankroll import BANKROLLS, PATHS, ROUNDS
from blackjack import full_basic, play_round
from counting import DECKS
from indexes import INSURE_AT, VisibleShoe, with_indexes
from penetration import CAP
from split import shares

DEPTHS = (0.75, 5 / 6)
WAYS = (("basic strategy, every round", 0, False), ("basic strategy, sit down at +1", 0, True),
        ("index plays, every round", 1, False), ("index plays, sit down at +1", 1, True))
# results are counted in half units from -100 to +100, so each one gets its own slot
SIZE = 401
VALUES = np.arange(SIZE) / 2 - 100


def slot(units):
    return int(round((units + 100) * 2))


def deal(args):
    """counts of each result, split by way of playing and by whether the count was +1 or more"""
    n, depth, seed = args
    shoe = VisibleShoe(DECKS, depth, seed)
    idx = with_indexes(shoe)

    def insure():
        return shoe.visible_tc() >= INSURE_AT

    out = np.zeros((2, 2, SIZE))
    for _ in range(n):
        if shoe.i >= shoe.cut:
            shoe.shuffle()
        tc = int(np.floor(shoe.true_count()))
        sat, units = int(tc >= 1), min(max(tc, 1), CAP)
        start = (shoe.i, shoe.running)
        shoe.start_round()
        out[0, sat, slot(units * play_round(full_basic, shoe))] += 1
        shoe.i, shoe.running = start
        shoe.start_round()
        out[1, sat, slot(units * play_round(idx, shoe, insure=insure))] += 1
    return out


def dealt(hist, sit):
    """results per round dealt. if you sit out the low counts, those rounds win and lose nothing"""
    if not sit:
        return hist[0] + hist[1]
    out = hist[1].copy()
    out[slot(0)] += hist[0].sum()
    return out


def stats(hist):
    n = hist.sum()
    mean = (hist * VALUES).sum() / n
    var = (hist * VALUES ** 2).sum() / n - mean ** 2
    return {"per_100_dealt": float(mean * 100),
            "per_100_dealt_ci95": float(1.96 * (var / n) ** 0.5 * 100),
            "per_round": float(mean), "variance": float(var)}


def ruin(hist, bankrolls, rng, paths=PATHS, rounds=ROUNDS, chunk=1000):
    """share of bankrolls that hit zero, drawing each round from the counted results"""
    used = hist > 0
    values, cdf = VALUES[used], np.cumsum(hist[used])
    cdf = cdf / cdf[-1]
    level, low = np.zeros(paths), np.zeros(paths)
    for start in range(0, rounds, chunk):
        size = (paths, min(chunk, rounds - start))
        path = level[:, None] + np.cumsum(values[np.searchsorted(cdf, rng.random(size), "right")], axis=1)
        low = np.minimum(low, path.min(axis=1))
        level = path[:, -1]
    return {b: float((low <= -b).mean()) for b in bankrolls}


def score(args):
    name, hist, sit, share = args
    s = stats(hist)
    broke = ruin(hist, BANKROLLS, np.random.default_rng(3))
    forever = {b: float(min(1.0, np.exp(-2 * s["per_round"] * b / s["variance"]))) for b in BANKROLLS}
    return {"name": name, "share_played": float(share if sit else 1.0), **s,
            "ruin": [{"bankroll": b, "sim_100k": broke[b], "formula_forever": forever[b]} for b in BANKROLLS]}


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000_000
    workers = 8
    depths = []
    with Pool(workers) as pool:
        for d in DEPTHS:
            hist = sum(pool.map(deal, [(k, d, 1700 + w) for w, k in enumerate(shares(n, workers))]))
            rounds = hist[0].sum()
            share = hist[0, 1].sum() / rounds
            jobs = [(name, dealt(hist[way], sit), sit, share) for name, way, sit in WAYS]
            ways = pool.map(score, jobs)
            depths.append({"dealt": d, "decks_dealt": d * DECKS, "rounds": int(rounds), "ways": ways})
            print(f"\n{d * DECKS:.1f} of {DECKS} decks dealt, {int(rounds):,} rounds")
            for w in ways:
                broke = "  ".join(f"{r['bankroll']}: {r['sim_100k']:.1%}" for r in w["ruin"])
                print(f"  {w['name']:<32} plays {w['share_played']:6.1%}  {w['per_100_dealt']:+.3f} "
                      f"(+/- {w['per_100_dealt_ci95']:.3f}) units per 100  broke by bankroll  {broke}")

    pathlib.Path("results").mkdir(exist_ok=True)
    pathlib.Path("results/everything.json").write_text(json.dumps(
        {"decks": DECKS, "spread_cap": CAP, "depths": depths}, indent=1))
    print("\nsaved results/everything.json")


if __name__ == "__main__":
    main()
