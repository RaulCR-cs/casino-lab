"""can the casino spot a card counter just from the bets?

the casino sees every card, so it can keep the count too. after each shoe it adds up

  total = sum over every round of (bet - player's average bet) * true count

which is above zero when more money was out at high counts. to know if it's too far above zero,
the casino needs the size of the noise. inside a shoe the true count is a martingale (its expected
next value is its current value), so the noise can be worked out from the player's bets and how
much the count moves at each round of a shoe. then

  score = total / standard deviation of total if the bets ignored the cards

the alarm line is set from ordinary gamblers who don't count, so that only 1 in 100 of them
ever crosses it. then card counters with different disguises sit at the same table.

  python surveillance.py          # 4,000 players of each kind, 5,000 rounds each, about a minute
  python surveillance.py 400      # quick look
"""
import json
import pathlib
import sys
from multiprocessing import Pool

import onethread  # noqa: F401  has to come before numpy
import numpy as np

from blackjack import full_basic, play_round
from counting import DECKS, CountingShoe
from penetration import CAP
from split import shares

DEALT = 0.75
HORIZON = 5000          # rounds each player is watched for
MIN_SHOES = 5           # the casino doesn't judge anyone on fewer shoes than this
MAX_SHOES = 200         # more than a player can get through in HORIZON rounds
FALSE_ALARMS = 0.01     # share of ordinary gamblers who ever get flagged
NEVER = -1e9            # score for a shoe the casino can't judge yet


def deal(players, rounds, seed):
    """true count before each round, the result for a 1 unit bet and which shoe it came from"""
    tc, res = np.empty((players, rounds)), np.empty((players, rounds))
    shoe_id = np.empty((players, rounds), dtype=np.int64)
    for p in range(players):
        shoe = CountingShoe(DECKS, DEALT, [seed, p])
        k = 0
        for i in range(rounds):
            if shoe.i >= shoe.cut:
                shoe.shuffle()
                k += 1
            shoe_id[p, i] = k
            tc[p, i] = shoe.true_count()
            res[p, i] = play_round(full_basic, shoe)
    return tc, res, shoe_id


# ---------- card counters ----------

def ramp(tc, cap=CAP):
    """1 unit up to a count of +1, then one more unit per count"""
    return np.clip(np.floor(tc), 1, cap)


def follow_the_streak(tc, res, shoe_id):
    """the same ramp, but the bet only goes up after a win and only comes down after a loss.
    after a shuffle it can move either way."""
    want = ramp(tc)
    bets = want.copy()
    for i in range(1, tc.shape[1]):
        last, now = bets[:, i - 1], want[:, i]
        move = (shoe_id[:, i] != shoe_id[:, i - 1]) | ((res[:, i - 1] > 0) & (now > last)) \
            | ((res[:, i - 1] < 0) & (now < last))
        bets[:, i] = np.where(move, now, last)
    return bets


def with_cover(tc, rng, share):
    """the ramp, but this share of the bets are picked at random"""
    return np.where(rng.random(tc.shape) < share, rng.integers(1, CAP + 1, tc.shape), ramp(tc))


def sit_at_plus_one(tc, flat=False):
    """only plays when the count is +1 or more. 0 means standing behind the table"""
    return np.where(tc >= 1, 1.0 if flat else ramp(tc), 0.0)


# ---------- ordinary gamblers ----------

def press(res, after):
    """doubles up to the table's 8 units after a win (after=1) or a loss (after=-1), else back to 1.
    a push leaves the bet where it is."""
    bets = np.ones_like(res)
    for i in range(1, res.shape[1]):
        last, sign = bets[:, i - 1], np.sign(res[:, i - 1])
        bets[:, i] = np.where(sign == after, np.minimum(last * 2, CAP), np.where(sign == -after, 1, last))
    return bets


def comes_and_goes(shape, rng, leave=1 / 30):
    """bets 1 unit, gets up or sits back down about once every 30 rounds"""
    switches = rng.random(shape) < leave
    start = rng.random((shape[0], 1)) < 0.5
    return (start ^ (np.cumsum(switches, axis=1) % 2 == 1)).astype(float)


