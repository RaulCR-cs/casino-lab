"""Blackjack, infinite deck. Rules: dealer stands on all 17s, blackjack pays 3:2,
dealer peeks for blackjack, double on any first two cards (also after a split),
split up to 4 hands, split aces get one card each, optional late surrender.

Compares four ways to play:
- full basic strategy (with splits, soft doubles), with and without surrender
- the old simplified strategy (hit / stand / double on 9-11 only)
- copy the dealer (hit below 17)
"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CARDS = np.array([2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11])


class Shoe:
    """Infinite deck: every card is drawn independently. Pre-draws in big batches for speed."""
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.buf, self.i = [], 0

    def draw(self):
        if self.i >= len(self.buf):
            self.buf = self.rng.choice(CARDS, 1_000_000).tolist()
            self.i = 0
        self.i += 1
        return self.buf[self.i - 1]


def total(hand):
    t, aces = sum(hand), hand.count(11)
    while t > 21 and aces:
        t -= 10
        aces -= 1
    return t, aces > 0  # soft if an ace still counts as 11


# ---------- strategies: return H (hit), S (stand), D (double), P (split), R (surrender) ----------
# can_double / can_split / can_surrender tell the strategy what's allowed right now.

def full_basic(hand, up, can_double, can_split, can_surrender, surrender=True):
    t, soft = total(hand)
    two = len(hand) == 2
    # surrender (late): hard 16 vs 9/10/A, hard 15 vs 10
    if surrender and can_surrender and not soft and ((t == 16 and up >= 9) or (t == 15 and up == 10)):
        if not (two and hand[0] == hand[1] == 8):  # always split 8s
            return "R"
    # pairs
    if two and can_split and hand[0] == hand[1]:
        c = hand[0]
        if c in (11, 8): return "P"
        if c in (2, 3, 7) and up <= 7: return "P"
        if c == 4 and up in (5, 6): return "P"
        if c == 6 and up <= 6: return "P"
        if c == 9 and up not in (7, 10, 11): return "P"
        # 5s and 10s are never split: fall through to totals
    if soft:
        if t >= 19: return "S"
        if t == 18:
            if 3 <= up <= 6: return "D" if can_double else "S"
            return "S" if up <= 8 else "H"
        dbl = {13: (5, 6), 14: (5, 6), 15: (4, 6), 16: (4, 6), 17: (3, 6)}.get(t)
        if dbl and dbl[0] <= up <= dbl[1] and can_double: return "D"
        return "H"
    if t >= 17: return "S"
    if t >= 13: return "S" if up <= 6 else "H"
    if t == 12: return "S" if 4 <= up <= 6 else "H"
    if t == 11: return "D" if can_double and up <= 10 else "H"
    if t == 10: return "D" if can_double and up <= 9 else "H"
    if t == 9: return "D" if can_double and 3 <= up <= 6 else "H"
    return "H"


def full_basic_no_surrender(hand, up, cd, cs, cr):
    return full_basic(hand, up, cd, cs, cr, surrender=False)


def simplified(hand, up, can_double, can_split, can_surrender):
    """The Dec 10 version: no splits, no soft doubles, no surrender."""
    t, soft = total(hand)
    if soft: return "S" if t >= 19 or (t == 18 and up <= 8) else "H"
    if can_double and t in (10, 11) and up <= 9: return "D"
    if can_double and t == 9 and 3 <= up <= 6: return "D"
    if t >= 17: return "S"
    if t >= 13 and up <= 6: return "S"
    if t == 12 and 4 <= up <= 6: return "S"
    return "H"


def copy_dealer(hand, up, can_double, can_split, can_surrender):
    return "H" if total(hand)[0] < 17 else "S"


# ---------- one round ----------

def dealer_play(hand, shoe):
    while total(hand)[0] < 17:
        hand.append(shoe.draw())
    return total(hand)[0]


def play_round(strategy, shoe, max_hands=4, insure=None):
    """Returns the player's net result in units of the first bet.

    insure: optional function called when the dealer shows an ace. If it returns True the
    player puts half a bet on insurance, which pays 2:1 if the dealer has blackjack.
    """
    player = [shoe.draw(), shoe.draw()]
    dealer = [shoe.draw(), shoe.draw()]
    up = dealer[0]
    p_bj = total(player)[0] == 21
    d_bj = total(dealer)[0] == 21
    side = 0.0
    if up == 11 and insure is not None and insure():
        side = 1.0 if d_bj else -0.5
    if p_bj or d_bj:  # dealer peeks: a dealer blackjack only takes the first bet
        return side + (0.0 if (p_bj and d_bj) else (1.5 if p_bj else -1.0))

    hands = [[player, 1.0, False]]  # [cards, bet, came_from_split_aces]
    finished = []
    while hands:
        cards, bet, split_aces = hands.pop()
        if len(cards) == 1:  # fresh hand after a split: gets its second card
            cards.append(shoe.draw())
            if split_aces:  # split aces: one card only, no more decisions
                finished.append((cards, bet, False))
                continue
        while True:
            two = len(cards) == 2
            n_hands = len(hands) + len(finished) + 1
            move = strategy(cards, up, two, two and cards[0] == cards[1] and n_hands < max_hands,
                            two and n_hands == 1 and not finished and not hands)
            if move == "R":
                finished.append((cards, bet, True))
                break
            if move == "P":
                c = cards[0]
                hands.append([[c], bet, c == 11])
                hands.append([[c], bet, c == 11])
                break
            if move == "D":
                bet *= 2
                cards.append(shoe.draw())
                finished.append((cards, bet, False))
                break
            if move == "S":
                finished.append((cards, bet, False))
                break
            cards.append(shoe.draw())
            if total(cards)[0] >= 21:  # bust, or 21: no point deciding again
                finished.append((cards, bet, False))
                break

    live = [h for h in finished if not h[2] and total(h[0])[0] <= 21]
    dt = dealer_play(dealer, shoe) if live else 0
    result = 0.0
    for cards, bet, surrendered in finished:
        pt = total(cards)[0]
        if surrendered: result -= bet / 2
        elif pt > 21: result -= bet
        elif dt > 21 or pt > dt: result += bet  # 21 after a split is not a blackjack
        elif pt < dt: result -= bet
    return result + side


# ---------- quick rule checks ----------

def self_test():
    class Fixed:
        def __init__(self, cards): self.cards = list(cards)
        def draw(self): return self.cards.pop(0)
    # deal order: player, player, dealer up, dealer hole, then hits
    fb = full_basic
    # pair of 8s vs 10: split, each hand gets 10 -> 18 and 18; dealer 10+7=17 -> win 2
    assert play_round(fb, Fixed([8, 8, 10, 7, 10, 10])) == 2.0
    # split 8s, first new hand gets 3 -> 11, doubles vs 6 (DAS) and gets 10 -> 21; other gets 10 -> 18
    # dealer 6+10=16, hits 10 -> bust. Win 2 + 1 = 3
    assert play_round(fb, Fixed([8, 8, 6, 10, 3, 10, 10, 10])) == 3.0
    # 16 vs 10: surrender = -0.5; without surrender, hit
    assert play_round(fb, Fixed([10, 6, 10, 7])) == -0.5
    assert play_round(full_basic_no_surrender, Fixed([10, 6, 10, 7, 2])) == 1.0  # 18 vs 17
    # split aces get one card each: A+10 = 21 (paid 1:1, not 3:2), A+5 = 16 stands; dealer 9+8=17
    assert play_round(fb, Fixed([11, 11, 9, 8, 10, 5])) == 0.0
    # player blackjack pays 1.5; dealer blackjack takes only the first bet
    assert play_round(fb, Fixed([11, 10, 9, 8])) == 1.5
    assert play_round(fb, Fixed([10, 6, 11, 10])) == -1.0
    # soft 18 (A7) vs 6: double, draws 3 -> 21, dealer 6+10 hits 10 -> bust: +2
    assert play_round(fb, Fixed([11, 7, 6, 10, 3, 10])) == 2.0
    # insurance: dealer A+10 pays the side bet 2:1 (+1) and takes the main bet (-1)
    assert play_round(fb, Fixed([10, 7, 11, 10]), insure=lambda: True) == 0.0
    # no dealer blackjack: the side bet is lost (-0.5), and 17 against the dealer's soft 17 pushes
    assert play_round(fb, Fixed([10, 7, 11, 6]), insure=lambda: True) == -0.5
    print("rule checks passed")


if __name__ == "__main__":
    self_test()
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300_000
    strategies = [
        ("full basic + surrender", full_basic),
        ("full basic, no surrender", full_basic_no_surrender),
        ("simplified (Dec 10)", simplified),
        ("copy the dealer", copy_dealer),
    ]
    names, means, errs = [], [], []
    for i, (name, s) in enumerate(strategies):
        shoe = Shoe(seed=100 + i)
        r = np.array([play_round(s, shoe) for _ in range(N)])
        m, e = r.mean(), 1.96 * r.std() / N ** 0.5
        names.append(name); means.append(m * 100); errs.append(e * 100)
        print(f"{name:26s} average return per hand {m * 100:+.2f}% (+/- {e * 100:.2f}%)")

    # results for chart_blackjack.py, which draws assets/blackjack.png
    import json, pathlib
    pathlib.Path("out").mkdir(exist_ok=True)
    pathlib.Path("out/blackjack.json").write_text(json.dumps(
        {"hands": N, "results": [{"name": n, "mean": m, "ci95": e} for n, m, e in zip(names, means, errs)]}, indent=1))
    print("saved out/blackjack.json")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    y = np.arange(len(names))[::-1]
    ax.barh(y, means, xerr=errs, color=["#2a7f62", "#4aa383", "#9bb8ad", "#c0504d"], capsize=4)
    ax.set_yticks(y, names)
    ax.axvline(0, color="black", lw=0.8)
    for yi, m, e in zip(y, means, errs):
        ax.text(m - e - 0.12, yi, f"{m:+.2f}%", va="center", ha="right", fontsize=10)
    ax.set_xlabel("average return per hand (% of first bet)")
    ax.set_title(f"Blackjack: {N:,} hands per strategy (infinite deck, S17, 3:2, DAS)")
    ax.set_xlim(min(means) - 1.5, 0.5)
    fig.tight_layout()
    fig.savefig("out/blackjack.png", dpi=120)
    print("saved out/blackjack.png")
