"""prints the simulation results the README quotes, worked out from the saved files.

tests/test_readme.py fails if one of these isn't in the README any more, so after rerunning
a simulation, run this and fix the README.

  python readme_numbers.py
"""
import json
import pathlib

HERE = pathlib.Path(__file__).parent


def load(path):
    return json.loads((HERE / path).read_text())


def quotes():
    """bits of README sentences, numbers filled in"""
    hands = load("results/blackjack.json")
    lose = {r["name"]: -r["mean"] for r in hands["results"]}
    basic, copy = lose["full basic, no surrender"], lose["copy the dealer"]
    count, index, bank = (load(f"docs/data/{n}.json") for n in ("counting", "indexes", "bankroll"))
    cut = {d["decks_dealt"]: d for d in load("results/penetration.json")["depths"]}
    sit = {d["decks_dealt"]: {e["entry"]: e for e in d["entries"]} for d in load("docs/data/wonging.json")["depths"]}
    hop = {d["decks_dealt"]: [t["entries"][2] for t in d["tables"]] for d in load("results/hopping.json")["depths"]}
    one, two, three = hop[4.5]          # sit down at +1 with 1, 2 and 3 tables
    broke = next(r for r in bank["ruin"] if r["bankroll"] == 1000)

    full = {d["decks_dealt"]: {w["name"]: w for w in d["ways"]} for d in load("results/everything.json")["depths"]}
    best = full[5.0]["index plays, sit down at +1"]
    plain = full[5.0]["basic strategy, every round"]

    def broke_with(way, units):
        return next(r["sim_100k"] for r in way["ruin"] if r["bankroll"] == units)

    def edge(decks):
        return f"{cut[decks]['spread']['per_unit_bet_pct']:+.2f}%"

    watched = load("results/surveillance.json")
    seen = {r["key"]: r for r in watched["styles"]}

    def half_by(key):
        return f"{seen[key]['table']['median_rounds']:.0f}"

    return [
        f"Half the counters betting 1 to 8 are flagged within {half_by('spread')} rounds. Judging the same players on "
        f"their winnings alone would take about {round(watched['rounds_from_winnings'], -5):,.0f} rounds.",
        f"Betting only 1 to 2 got caught sooner ({half_by('small')} rounds) and lost money.",
        f"pushed it to {half_by('streak')} rounds, and making 1 bet in 10 random pushed it to {half_by('cover')} while "
        f"cutting earnings from {seen['spread']['per_100_dealt']:.2f} to {seen['cover']['per_100_dealt']:.2f} units per 100 rounds.",
        f"half are flagged by round {half_by('wong_flat')}.",
        f"At 5 of 6 decks that counter makes {best['per_100_dealt']:.2f} units per 100 rounds dealt",
        f"what plain counting makes playing every round ({plain['per_100_dealt']:.2f})",
        f"With 500 minimum bets behind them they went broke {broke_with(best, 500):.2%} of the time in 100,000 rounds, "
        f"against {broke_with(plain, 500):.1%} for the plain counter.",
        f"Over {hands['hands'] // 10**6} million hands each, full basic strategy loses {basic:.2f}% of the first bet "
        f"per hand ({lose['full basic + surrender']:.2f}% with late surrender).",
        f"Copying the dealer loses {copy:.2f}%, about {copy / basic:.0f} times faster.",
        f"Over {count['rounds'] // 10**6} million rounds, each +1 on the true count (the count divided by the decks left) "
        f"was worth {count['fit']['slope']:.2f}% to the player",
        f"turned a {-count['spreads']['1-1']['per_unit_bet_pct']:.2f}% loss into a "
        f"{count['spreads']['1-8']['per_unit_bet_pct']:.2f}% gain.",
        f"added another {index['spreads']['1-8']['gain_pct_of_money_bet']:.2f}%.",
        f"the formula gives a {broke['formula_forever']:.0%} chance you go broke",
        f"which stops after 100,000 rounds, {broke['sim_100k']:.1%} did.",
        f"the edge drops to {edge(3)}.",
        f"almost doubles it ({edge(4.5)} to {edge(5)}).",
        f"a count of +4 or more comes up in {cut[5]['share_tc_plus4']:.1%} of rounds at 5 decks and only "
        f"{cut[3]['share_tc_plus4']:.1%} at 3.",
        f"At 4.5 decks that's {sit[4.5][1]['per_100_dealt']:.2f} units per 100 rounds dealt, three times what "
        f"playing every round makes ({sit[4.5][None]['per_100_dealt']:.2f}).",
        f"you only play {sit[4.5][4]['share_played']:.1%} of rounds so the total drops to {sit[4.5][4]['per_100_dealt']:.2f}.",
        f"still makes {sit[3][1]['per_100_dealt']:.2f} units per 100 rounds.",
        f"one table makes {one['per_100_dealt']:.2f} units per 100 rounds, two make {two['per_100_dealt']:.2f} "
        f"and three make {three['per_100_dealt']:.2f}.",
        f"With three tables you're playing {three['share_played']:.0%} of the time instead of {one['share_played']:.0%}.",
    ]


