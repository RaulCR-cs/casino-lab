# Probability casino lab

![Banner](assets/banner.png)

Side note: I made the banner above and the three posters further down in Blender, from this project's own numbers. No AI images.

Each experiment works out the answer in theory first, then simulates it to check.

```
pip install -r requirements.txt
python dice.py       # re-roll game, theory says EV 4.25
python kelly.py      # how much to bet with an edge, saves out/kelly.png
python blackjack.py  # full basic strategy (splits, surrender) vs copying the dealer, saves out/blackjack.png
python roulette.py   # martingale on red: theory vs simulation, saves out/roulette.png
python chart_blackjack.py  # redraws img/blackjack.png from the blackjack results (needs Playwright)
python counting.py   # Hi-Lo card counting in a real 6-deck shoe, saves out/counting.json
python chart_counting.py   # draws img/counting.png from the counting results (needs Playwright)
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/blackjack-dark.png">
  <img alt="Blackjack: average return per hand for four strategies, 3 million hands each" src="img/blackjack.png" width="600">
</picture>

Over 3 million hands each, full basic strategy loses 0.51% per hand (0.39% with late surrender). Copying the dealer loses 5.63%, about 11x faster. The Wizard of Odds house edge calculator gives 0.43% for the same rules with 8 decks, which is inside my margin of error.

## Card counting

blackjack.py uses an infinite deck, so counting cards can't help there. counting.py deals from a real 6-deck shoe and keeps the Hi-Lo count.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/counting-dark.png">
  <img alt="Blackjack player edge by Hi-Lo true count, 40 million rounds from a 6-deck shoe" src="img/counting.png" width="600">
</picture>

Over 40 million rounds, each +1 of true count was worth 0.54% to the player, close to the 0.5% rule of thumb in counting books. Betting 1 unit at low counts and up to 8 at high ones turned a 0.38% loss into a 0.23% gain on the money bet. It still takes about a million rounds before 95% of counters would be ahead.

Full results are in THEORY.md.

## Posters

![Kelly betting](assets/kelly.png)

![Roulette martingale](assets/roulette.png)

![Re-roll a die](assets/dice.png)

## Next steps
- [x] Card counting with a real 6-deck shoe and bet spreads (Dec 11)
- [ ] Change plays at high counts (insurance at +3, the main index plays) and measure what it adds
- [ ] Bankroll risk for a counter: Kelly sizing by true count, chance of going broke

## Done on Dec 11
- [x] Added splits to blackjack and a new game (roulette martingale)
- [x] Checked the -0.51% blackjack figure against a published house edge calculator (Wizard of Odds, see THEORY.md)