COUNTERS = (
    ("spread", "Bets 1 to 8 with the count"),
    ("small", "Bets only 1 to 2 with the count"),
    ("streak", "Bets 1 to 8, moves only with the streak"),
    ("cover", "Bets 1 to 8, 1 bet in 10 at random"),
    ("wong", "Sits down at +1, bets 1 to 8"),
    ("wong_flat", "Sits down at +1, never changes the bet"),
)
ORDINARY = (
    ("random", "Random bets"),
    ("press", "Doubles after a win"),
    ("chase", "Doubles after a loss"),
    ("drift", "Comes and goes"),
)


def all_bets(tc, res, shoe_id, rng):
    return {
        "spread": ramp(tc),
        "small": ramp(tc, 2),
        "streak": follow_the_streak(tc, res, shoe_id),
        "cover": with_cover(tc, rng, 0.1),
        "wong": sit_at_plus_one(tc),
        "wong_flat": sit_at_plus_one(tc, flat=True),
        "random": rng.integers(1, CAP + 1, tc.shape).astype(float),
        "press": press(res, 1),
        "chase": press(res, -1),
        "drift": comes_and_goes(tc.shape, rng),
    }


# ---------- the casino ----------

def per_shoe(x, shoe_id, shoes=MAX_SHOES):
    """adds x up inside each shoe, one row per player"""
    slot = shoe_id + shoes * np.arange(len(x))[:, None]
    return np.bincount(slot.ravel(), weights=x.ravel(), minlength=len(x) * shoes).reshape(len(x), shoes)


def count_moves(tc, pos):
    """how much the true count moves going into each round of a shoe, as a mean square.

    this is only about the cards, so the casino can know it before anyone sits down.
    """
    step = np.zeros_like(tc)
    step[:, 1:] = tc[:, 1:] - tc[:, :-1]
    inside = pos > 0
    total = np.bincount(pos[inside], weights=step[inside] ** 2, minlength=pos.max() + 1)
    return total / np.maximum(np.bincount(pos[inside], minlength=pos.max() + 1), 1)


def rest_of_shoe(x, shoe_id):
    """for each round, x added up from that round to the end of its shoe"""
    running = np.cumsum(x, axis=1)
    at_end = np.cumsum(per_shoe(x, shoe_id), axis=1)
    return np.take_along_axis(at_end, shoe_id, axis=1) - running + x


def scores(bets, tc, shoe_id, pos, moves, table=True):
    """the casino's score after each finished shoe.

    table=True counts every round the player is near the table, sitting or not.
    table=False only looks at the rounds they bet on.

    total = sum (bet - avg) * count. writing each count as the sum of its moves since the shuffle
    gives total = sum over rounds of move * (sum of (bet - avg) over the rest of the shoe), and the
    moves don't correlate with each other, so their variances just add.
    """
    near = np.ones_like(bets) if table else (bets > 0).astype(float)
    bt, b = per_shoe(bets * tc, shoe_id), per_shoe(bets, shoe_id)
    t, n = per_shoe(tc * near, shoe_id), per_shoe(near, shoe_id)
    avg = np.cumsum(b, 1) / np.maximum(np.cumsum(n, 1), 1)
    total = np.cumsum(bt, 1) - avg * np.cumsum(t, 1)
    size = moves[pos]
    rest_b, rest_n = rest_of_shoe(bets, shoe_id), rest_of_shoe(near, shoe_id)
    bb = np.cumsum(per_shoe(size * rest_b * rest_b, shoe_id), 1)
    bn = np.cumsum(per_shoe(size * rest_b * rest_n, shoe_id), 1)
    nn = np.cumsum(per_shoe(size * rest_n * rest_n, shoe_id), 1)
    var = bb - 2 * avg * bn + avg * avg * nn
    z = np.where(var > 1e-6, total / np.sqrt(np.maximum(var, 1e-6)), 0.0)
    finished = np.arange(MAX_SHOES) < shoe_id[:, -1:]      # the last shoe is still being dealt
    z[~finished] = NEVER
    z[:, :MIN_SHOES - 1] = NEVER
    return z


