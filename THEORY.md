# Theory vs simulation (run on Dec 10, 2026)

## 1. Re-roll a die once
- If you keep the first roll when it's 4 or more: half the time you keep a 4, 5 or 6 (average 5), half the time you re-roll (average 3.5).
- Expected value = 0.5 x 5 + 0.5 x 3.5 = **4.25**.
- Simulation (1 million games): keep-if-4+ gave **4.2524**. Every other threshold was worse.
- Follow-up: what if you get two re-rolls? (Work backwards from the last roll.)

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
- Checked against the Wizard of Odds house edge calculator on Dec 11, 2026, with the same rules. It has no infinite-deck option, so I used 8 decks, its closest setting. For basic strategy with a continuous shuffler it gives a house edge of 0.433% without surrender and 0.357% with late surrender. My -0.51% and -0.39% are both within their ± 0.13% margins of those figures. An infinite deck should come out slightly worse for the player than 8 decks, which fits.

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
- Follow-up: why can't any betting system beat a game where every bet has negative EV? (Each bet loses 2.7% on average, so the total loses 2.7% of everything you bet, however you size them.)

## 5. Card counting in a 6-deck shoe (Dec 11, 2026)
- Why: section 3 uses an infinite deck, where every card is a fresh draw. That made me wonder what changes in a real shoe, which remembers what's been dealt.
- Setup: 6 decks, reshuffled after 75% is dealt, one player, same rules and full basic strategy with surrender as section 3. Hands are played the same way at every count. Only the bet changes.
- Hi-Lo count: +1 for 2 to 6, 0 for 7 to 9, -1 for 10s and aces. True count = running count / decks left. Rule of thumb from counting books: each +1 of true count is worth about +0.5% to the player.
- 40,000,000 rounds (`python counting.py 40000000`, output in out/counting.txt):
  - flat bet, 1 unit every round: **-0.38%** (± 0.035%). Same as the infinite deck's -0.39% within its ± 0.13%.
  - player edge by true count (rounded down, so +1 means 1.0 to 1.99):

| True count | Share of rounds | Player edge |
|---|---|---|
| -5 or lower | 4.8% | -3.79% (± 0.17) |
| -4 | 3.9% | -2.29% (± 0.18) |
| -3 | 6.8% | -1.69% (± 0.14) |
| -2 | 12.4% | -1.06% (± 0.10) |
| -1 | 19.0% | -0.71% (± 0.08) |
| 0 | 26.6% | -0.09% (± 0.07) |
| +1 | 11.8% | +0.54% (± 0.10) |
| +2 | 6.5% | +0.96% (± 0.14) |
| +3 | 3.7% | +1.50% (± 0.18) |
| +4 | 2.1% | +2.09% (± 0.24) |
| +5 | 1.2% | +2.50% (± 0.32) |
| +6 or higher | 1.4% | +3.22% (± 0.29) |

  - A straight line through the middle buckets gives edge = -0.36% + **0.54% per true count**, so the rule of thumb holds. The player is ahead from a true count of about +0.7, which happens in only 27% of rounds.
- Bet spreads: bet 1 unit up to a true count of +1, then 1 unit per count up to a cap. Bet size doesn't change the cards, so all spreads are scored on the same 40 million rounds.

| Spread | Average bet | Win per round | Share of money bet | Rounds until 95% of players are ahead |
|---|---|---|---|---|
| 1 to 1 (flat) | 1.00 | -0.0038 units | -0.38% | never |
| 1 to 4 | 1.28 | +0.0015 (± 0.0005) | +0.11% | 3.5 million |
| 1 to 8 | 1.33 | +0.0031 (± 0.0006) | +0.23% | 1.0 million |
| 1 to 12 | 1.33 | +0.0032 (± 0.0006) | +0.24% | 0.9 million |

- So counting works: a 1 to 8 spread turns -0.38% into +0.23% of the money bet. The edge is tiny next to the swings, though. It takes about a million rounds before 95% of counters would be ahead. At 100 rounds an hour (my assumption, not measured) that's 10,000 hours of play.
- Going from 1 to 8 up to 1 to 12 barely helps, because a true count of +9 or more almost never comes up.
- Casinos that shuffle early are in section 8. Index plays and bankroll risk are in sections 6 and 7.

