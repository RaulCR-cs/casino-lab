# Probability casino lab

![Banner](assets/banner.png)

Side note: I made the banner above in Blender, from this project's own numbers. No AI images.

Each experiment works out the answer in theory first, then simulates it to check.

```
pip install -r requirements.txt
python dice.py       # re-roll game, theory says EV 4.25
python kelly.py      # how much to bet with an edge, saves out/kelly.png
python blackjack.py  # full basic strategy (splits, surrender) vs copying the dealer, saves out/blackjack.png
python roulette.py   # martingale on red: theory vs simulation, saves out/roulette.png
python chart_blackjack.py  # redraws img/blackjack.png from the blackjack results (needs Playwright)
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/blackjack-dark.png">
  <img alt="Blackjack: average return per hand for four strategies, 3 million hands each" src="img/blackjack.png" width="600">
</picture>

Over 3 million hands each, full basic strategy loses 0.51% per hand (0.39% with late surrender). Copying the dealer loses 5.63%, about 11x faster. The Wizard of Odds house edge calculator gives 0.43% for the same rules with 8 decks, which is inside my margin of error.

Full results are in THEORY.md.

## Posters

![Kelly betting](assets/kelly.png)

![Roulette martingale](assets/roulette.png)

![Re-roll a die](assets/dice.png)

Side note: I made these posters in Blender, from the numbers in THEORY.md. No AI images.

## Next steps
- [x] Add splits to blackjack and a new game (roulette martingale), both done Dec 11
- [x] Check the -0.51% blackjack figure against a published house edge calculator (Wizard of Odds, see THEORY.md)