def watch(args):
    """one batch of players: every betting style, scored by both casinos"""
    players, rounds, seed, edge, lowest = args
    tc, res, shoe_id = deal(players, rounds, seed)
    rng = np.random.default_rng([seed, 999_999])
    fair = edge[np.clip(np.floor(tc).astype(int) - lowest, 0, len(edge) - 1)]
    ends = np.cumsum(per_shoe(np.ones_like(tc), shoe_id), 1)
    starts = np.zeros_like(ends)
    starts[:, 1:] = ends[:, :-1]
    pos = np.arange(rounds) - np.take_along_axis(starts, shoe_id, axis=1).astype(np.int64)
    moves = count_moves(tc, pos)
    out = {"ends": ends, "styles": {}}
    for name, bets in all_bets(tc, res, shoe_id, rng).items():
        out["styles"][name] = {
            "table": scores(bets, tc, shoe_id, pos, moves, table=True).astype(np.float32),
            "bets": scores(bets, tc, shoe_id, pos, moves, table=False).astype(np.float32),
            "won": np.cumsum(per_shoe(bets * fair, shoe_id), 1),     # expected, from the edge at each count
            "sum_won": float((bets * fair).sum()),
            "sum_cards": float((bets * res).sum()),
            "sum_bet": float(bets.sum()),
            "sum_sq": float((bets * bets * res * res).sum()),
            "played": int((bets > 0).sum()),
        }
    return out


def alarm_line(z_by_style, false_alarms=FALSE_ALARMS):
    """the lowest line that no kind of ordinary gambler crosses more often than false_alarms"""
    return max(float(np.quantile(z.max(1), 1 - false_alarms)) for z in z_by_style)


def caught(z, ends, won, line, rounds):
    """when each player was first flagged, and what they'd won by then"""
    over = z > line
    hit = over.any(1)
    finished = (ends < rounds).sum(1) - 1     # last finished shoe for players who got away
    at = np.where(hit, over.argmax(1), np.maximum(finished, 0))
    rows = np.arange(len(z))
    when = np.where(hit, ends[rows, at], rounds)
    money = np.where(hit, won[rows, at], won[:, -1])
    return hit, when, money


def edge_table(dealt=DEALT):
    """player edge at each true count, from the 40 million round run behind the sit-down chart"""
    data = json.loads(pathlib.Path("docs/data/wonging.json").read_text())
    by = next(d for d in data["depths"] if abs(d["dealt"] - dealt) < 1e-9)["by_count"]
    return np.array(by["total"]) / np.maximum(np.array(by["count"]), 1), data["counts"][0]