## 6. Index plays (Dec 12, 2026)
- Why: section 5 only changes the bet. Counters also change a few plays when the count says so. The best known list is Don Schlesinger's Illustrious 18 (insurance at +3 or more, standing on 16 vs 10 at 0 or more, and so on) plus the Fab 4 surrenders.
- Setup: indexes.py plays every round twice from the same point in the shoe, once with basic strategy and once with the index plays, and the shoe carries on from where the index version left it. Both versions see the same cards until a deviation changes things, so the difference between them is far less noisy than two separate runs. The count for each decision leaves out the dealer's hole card, since a player can't see it.
- 20,000,000 rounds (`python indexes.py 20000000`, output in out/indexes.txt). The index plays changed the result in 3.3% of rounds.

| Betting | Gain per round from the index plays | Share of money bet |
|---|---|---|
| flat, 1 unit | +0.0010 units (± 0.0001) | +0.10% |
| spread 1 to 8 | +0.0026 units (± 0.0003) | +0.20% |

- With a 1 to 8 spread that nearly doubles the counter's edge, from +0.23% to about +0.43% of the money bet. The gain is bigger with a spread because most index plays fire at high counts, when the big bets are out.

## 7. Bankroll: Kelly bets and risk of ruin (Dec 12, 2026)
- Kelly says bet edge / variance. A blackjack hand has a variance of about 1.3 (doubles and splits put more money out), measured per count in bankroll.py. Edges are the 40 million round figures from section 5.

| True count | Edge | Full Kelly (% of bankroll) | Half Kelly |
|---|---|---|---|
| +1 | +0.54% | 0.42% | 0.21% |
| +2 | +0.96% | 0.76% | 0.38% |
| +3 | +1.50% | 1.20% | 0.60% |
| +4 | +2.09% | 1.67% | 0.84% |
| +5 | +2.50% | 2.03% | 1.02% |
| +6 or higher | +3.22% | 2.66% | 1.33% |

- So with $10,000 and half Kelly you'd bet about $60 at +3. At 0 or below there's no edge and Kelly says don't bet, so a counter bets the table minimum or leaves.
- Risk of ruin with a 1 to 8 spread (+0.0031 units per round, variance 3.43). The formula is for playing forever. The simulation plays 2,000 bankrolls for 100,000 rounds each, drawing rounds at random from 4 million simulated ones, shifted to the 40 million round average.

| Bankroll (units) | Broke within 100,000 rounds (sim) | Broke ever (formula) |
|---|---|---|
| 100 | 78% | 84% |
| 250 | 51% | 64% |
| 500 | 23% | 41% |
| 1,000 | 3.3% | 17% |
| 2,000 | 0% | 2.8% |

- With this spread, 1,000 units (1,000 minimum bets) still leaves a 17% chance of going broke eventually, and 2,000 units brings it under 3%. After 100,000 rounds, 31% of players are still behind.

## 8. Shuffling early (Dec 12, 2026)
- Why: section 5 deals 75% of the shoe before shuffling, but the casino picks that number. High true counts need lots of cards gone (the running count gets divided by fewer decks left), so a shallow cut should take away the counter's best rounds.
- Setup: penetration.py, same counter as section 5 (Hi-Lo, full basic strategy with surrender, 1 to 8 spread, no index plays). Cut card at 3, 4, 4.5 and 5 decks out of 6. 40,000,000 rounds at each depth (`python penetration.py 40000000`, output in out/penetration.txt).
- Also scored: a back-counter who watches the table and only plays rounds at a true count of +1 or more (called wonging, after Stanford Wong). Same 1 to 8 bets on the rounds played.

| Decks dealt | Flat bet | True count +4 or more | 1 to 8 spread, share of money bet | Rounds until 95% ahead | Back-counter, share of money bet | Rounds the back-counter plays |
|---|---|---|---|---|---|---|
| 3 of 6 | -0.38% (± 0.035) | 1.2% | -0.15% (± 0.04) | never | +1.04% (± 0.09) | 20.8% |
| 4 of 6 | -0.35% | 3.2% | +0.10% (± 0.04) | 4.5 million | +1.47% (± 0.08) | 24.7% |
| 4.5 of 6 | -0.34% | 4.6% | +0.28% (± 0.04) | 650,000 | +1.74% (± 0.08) | 26.5% |
| 5 of 6 | -0.35% | 6.3% | +0.48% (± 0.05) | 250,000 | +2.00% (± 0.08) | 27.9% |