def claims():
    """things the README says in words, as (what it says, still true?)"""
    basic = next(r for r in load("results/blackjack.json")["results"] if r["name"] == "full basic, no surrender")
    count = load("docs/data/counting.json")
    cut = {d["decks_dealt"]: d for d in load("results/penetration.json")["depths"]}
    sit = {d["decks_dealt"]: {e["entry"]: e for e in d["entries"]} for d in load("docs/data/wonging.json")["depths"]}
    mid = sit[4.5]
    deep = {w["name"]: w for w in load("results/everything.json")["depths"][1]["ways"]}
    best, plain = deep["index plays, sit down at +1"], deep["basic strategy, every round"]
    seen = {r["key"]: r for r in load("results/surveillance.json")["styles"]}
    spread, small = seen["spread"], seen["small"]
    return [
        ("betting 1 to 2 gets caught sooner and loses money",
         small["table"]["median_rounds"] < spread["table"]["median_rounds"] and small["per_100_dealt"] < 0),
        ("a casino that only looks at bet sizes has nothing to see on the flat player",
         seen["wong_flat"]["bets"]["flagged"] == 0),
        ("no kind of gambler who doesn't count crosses the line more than 1 time in 100",
         all(r[cam]["flagged"] <= 0.01 for r in seen.values() if r["kind"] == "ordinary" for cam in ("table", "bets"))),
        ("the calculator's 0.43% is inside my margin of error", abs(-basic["mean"] - 0.43) < basic["ci95"]),
        ("about a million rounds before 95% of counters are ahead",
         0.9e6 < count["spreads"]["1-8"]["rounds_to_95pct_ahead"] < 1.1e6),
        ("sitting down at +1 stays ahead even with the halfway shuffle", cut[3]["wong"]["per_unit_bet_pct"] > 0),
        ("and plays about one round in five", 0.18 < cut[3]["wong"]["share_played"] < 0.22),
        ("sitting down at +1 is best at every depth",
         all(max(d.values(), key=lambda e: e["per_100_dealt"])["entry"] == 1 for d in sit.values())),
        ("three times what playing every round makes", 2.75 < mid[1]["per_100_dealt"] / mid[None]["per_100_dealt"] < 3.25),
        ("walking between shoes agrees with the worked out numbers", all(
            abs(w["per_100_dealt"] - d["entries"][2]["per_100_dealt"]) < w["per_100_dealt_ci95"]
            for hop in [load("results/hopping.json")]
            for w, d in zip(hop["walked"]["tables"], next(x for x in hop["depths"] if x["dealt"] == 0.75)["tables"]))),
        ("all of it at once makes about two and a half times plain counting",
         2.25 < best["per_100_dealt"] / plain["per_100_dealt"] < 2.75),
        ("waiting for +4 wins more per dollar", mid[4]["per_unit_bet_pct"] > mid[1]["per_unit_bet_pct"]),
    ]


if __name__ == "__main__":
    print("In the README, word for word:")
    for q in quotes():
        print("  " + q)
    print("\nSaid in words:")
    for text, ok in claims():
        print(f"  {'yes' if ok else 'NO '}  {text}")
