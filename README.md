# Probability casino lab

[![tests](https://github.com/RaulCR-cs/casino-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/RaulCR-cs/casino-lab/actions/workflows/tests.yml)

![Banner](assets/banner.png)

Side note: I made the banner above and the three posters further down in Blender, from this project's own numbers. No AI images.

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
blackjack.py, counting.py, indexes.py, bankroll.py   the blackjack simulations, in the order they build on each other
dice.py, kelly.py, roulette.py   smaller experiments
chart_*.py       draw the README charts from saved results
docs/            the interactive page (served by GitHub Pages) and its data
tests/           unit tests, run on every push
assets/          charts, posters and screenshots used here
THEORY.md        the maths and full results for every experiment
```
Simulation output goes to out/, which isn't committed.

## Next steps
- [x] Card counting with a real 6-deck shoe and bet spreads (Dec 11)
- [x] Index plays at high counts: insurance at +3, the Illustrious 18 and Fab 4 (Dec 12)
- [x] Bankroll risk for a counter: Kelly sizing by true count, chance of going broke (Dec 12)
- [x] An interactive page for the results (Dec 12)
- [ ] Casinos that shuffle early (worse penetration)

## Done on Dec 11
- [x] Added splits to blackjack and a new game (roulette martingale)
- [x] Checked the -0.51% blackjack figure against a published house edge calculator (Wizard of Odds, see THEORY.md)