- The flat bet stays around -0.35% at every depth. A player who never changes the bet gets nothing from the count, so how deep the dealer goes doesn't matter to them.
- Shuffling at halfway turns the counter's +0.28% into -0.15%. Each extra deck dealt is worth more the deeper you go: about +0.25% from 3 to 4 decks and about +0.37% from 4 to 5.
- The back-counter's edge per dollar is much higher because they skip the rounds where the house is ahead. But at 3 decks they sit out four rounds in five, and a casino that spots someone joining only at good counts can stop them, which is why some tables have a "no mid-shoe entry" rule.
- The 4.5 deck row is the same setup as section 5 with different random seeds. Section 5 got +0.23% (± 0.04) and -0.38% flat; this run got +0.28% and -0.34%. Both gaps are inside the combined margin of error, so I've left section 5 as it was.

## 9. When to sit down (Dec 15, 2026)
- Why: in section 8 the back-counter made +1.04% to +2.00% of the money bet, far more than the counter who plays every round. But that's per dollar. The rounds they sit out still take time at the table, so it doesn't say who wins more for the hours put in.
- Setup: wonging.py, same counter and the same four depths as section 8, new random seeds. 40,000,000 rounds per depth (`python wonging.py 40000000`, output in out/wonging.txt). Each choice is scored per round dealt, whether the counter plays it or only watches, so time at the table is the same for everyone. Sit-down counts tried: every round, then 0, +1, +2, +3 and +4 (true count rounded down).
- How: each worker adds up the rounds by true count (count of rounds, total result, total of squared results). The bet is the same within each group, so any sit-down count is scored exactly from those totals, and the page recomputes them live. A test checks the totals give the same answer as scoring round by round.

Units won per 100 rounds dealt (95% range about ± 0.02 to 0.06):

| Decks dealt | Every round | 0 or more | +1 or more | +2 or more | +3 or more | +4 or more |
|---|---|---|---|---|---|---|
| 3 of 6 | -0.15 | +0.35 | **+0.39** | +0.33 | +0.22 | +0.12 |
| 4 of 6 | +0.12 | +0.71 | **+0.73** | +0.67 | +0.53 | +0.40 |
| 4.5 of 6 | +0.33 | +0.96 | **+0.99** | +0.92 | +0.77 | +0.62 |
| 5 of 6 | +0.62 | +1.33 | **+1.35** | +1.28 | +1.14 | +0.99 |

Rounds dealt until 95% of counters are ahead:

| Decks dealt | Every round | +1 or more | +4 or more |
|---|---|---|---|
| 3 of 6 | never | 172,683 | 543,398 |
| 4 of 6 | 5,464,746 | 91,885 | 170,564 |
| 4.5 of 6 | 876,639 | 67,863 | 109,129 |
| 5 of 6 | 296,550 | 48,228 | 65,057 |

- Sitting down at +1 wins the most per round dealt at every depth, and it also gets 95% of counters ahead soonest. At 4.5 decks it makes 0.99 units per 100 rounds dealt against 0.33 for playing every round, three times as much, and needs about 68,000 rounds instead of 877,000.
- 0 and +1 are close (0.96 against 0.99 at 4.5 decks), so I measured the rounds with a true count between 0 and +1 on their own. With a 1 unit bet they lost 0.14% (± 0.06) at 3 decks, 0.09% (± 0.07) at 4, 0.10% (± 0.07) at 4.5 and 0.10% (± 0.07) at 5. All four ranges stay below zero, so those rounds are worth skipping. This fits section 5, where the edge crossed zero at about +0.7.
- Waiting for a higher count raises the return on the money bet (+1.95% at +1 up to +2.94% at +4, with 5 decks) but the counter plays so few rounds that the total won drops, from 1.35 to 0.99 units per 100 rounds dealt.
- The halfway shuffle beat the counter who plays every round in section 8. A back-counter at that same table still makes 0.39 units per 100 rounds dealt, about what the every-round counter makes at 4.5 decks (0.33).
- Every-round and +1 rows here repeat section 8 with different seeds: 4.5 decks every round gives +0.24% of the money bet here against +0.28% there, and +1 or more gives +1.67% against +1.74%. Both gaps are inside the margin.
- What this leaves out: it watches one table, so a real back-counter who walks to another table when the count drops would see more good rounds per hour. It also assumes they can join any round, which a "no mid-shoe entry" table stops, and that a casino doesn't notice someone who only ever bets at good counts.

Charts: `assets/kelly.png`, `assets/blackjack.png`, `assets/counting.png`, `assets/roulette.png`, `assets/penetration.png`, `assets/wonging.png`, and the interactive page in `docs/`.