def gather(players, seed, pool, rounds=HORIZON, batch=125):
    edge, lowest = edge_table()
    sizes = shares(players, max(1, players // batch))
    jobs = [(n, rounds, seed + j, edge, lowest) for j, n in enumerate(sizes)]
    parts = pool.map(watch, jobs)
    out = {"ends": np.vstack([p["ends"] for p in parts]), "styles": {}}
    for name in parts[0]["styles"]:
        got = [p["styles"][name] for p in parts]
        out["styles"][name] = {k: (np.vstack([g[k] for g in got]) if isinstance(got[0][k], np.ndarray)
                                   else sum(g[k] for g in got)) for k in got[0]}
    return out


def summarise(main, fresh, players, rounds=HORIZON):
    dealt = players * rounds
    lines = {cam: alarm_line([main["styles"][k][cam] for k, _ in ORDINARY]) for cam in ("table", "bets")}
    rows = []
    for kind, group in (("counter", COUNTERS), ("ordinary", ORDINARY)):
        for key, name in group:
            s = main["styles"][key]
            per_round = s["sum_won"] / dealt
            row = {"key": key, "name": name, "kind": kind,
                   "per_100_dealt": per_round * 100, "per_100_from_cards": s["sum_cards"] / dealt * 100,
                   "share_played": s["played"] / dealt, "average_bet": s["sum_bet"] / s["played"]}
            for cam, line in lines.items():
                # ordinary gamblers are checked on fresh cards, not the ones that set the line
                src = fresh if kind == "ordinary" else main
                st = src["styles"][key]
                hit, when, money = caught(st[cam], src["ends"], st["won"], line, rounds)
                row[cam] = {"flagged": float(hit.mean()),
                            "median_rounds": float(np.median(when)) if hit.mean() > 0.5 else None,
                            "rounds_95": float(np.quantile(when, 0.95)) if hit.mean() > 0.95 else None,
                            "won_before": float(money.mean()),
                            "won_before_se": float(money.std() / len(money) ** 0.5)}
            rows.append(row)
    return lines, rows


def score_at(z, ends, when):
    """each player's score after the last shoe they had finished by round `when`"""
    last = (ends <= when).sum(1) - 1
    got = z[np.arange(len(z)), np.maximum(last, 0)]
    return got[(last >= MIN_SHOES - 1) & (got > NEVER / 2)]


def trace(main, fresh, upto=2000, step=50):
    """the middle counter's score as the rounds go by, next to where the ordinary gamblers are"""
    grid = list(range(300, upto + 1, step))     # by round 300 everyone has finished 5 shoes
    middle = {f"{key} {cam}": [float(np.median(score_at(main["styles"][key][cam], main["ends"], g))) for g in grid]
              for key, cam in (("spread", "table"), ("streak", "table"), ("wong_flat", "table"),
                               ("wong_flat", "bets"))}
    crowd = [np.concatenate([score_at(fresh["styles"][k]["table"], fresh["ends"], g) for k, _ in ORDINARY])
             for g in grid]
    return {"rounds": grid, "middle": middle,
            "ordinary_low": [float(np.quantile(c, 0.01)) for c in crowd],
            "ordinary_high": [float(np.quantile(c, 0.99)) for c in crowd]}


def rounds_from_winnings(main, players, line, rounds=HORIZON):
    """how long the same casino would need if it only watched the 1 to 8 player's winnings.

    worked out by formula: the number of rounds at which their winnings are expected to sit
    `line` standard errors above what a non-counter making the same bets would get.
    """
    dealt = players * rounds
    s = main["styles"]["spread"]
    edge, _ = edge_table()
    data = json.loads(pathlib.Path("docs/data/wonging.json").read_text())
    by = next(d for d in data["depths"] if abs(d["dealt"] - DEALT) < 1e-9)["by_count"]
    house = sum(by["total"]) / sum(by["count"])                  # flat bettor's result per round
    gap = s["sum_won"] / dealt - house * s["sum_bet"] / dealt
    sd = (s["sum_sq"] / dealt) ** 0.5
    return float((line * sd / gap) ** 2)


def samples(main, line, keys, each=12, rounds=HORIZON):
    """a few real players of each style for the page: their score after every shoe"""
    out = {}
    for key in keys:
        z, ends = main["styles"][key]["table"], main["ends"]
        players = []
        for p in range(each):
            over = np.flatnonzero(z[p] > line)
            last = int(over[0]) if len(over) else int((ends[p] < rounds).sum()) - 1
            players.append({"caught": bool(len(over)),
                            "rounds": [int(v) for v in ends[p, MIN_SHOES - 1:last + 1]],
                            "score": [round(float(v), 2) for v in z[p, MIN_SHOES - 1:last + 1]]})
        out[key] = players
    return out


def main():
    players = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    with Pool(8) as pool:
        got = gather(players, 2600, pool)
        fresh = gather(players, 8800, pool)
    lines, rows = summarise(got, fresh, players)
    money_rounds = rounds_from_winnings(got, players, lines["table"])

    print(f"{players:,} players of each kind, {HORIZON:,} rounds each, {DEALT * DECKS:g} of {DECKS} decks dealt")
    print(f"alarm line: watching the table {lines['table']:.2f}, watching bets only {lines['bets']:.2f}")
    for r in rows:
        for cam in ("table", "bets"):
            c = r[cam]
            med = f"{c['median_rounds']:>6.0f}" if c["median_rounds"] else " never"
            print(f"  {r['name']:<40} {cam:<5} flagged {c['flagged']:6.1%}  median round {med}  "
                  f"won first {c['won_before']:+7.2f} (± {1.96 * c['won_before_se']:.2f})  "
                  f"{r['per_100_dealt']:+.3f} per 100 ({r['per_100_from_cards']:+.3f} from the cards)")
    print(f"from winnings alone: about {money_rounds:,.0f} rounds")

    result = {"decks": DECKS, "dealt": DEALT, "players": players, "rounds": HORIZON, "min_shoes": MIN_SHOES,
              "false_alarms": FALSE_ALARMS, "lines": lines, "rounds_from_winnings": money_rounds, "styles": rows,
              "trace": trace(got, fresh)}
    name = "surveillance.json" if players >= 4000 else "surveillance-quick.json"
    where = pathlib.Path("results" if players >= 4000 else "out")
    where.mkdir(exist_ok=True)
    (where / name).write_text(json.dumps(result, indent=1))
    if players >= 4000:
        result["samples"] = samples(got, lines["table"], ["spread", "streak", "wong_flat", "drift", "chase"])
        pathlib.Path("docs/data/surveillance.json").write_text(json.dumps(result, separators=(",", ":")))
    print("saved", where / name)


if __name__ == "__main__":
    main()
