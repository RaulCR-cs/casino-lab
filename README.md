# Blackjack, roulette and dice simulations

[![tests](https://github.com/RaulCR-cs/casino-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/RaulCR-cs/casino-lab/actions/workflows/tests.yml)

![Blackjack results from the interactive page](assets/blackjack-page.png)

I made the chip stacks and the three posters in Blender using the simulation results.

Each experiment works out the answer in theory first, then simulates it to check.

```
pip install -r requirements.txt
python dice.py       # re-roll game, the maths says you average 4.25
python kelly.py      # how much to bet with an edge, saves out/kelly.png
python blackjack.py  # full basic strategy (splits, surrender) vs copying the dealer, saves out/blackjack.png
python roulette.py   # double your bet on red after every loss: theory vs simulation, saves out/roulette.png
python chart_blackjack.py  # redraws assets/blackjack.png from results/blackjack.json (needs Playwright)
python counting.py   # Hi-Lo card counting in a real 6-deck shoe, saves out/counting.json
python chart_counting.py   # draws assets/counting.png from the counting results (needs Playwright)
python indexes.py    # what changing a few plays at high counts adds, saves out/indexes.json
python bankroll.py   # how much to bet at each count and the chance of going broke, saves out/bankroll.json
python penetration.py      # the same counter when the casino shuffles early, saves results/penetration.json
python chart_penetration.py  # draws assets/penetration.png from those results (needs Playwright)
python wonging.py    # which count to sit down at, saves out/wonging.json
python chart_wonging.py      # draws assets/wonging.png from those results (needs Playwright)
python hopping.py    # watching 2 or 3 tables, saves results/hopping.json
python chart_hopping.py      # draws assets/hopping.png from those results
python everything.py   # all of it at once and the chance of going broke, saves results/everything.json
python readme_numbers.py     # prints the simulation results quoted here, from the saved files
python -m unittest discover -s tests -t .
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/blackjack-dark.png">
  <img alt="Blackjack: average return per hand for four strategies, 3 million hands each" src="assets/blackjack.png" width="600">
</picture>

Over 3 million hands each, full basic strategy loses 0.51% of the first bet per hand (0.39% with late surrender). Copying the dealer loses 5.63%, about 11 times faster. The Wizard of Odds house edge calculator gives 0.43% for the same rules with 8 decks, which is inside my margin of error.

## Card counting

blackjack.py uses an infinite deck, so counting cards can't help there. counting.py deals from a real 6-deck shoe and keeps the Hi-Lo count.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/counting-dark.png">
  <img alt="Blackjack player edge by Hi-Lo true count, 40 million rounds from a 6-deck shoe" src="assets/counting.png" width="600">
</picture>

Over 40 million rounds, each +1 on the true count (the count divided by the decks left) was worth 0.54% to the player, close to the 0.5% rule of thumb in counting books. Betting 1 unit at low counts and up to 8 at high ones turned a 0.38% loss into a 0.23% gain. Those are shares of the starting bets, so extra money put out on doubles and splits isn't counted in the total. It still takes about a million rounds before 95% of counters would be ahead.

Changing a few plays when the count is high (the famous list is called the Illustrious 18) added another 0.20%. You need a lot of money behind you though. Even with 1,000 minimum bets in the bank, the formula gives a 17% chance you go broke at some point if you play forever. In the sim, which stops after 100,000 rounds, 3.3% did.

## When the casino shuffles early

The dealer's cut card decides how much of the shoe gets dealt before they shuffle. I ran the same counter with the cut at 3, 4, 4.5 and 5 decks out of 6.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/penetration-dark.png">
  <img alt="Counter's edge at four cut card depths, for a player who plays every round and one who only sits in at true count +1 or more" src="assets/penetration.png" width="600">
</picture>

Shuffling at the halfway mark is enough to beat this counter, the edge drops to -0.15%. Dealing 5 decks instead of 4.5 almost doubles it (+0.28% to +0.48%). Big counts only show up late in the shoe, so a count of +4 or more comes up in 6.3% of rounds at 5 decks and only 1.2% at 3.

A counter who just watches and only sits down at +1 or higher stays ahead even when they shuffle at halfway, but only plays about one round in five.

## When to sit down

Only sitting down at good counts wins more per dollar, but you spend most of the night standing around watching. So wonging.py scores it per round dealt, whether you played it or not.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/wonging-dark.png">
  <img alt="Units won per 100 rounds dealt for six sit-down counts at four cut card depths. Sitting down at true count +1 is best at every depth." src="assets/wonging.png" width="600">
</picture>

Sitting down at +1 came out best at every depth. At 4.5 decks that's 0.99 units per 100 rounds dealt, three times what playing every round makes (0.32). Waiting for +4 wins more per dollar, but you only play 4.6% of rounds so the total drops to 0.62.

Even with the halfway shuffle, a counter who waits for good counts still makes 0.39 units per 100 rounds. The interactive page has buttons to try each depth and sit-down count.

## Walking between tables

A counter doesn't have to stick to one table. hopping.py lets them watch up to three and walk to whichever count is highest.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hopping-dark.png">
  <img alt="Units won per 100 rounds for a counter watching one, two or three tables, at four cut card depths. Every line goes up with more tables." src="assets/hopping.png" width="600">
</picture>

At 4.5 decks one table makes 0.99 units per 100 rounds, two make 1.87 and three make 2.67. With three tables you're playing 60% of the time instead of 27%. This is the best case: walking takes no time and you never lose a count.

## Everything at once

The last run puts it together: a deep shoe, the changed plays and only sitting down at +1. At 5 of 6 decks that counter makes 1.80 units per 100 rounds dealt, about two and a half times what plain counting makes playing every round (0.73). With 500 minimum bets behind them they went broke 0.5% of the time in 100,000 rounds, against 14.6% for the plain counter.

Full results are in THEORY.md.

## Interactive page

The [interactive page](https://raulcr-cs.github.io/casino-lab/) ([source](docs/index.html)) has the count chart, a sit-down chart you can switch between shoe depths, a bankroll calculator and a Kelly playground where you can watch 100 players bet on a biased coin. It reads the JSON results from the simulations, and it's plain HTML and JavaScript with no libraries. You can also practice keeping the count: 20 cards flash by and you say where you ended up.

<img alt="The bankroll calculator on the interactive page" src="assets/page-bankroll.png" width="600">

## Posters

![Kelly betting](assets/kelly.png)

![Roulette martingale](assets/roulette.png)

![Re-roll a die](assets/dice.png)

## Project layout
```
blackjack.py, counting.py, indexes.py, bankroll.py, penetration.py, wonging.py, hopping.py, everything.py   the blackjack simulations, in the order they build on each other
dice.py, kelly.py, roulette.py   smaller experiments
chart_*.py       draw the README charts from saved results
readme_numbers.py   prints the simulation results quoted here, and the tests fail if one stops matching
results/         the saved blackjack and early shuffle results
docs/            the interactive page, its JSON results and the link preview
docs/trainer.js  the count practice on the page
docs/*.webp      smaller copies of the Blender banner and the three posters for the page
tests/           unit tests, run on every push
assets/          charts, posters and screenshots, including blackjack-page.png
THEORY.md        the maths and full results for every experiment
```
Other simulation output goes to out/, which isn't committed.

## Next steps
- [x] Card counting with a real 6-deck shoe and bet spreads (Dec 11)
- [x] Changing plays at high counts (Dec 12)
- [x] How big a bankroll a counter needs (Dec 12)
- [x] An interactive page for the results (Dec 12)
- [x] Casinos that shuffle early, and only sitting down at good counts as the answer (Dec 12)
- [x] Which count to sit down at, with buttons on the page (Dec 15)
- [x] Table hopping: a counter who watches two or three tables and walks to whichever count is highest (Dec 23)
- [x] Everything at once: changed plays, a deep shoe and sitting down at +1, and how likely that counter is to go broke (Dec 23)

## Done on Dec 11
- [x] Added splits to blackjack and a new game (roulette martingale)
- [x] Checked the -0.51% blackjack figure against a published house edge calculator (Wizard of Odds, see THEORY.md)
