"""table hopping: a counter who watches two or three tables and walks to the highest count

the tables are separate shoes, so how often the best of them is at each count follows from how
often one table is. that means this can be worked out from the 40 million rounds wonging.py saved.
a shorter run that really does walk between shoes checks it. walking takes no time here and the
counter never loses a count, so this is the best case.

  python hopping.py            # table from the saved rounds, plus a 2 million round check
"""
import json
import os
import pathlib
from multiprocessing import Pool

import onethread  # noqa: F401  has to come before numpy
import numpy as np

from blackjack import full_basic, play_round
from counting import DECKS, CountingShoe
from wonging import COUNTS, ENTRIES, HI, LO, score

HERE = pathlib.Path(__file__).parent
TABLES = [1, 2, 3]
# the spread and the 95% range need real rounds, so the worked out rows only keep these
KEEP = ("entry", "share_played", "per_unit_bet_pct", "per_100_dealt", "sd_per_round_dealt")

def hop(cnt, tot, sq, tables):
    """the totals by count for a counter who always takes the highest of this many tables"""
    cnt, tot, sq = np.asarray(cnt, float), np.asarray(tot, float), np.asarray(sq, float)
    n = cnt.sum()
    at_most = np.cumsum(cnt) / n                  # chance one table is at this count or lower
    best = n * np.diff(at_most ** tables, prepend=0.0)
    seen = np.maximum(cnt, 1)
    return best, best * tot / seen, best * sq / seen

def walk(args):
    """deals n rounds on every table and records the hottest one.

    returns the totals for watching 1 table, then 2, and so on, all from the same cards.
    """
    n, depth, tables, seed = args
    shoes = [CountingShoe(DECKS, depth, seed + 100_000 * j) for j in range(tables)]
    out = [tuple(np.zeros(len(COUNTS)) for _ in range(3)) for _ in range(tables)]
    for _ in range(n):
        groups, results = [], []
        for shoe in shoes:
            if shoe.i >= shoe.cut:
                shoe.shuffle()
            groups.append(int(np.clip(np.floor(shoe.true_count()), LO, HI)) - LO)
            results.append(play_round(full_basic, shoe))   # every table keeps dealing
        best = 0
        for j, (cnt, tot, sq) in enumerate(out):
            if groups[j] > groups[best]:
                best = j
            g, r = groups[best], results[best]
            cnt[g] += 1
            tot[g] += r
            sq[g] += r * r
    return out

def main():
    data = json.loads((HERE / "docs" / "data" / "wonging.json").read_text())
    depths = []
    for d in data["depths"]:
        by = d["by_count"]
        rows = []
        for k in TABLES:
            totals = hop(by["count"], by["total"], by["total_sq"], k)
            entries = [{key: s[key] for key in KEEP} for s in (score(*totals, e) for e in ENTRIES)]
            rows.append({"tables": k, "entries": entries})
        depths.append({"decks_dealt": d["decks_dealt"], "dealt": d["dealt"], "tables": rows})
        print(f"\n{d['decks_dealt']:g} of {data['decks']} decks dealt")
        for row in rows:
            one = row["entries"][ENTRIES.index(1)]
            top = max(row["entries"], key=lambda e: e["per_100_dealt"])
            print(f"  {row['tables']} table(s): sit at +1 plays {one['share_played']:6.1%}, "
                  f"{one['per_100_dealt']:+.3f} per 100 rounds.  best entry {top['entry']}: {top['per_100_dealt']:+.3f}")

    # the check: really walk between three shoes dealt card by card at 4.5 decks
    workers = min(8, os.cpu_count())
    with Pool(workers) as pool:
        parts = pool.map(walk, [(250_000, 0.75, 3, 4300 + w) for w in range(8)])
    check = []
    print("\nwalking between shoes, 4.5 decks, 2 million rounds, sit at +1")
    for k in TABLES:
        totals = [sum(p[k - 1][i] for p in parts) for i in range(3)]
        s = score(*totals, 1)
        check.append(s)
        print(f"  {k} table(s): plays {s['share_played']:6.1%}, {s['per_100_dealt']:+.3f} "
              f"(+/- {s['per_100_dealt_ci95']:.3f})")

    (HERE / "results" / "hopping.json").write_text(json.dumps(
        {"rounds": data["depths"][0]["rounds"], "depths": depths,
         "walked": {"dealt": 0.75, "rounds": 2_000_000, "tables": check}}, indent=1))
    print("\nsaved results/hopping.json")

if __name__ == "__main__":
    main()
