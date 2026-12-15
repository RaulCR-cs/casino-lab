# Blackjack, roulette and dice simulations

[![tests](https://github.com/RaulCR-cs/casino-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/RaulCR-cs/casino-lab/actions/workflows/tests.yml)

![Blackjack results from the interactive page](assets/blackjack-page.png)

I made the chip stacks and the three posters in Blender using the simulation results.

Each experiment works out the answer in theory first, then simulates it to check.

```
pip install -r requirements.txt
python dice.py       # re-roll game, theory says EV 4.25
python kelly.py      # how much to bet with an edge, saves out/kelly.png
python blackjack.py  # full basic strategy (splits, surrender) vs copying the dealer, saves out/blackjack.png
python roulette.py   # martingale on red: theory vs simulation, saves out/roulette.png
python chart_blackjack.py  # redraws assets/blackjack.png from the blackjack results (needs Playwright)
python counting.py   # Hi-Lo card counting in a real 6-deck shoe, saves out/counting.json
python chart_counting.py   # draws assets/counting.png from the counting results (needs Playwright)
python indexes.py    # what the Illustrious 18 and Fab 4 add, saves out/indexes.json
python bankroll.py   # Kelly bet by count and risk of ruin, saves out/bankroll.json
python penetration.py      # the same counter when the casino shuffles early, saves out/penetration.json
python chart_penetration.py  # draws assets/penetration.png from those results (needs Playwright)
python -m unittest discover -s tests -t .
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/blackjack-dark.png">
  <img alt="Blackjack: average return per hand for four strategies, 3 million hands each" src="assets/blackjack.png" width="600">
</picture>

Over 3 million hands each, full basic strategy loses 0.51% per hand (0.39% with late surrender). Copying the dealer loses 5.63%, about 11x faster. The Wizard of Odds house edge calculator gives 0.43% for the same rules with 8 decks, which is inside my margin of error.

## Card counting

blackjack.py uses an infinite deck, so counting cards can't help there. counting.py deals from a real 6-deck shoe and keeps the Hi-Lo count.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/counting-dark.png">
  <img alt="Blackjack player edge by Hi-Lo true count, 40 million rounds from a 6-deck shoe" src="assets/counting.png" width="600">
</picture>

Over 40 million rounds, each +1 of true count was worth 0.54% to the player, close to the 0.5% rule of thumb in counting books. Betting 1 unit at low counts and up to 8 at high ones turned a 0.38% loss into a 0.23% gain on the money bet. It still takes about a million rounds before 95% of counters would be ahead.

Changing a few plays by the count (Don Schlesinger's Illustrious 18 and the Fab 4 surrenders) added another 0.20% with the same spread, measured over 20 million paired rounds. A counter needs a big bankroll for this: with a 1 to 8 spread and 1,000 minimum bets, the textbook formula gives a 17% chance of going broke eventually.

## When the casino shuffles early

The dealer's cut card decides how much of the shoe gets dealt before a reshuffle. I ran the same counter (1 to 8 spread, no index plays) with the cut at 3, 4, 4.5 and 5 decks out of 6, 40 million rounds each.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/penetration-dark.png">
  <img alt="Counter's edge at four cut card depths, for a player who plays every round and one who only sits in at true count +1 or more" src="assets/penetration.png" width="600">
</picture>

Shuffling at the halfway mark is enough to beat this counter: the edge drops to -0.15% of the money bet. Dealing 5 decks instead of 4.5 almost doubles it, from +0.28% to +0.48%, and cuts the rounds before 95% of counters are ahead from about 650,000 to 250,000. Big counts only show up late in the shoe, so a true count of +4 or more comes up in 6.3% of rounds at 5 decks and 1.2% at 3.

A counter who watches and only sits down at +1 or higher stays ahead even in the halfway shoe (+1.04% of the money bet), but only gets to play about one round in five.

Full results are in THEORY.md.

## Interactive page

The [interactive page](https://raulcr-cs.github.io/casino-lab/) ([source](docs/index.html)) has the count chart, a bankroll calculator and a Kelly playground where you can watch 100 players bet on a biased coin. It reads the JSON results from the simulations, and it's plain HTML and JavaScript with no libraries.

<img alt="The bankroll calculator on the interactive page" src="assets/page-bankroll.png" width="600">

## Posters

![Kelly betting](assets/kelly.png)

![Roulette martingale](assets/roulette.png)

![Re-roll a die](assets/dice.png)

## Project layout
```
blackjack.py, counting.py, indexes.py, bankroll.py, penetration.py   the blackjack simulations, in the order they build on each other
dice.py, kelly.py, roulette.py   smaller experiments
chart_*.py       draw the README charts from saved results
docs/            the interactive page, its JSON results and the link preview
docs/*.webp      smaller copies of the Blender banner and the three posters for the page
tests/           unit tests, run on every push
assets/          charts, posters and screenshots, including blackjack-page.png
THEORY.md        the maths and full results for every experiment
```
Simulation output goes to out/, which isn't committed.

## Next steps
- [x] Card counting with a real 6-deck shoe and bet spreads (Dec 11)
- [x] Index plays at high counts: insurance at +3, the Illustrious 18 and Fab 4 (Dec 12)
- [x] Bankroll risk for a counter: Kelly sizing by true count, chance of going broke (Dec 12)
- [x] An interactive page for the results (Dec 12)
- [x] Casinos that shuffle early, and back-counting as the answer (Dec 12)

## Done on Dec 11
- [x] Added splits to blackjack and a new game (roulette martingale)
- [x] Checked the -0.51% blackjack figure against a published house edge calculator (Wizard of Odds, see THEORY.md)
