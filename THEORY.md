# Theory vs simulation (run on Dec 10, 2026)

Rewrite each of these in your own words before posting. That's the interview practice.

## 1. Re-roll a die once
- If you keep the first roll when it's 4 or more: half the time you keep a 4, 5 or 6 (average 5), half the time you re-roll (average 3.5).
- Expected value = 0.5 x 5 + 0.5 x 3.5 = **4.25**.
- Simulation (1 million games): keep-if-4+ gave **4.2524**. Every other threshold was worse.
- Interview follow-up: what if you get two re-rolls? (Work backwards from the last roll.)

## 2. Kelly betting
- Win 55% of the time, even-money payout. Kelly fraction = p - (1 - p) = 2p - 1 = **10%** of your bankroll.
- Simulation (2,000 people, 1,000 bets each), median bankroll at the end:

| Bet size | Median result | Ended below start |
|---|---|---|
| 2% | x6.05 | 0.1% |
| 5% | x42.63 | 0.9% |
| 10% (Kelly) | x182.92 | 6.5% |
| 20% | x0.87 | 50.5% |
| 30% | x0.00 | 95.1% |

- Lesson: even with an edge, betting too big loses. 20% (double Kelly) roughly broke even, 30% wiped people out.

## 3. Blackjack (updated Dec 11, 2026)
- Rules now: infinite deck, dealer stands on all 17s, blackjack pays 3:2, dealer checks for blackjack first, double on any two cards (also after splitting), split up to 4 hands, split aces get one card each. Surrender is optional.
- 3,000,000 hands each, average return per hand:
  - full basic strategy + surrender: **-0.39%** (± 0.13%)
  - full basic strategy, no surrender: **-0.51%** (± 0.13%)
  - simplified strategy from Dec 10 (no splits, no soft doubles): **-1.29%** (± 0.12%)
  - copy the dealer (hit under 17): **-5.63%** (± 0.11%)
- Copying the dealer loses about 11x faster than full basic strategy.
- Why copying the dealer is bad: you bust first, and a bust loses even if the dealer busts later.
- Correction to Dec 10: the old code let a 3-card 21 tie with a dealer blackjack (it should lose). That bug was worth about +0.5%, which is why the old run showed -0.75% for the simplified strategy. Rerunning the old code with 2 million hands gave -0.88% and -0.76%; the fixed code gives -1.29%.
- Check against a published number: [look up the house edge for these rules in the Wizard of Odds house edge calculator and compare with -0.51%]. I didn't find an infinite-deck figure online tonight.

## 4. Roulette martingale
- Bet 1 on red, double after each loss, back to 1 after a win. European wheel: red wins 18/37.
- Start with 1,023 units (covers 10 bets in a row: 1+2+...+512). Goal: +100, then stop. Ten losses in a row ends the session.
- Theory:
  - Lose 10 in a row: (19/37)^10 = **0.00128** (1 in 784).
  - Reach +100 means 100 cycles without that happening: (1 - 0.00128)^100 = **88.0%**.
  - Expected profit per session: **-28.71 units**. Expected total bet: 1,062.3 units. Ratio: **-2.703%**, the same as the house edge on a single bet (1/37). Doubling doesn't change the edge; it only changes the shape: lots of small wins, rare big losses.
- Simulation (200,000 sessions, 38.6 million spins):
  - reached +100: **87.9%** (± 0.14%)
  - average profit: **-29.85 units** (± 1.54)
  - profit / total bet: **-2.81%**
  - every losing session lost between 924 and 1,023 units.
- Interview follow-up: why can't any betting system beat a game where every bet has negative EV? (Each bet loses 2.7% on average, so the total loses 2.7% of everything you bet, however you size them.)

Charts: `out/kelly.png`, `out/blackjack.png`, `out/roulette.png`. Post idea (week 7): "Copying the dealer at blackjack loses about 11x faster than basic strategy." Or: "A martingale wins 88% of nights and still loses 2.7% of every dollar bet."
