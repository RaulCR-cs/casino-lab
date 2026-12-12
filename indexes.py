"""Index plays: how much do the Illustrious 18 and the Fab 4 add on top of counting?

counting.py plays perfect basic strategy at every count and only changes the bet. Counters
also change a few plays when the count says so. The best known list is Don Schlesinger's
Illustrious 18 (from Blackjack Attack), plus the Fab 4 surrenders. Insurance at true count
+3 or more is the first entry.

To measure a small gain without billions of rounds, every round is played twice from the
same point in the shoe: once with basic strategy, once with the index plays. Both see the
same cards until a deviation changes things, so the difference between them has far less
noise than two separate runs would. The shoe then carries on from where the index version
left it.

The count used for each decision is what a player could see: every card dealt so far except
the dealer's hole card.

  python indexes.py            # 4 million rounds, about a minute
  python indexes.py 20000000   # the run in THEORY.md
"""
import json
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

from blackjack import full_basic, play_round, total
from counting import DECKS, HI_LO, PENETRATION, CountingShoe

# (player hard total, dealer up card): stand at this true count or higher, hit below it
STAND_AT = {(16, 10): 0, (15, 10): 4, (12, 3): 2, (12, 2): 3, (16, 9): 5,
            (13, 2): -1, (12, 4): 0, (12, 5): -2, (12, 6): -1, (13, 3): -2}
# double at this true count or higher, hit below it (11 is the ace)
DOUBLE_AT = {(10, 10): 4, (11, 11): 1, (9, 2): 1, (10, 11): 4, (9, 7): 3}
INSURE_AT = 3


class VisibleShoe(CountingShoe):
    """Counts every card, but can also report the count without the dealer's hole card."""
    def start_round(self):
        self.round_cards = []

    def draw(self):
        c = super().draw()
        self.round_cards.append(c)
        return c

    def visible_tc(self):
        hidden = HI_LO[self.round_cards[3]] if len(self.round_cards) >= 4 else 0
        return (self.running - hidden) / ((len(self.cards) - self.i) / 52)


def with_indexes(shoe):
    """Basic strategy plus the Illustrious 18 and Fab 4, reading the count from the shoe."""
    def strategy(hand, up, can_double, can_split, can_surrender):
        move = full_basic(hand, up, can_double, can_split, can_surrender)
        t, soft = total(hand)
        if soft or move == "P":
            return move
        tc = shoe.visible_tc()
        two = len(hand) == 2
        if two and can_split and hand[0] == hand[1] == 10:
            if (up == 5 and tc >= 5) or (up == 6 and tc >= 4):
                return "P"
        if can_surrender and not (two and hand[0] == hand[1] == 8):
            if t == 15 and up == 10 and tc < 0:
                move = full_basic(hand, up, can_double, can_split, False)
            elif (t == 14 and up == 10 and tc >= 3) or (t == 15 and up == 9 and tc >= 2) \
                    or (t == 15 and up == 11 and tc >= 1):
                return "R"
        if move == "R":
            return move
        key = (t, up)
        if key in DOUBLE_AT and can_double:
            return "D" if tc >= DOUBLE_AT[key] else "H"
        if key in STAND_AT:
            return "S" if tc >= STAND_AT[key] else "H"
        return move
    return strategy


def run(args):
    """Returns, per round: true count before the deal, basic result, index result."""
    n, seed = args
    shoe = VisibleShoe(DECKS, PENETRATION, seed)
    idx = with_indexes(shoe)
    insure = lambda: shoe.visible_tc() >= INSURE_AT
    tcs, basic, index = np.empty(n), np.empty(n), np.empty(n)
    for k in range(n):
        if shoe.i >= shoe.cut:
            shoe.shuffle()
        tcs[k] = shoe.true_count()
        start = (shoe.i, shoe.running)
        shoe.start_round()
        basic[k] = play_round(full_basic, shoe)
        shoe.i, shoe.running = start
        shoe.start_round()
        index[k] = play_round(idx, shoe, insure=insure)
    return tcs, basic, index


def self_test():
    shoe = VisibleShoe(6, 0.75, 0)
    s = with_indexes(shoe)
    shoe.start_round()
    shoe.running, shoe.round_cards = 0, [2, 2, 2, 2]     # hole card is a 2: visible count is -1
    shoe.i = 52                                          # 5 decks left
    assert abs(shoe.visible_tc() + 0.2) < 1e-9
    shoe.running = 16                                    # visible 15, true count +3
    assert s([10, 6], 10, True, False, False) == "S"     # 16 vs 10, no surrender: stand at 0+
    assert s([10, 4], 10, True, False, True) == "R"      # 14 vs 10 surrenders at +3
    assert s([10, 2], 3, True, False, False) == "S"      # 12 vs 3 stands at +2
    assert s([10, 10], 5, True, True, False) == "S"      # 10s vs 5 only split from +5
    assert s([10, 10], 6, True, True, False) == "S"      # ...and vs 6 from +4
    shoe.running = 0                                     # visible -1, true count -0.2
    assert s([10, 5], 10, True, False, True) == "H"      # 15 vs 10: don't surrender below 0
    assert s([10, 2], 4, True, False, False) == "H"      # 12 vs 4 hits below 0
    assert s([8, 8], 10, True, True, True) == "P"        # pairs basic splits stay split
    print("index checks passed")


if __name__ == "__main__":
    self_test()
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 4_000_000
    workers = 8
    with Pool(workers) as pool:
        parts = pool.map(run, [(N // workers, 900 + w) for w in range(workers)])
    tcs = np.concatenate([p[0] for p in parts])
    basic = np.concatenate([p[1] for p in parts])
    index = np.concatenate([p[2] for p in parts])
    N = len(tcs)

    out = {"rounds": N, "spreads": {}}
    print(f"\n{N:,} rounds, each played with basic strategy and with the index plays")
    for cap in (1, 8):
        units = np.clip(np.floor(tcs), 1, cap)
        b, i = units * basic, units * index
        d = i - b
        gain, ci = d.mean(), 1.96 * d.std() / N ** 0.5
        row = {"basic": b.mean(), "index": i.mean(), "gain": gain, "gain_ci95": ci,
               "gain_pct_of_money_bet": d.sum() / units.sum() * 100,
               "rounds_changed_pct": (d != 0).mean() * 100}
        out["spreads"][f"1-{cap}"] = row
        print(f"spread 1-{cap}: basic {b.mean():+.5f}, with indexes {i.mean():+.5f} units per round, "
              f"gain {gain:+.5f} (+/- {ci:.5f}), {row['gain_pct_of_money_bet']:+.3f}% of money bet, "
              f"result changed in {row['rounds_changed_pct']:.1f}% of rounds")
    pathlib.Path("out").mkdir(exist_ok=True)
    pathlib.Path("out/indexes.json").write_text(json.dumps(out, indent=1))
    print("saved out/indexes.json")
