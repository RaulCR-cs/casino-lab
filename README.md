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
python wonging.py    # which true count a back-counter should sit down at, saves out/wonging.json
python chart_wonging.py      # draws assets/wonging.png from those results (needs Playwright)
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

## When to sit down

The back-counter above wins more per dollar, but the rounds they only watch still take time. wonging.py scores every choice per round dealt, played or not, for sit-down counts from "every round" up to +4 at each cut card depth.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/wonging-dark.png">
  <img alt="Units won per 100 rounds dealt for six sit-down counts at four cut card depths. Sitting down at true count +1 is best at every depth." src="assets/wonging.png" width="600">
</picture>

Sitting down at +1 came out best at every depth. At 4.5 decks it makes 0.99 units per 100 rounds dealt, three times the 0.33 from playing every round, and 95% of counters are ahead after about 68,000 rounds instead of 877,000. Waiting for +4 earns more per dollar (+2.64% against +1.67%) but plays only 4.6% of rounds, so the total drops to 0.62. Rounds at a true count between 0 and +1 lost about 0.1% at every depth, which is why +1 edges out 0.

Even the halfway shuffle that beat the every-round counter leaves a back-counter 0.39 units per 100 rounds dealt. The interactive page has the same numbers with buttons for the depth and the sit-down count.

Full results are in THEORY.md.

## Interactive page

The [interactive page](https://raulcr-cs.github.io/casino-lab/) ([source](docs/index.html)) has the count chart, a sit-down chart you can switch between shoe depths, a bankroll calculator and a Kelly playground where you can watch 100 players bet on a biased coin. It reads the JSON results from the simulations, and it's plain HTML and JavaScript with no libraries.

<img alt="The bankroll calculator on the interactive page" src="assets/page-bankroll.png" width="600">

## Posters

![Kelly betting](assets/kelly.png)

![Roulette martingale](assets/roulette.png)

![Re-roll a die](assets/dice.png)

## Project layout
```
blackjack.py, counting.py, indexes.py, bankroll.py, penetration.py, wonging.py   the blackjack simulations, in the order they build on each other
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
- [x] Which count to sit down at, scored per round dealt so watching costs time too, with buttons on the page (Dec 15)
- [ ] Table hopping: a back-counter who watches two or three tables and walks to whichever count is highest
- [ ] The best-case counter: index plays, 5 decks dealt and sitting down at +1 together, with its risk of ruin

## Done on Dec 11
- [x] Added splits to blackjack and a new game (roulette martingale)
- [x] Checked the -0.51% blackjack figure against a published house edge calculator (Wizard of Odds, see THEORY.md)
