# Probability casino lab

Each experiment: work out the answer in theory first, then simulate it to check.

```
pip install -r requirements.txt
python dice.py       # re-roll game, theory says EV 4.25
python kelly.py      # how much to bet with an edge, saves out/kelly.png
python blackjack.py  # full basic strategy (splits, surrender) vs copying the dealer, saves out/blackjack.png
python roulette.py   # martingale on red: theory vs simulation, saves out/roulette.png
```

![Blackjack: 3 million hands per strategy](img/blackjack.png)

Over 3 million hands each, full basic strategy loses 0.51% per hand (0.39% with late surrender). Copying the dealer loses 5.63%, about 11x faster.

Full results: THEORY.md

## Next steps
- [ ] Write the theory for each one in your own words (this is interview prep)
- [x] Add splits to blackjack, or a new game (craps, roulette martingale): did both on Dec 11
- [ ] Week 7 post: one result + one chart
