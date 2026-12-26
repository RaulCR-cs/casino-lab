# Theory vs simulation (Dec 2026)

## 1. Re-roll a die once
- If you keep the first roll when it's 4 or more: half the time you keep a 4, 5 or 6 (average 5), half the time you re-roll (average 3.5).
- On average that's 0.5 x 5 + 0.5 x 3.5 = **4.25**.
- Simulation (1 million games): keep-if-4+ gave **4.2524**. Every other threshold was worse.
- Follow-up: what if you get two re-rolls? (Work backwards from the last roll.)

## 2. Kelly betting
- Win 55% of the time, even-money payout. Kelly says bet 2p - 1 = **10%** of your bankroll.
- Simulation (2,000 people, 1,000 bets each), median bankroll at the end:

| Bet size | Median result | Ended below start |
|---|---|---|
| 2% | x6.05 | 0.1% |
| 5% | x42.63 | 0.9% |
| 10% (Kelly) | x182.92 | 6.5% |
| 20% | x0.87 | 50.5% |
| 30% | x0.00 | 95.1% |

- Even with an edge, betting too big loses. 20% roughly broke even and 30% wiped people out.

## 3. Blackjack (updated Dec 11, 2026)
- Rules now: infinite deck, dealer stands on all 17s, blackjack pays 3:2, dealer checks for blackjack first, double on any two cards (also after splitting), split up to 4 hands, split aces get one card each. Surrender is optional.
- 3,000,000 hands each, average return per hand:
  - full basic strategy + surrender: **-0.39%** (± 0.13%)
  - full basic strategy, no surrender: **-0.51%** (± 0.13%)
  - simplified strategy from Dec 10 (no splits, no soft doubles): **-1.29%** (± 0.12%)
  - copy the dealer (hit under 17): **-5.63%** (± 0.11%)
- Copying the dealer loses about 11 times faster than full basic strategy.
- Why copying the dealer is bad: you bust first, and a bust loses even if the dealer busts later.
- Correction to Dec 10: the old code let a 3-card 21 tie with a dealer blackjack (it should lose). That bug was worth about +0.5%, which is why the old run showed -0.75% for the simplified strategy. Rerunning the old code with 2 million hands gave -0.88% and -0.76%; the fixed code gives -1.29%.
- Checked against the Wizard of Odds house edge calculator on Dec 11, 2026, with the same rules. It has no infinite deck option so I used 8 decks. It gives 0.433% without surrender and 0.357% with it, and my -0.51% and -0.39% are both within ± 0.13% of those. An infinite deck should be a bit worse for the player than 8 decks anyway.

## 4. Roulette martingale
- Bet 1 on red, double after each loss, back to 1 after a win. European wheel: red wins 18/37.
- Start with 1,023 units (covers 10 bets in a row: 1+2+...+512). Goal: +100, then stop. Ten losses in a row ends the session.
- Theory:
  - Lose 10 in a row: (19/37)^10 = **0.00128** (1 in 784).
  - Reach +100 means 100 cycles without that happening: (1 - 0.00128)^100 = **88.0%**.
  - Average profit per session: **-28.71 units** out of 1,062.3 bet, so **-2.703%**. That's the same house edge as a single bet (1/37). Doubling just changes the shape: lots of small wins, rare big losses.
- Simulation (200,000 sessions, 38.6 million spins):
  - reached +100: **87.9%** (± 0.14%)
  - average profit: **-29.85 units** (± 1.54)
  - profit / total bet: **-2.81%**
  - every losing session lost between 924 and 1,023 units.
- Follow-up: why can't any betting system beat this? Each bet loses 2.7% on average, so you lose 2.7% of everything you bet however you size them.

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

  - A line through the middle rows gives **0.54% per true count**, so the rule of thumb holds. The player's only ahead from about +0.7, and that's just 27% of rounds.
- Bet spreads: bet 1 unit up to a true count of +1, then 1 unit per count up to a cap. Bet size doesn't change the cards, so all spreads are scored on the same 40 million rounds.

| Spread | Average bet | Win per round | Share of starting bets | Rounds until 95% of players are ahead |
|---|---|---|---|---|
| 1 to 1 (flat) | 1.00 | -0.0038 units | -0.38% | never |
| 1 to 4 | 1.28 | +0.0015 (± 0.0005) | +0.11% | 3.5 million |
| 1 to 8 | 1.33 | +0.0031 (± 0.0006) | +0.23% | 1.0 million |
| 1 to 12 | 1.33 | +0.0032 (± 0.0006) | +0.24% | 0.9 million |

- So counting works: a 1 to 8 spread turns -0.38% into +0.23% of the starting bets. The edge is tiny next to the swings, though. It takes about a million rounds before 95% of counters would be ahead. At 100 rounds an hour (my assumption, not measured) that's 10,000 hours of play.
- Going from 1 to 8 up to 1 to 12 barely helps, because a true count of +9 or more almost never comes up.
- Casinos that shuffle early are in section 8. Index plays and bankroll risk are in sections 6 and 7.

## 6. Index plays (Dec 12, 2026)
- Why: section 5 only changes the bet. Counters also change a few plays when the count says so. The best known list is Don Schlesinger's Illustrious 18 (insurance at +3 or more, standing on 16 vs 10 at 0 or more, and so on) plus the Fab 4 surrenders.
- Setup: indexes.py plays every round twice from the same point in the shoe, once with basic strategy and once with the index plays, and the shoe carries on from where the index version left it. Both see the same cards until a changed play makes them split off, so the gap is way less noisy than two separate runs. The count for each decision leaves out the dealer's hole card, since a player can't see it.
- 20,000,000 rounds (`python indexes.py 20000000`, output in out/indexes.txt). The index plays changed the result in 3.3% of rounds.

| Betting | Gain per round from the index plays | Share of starting bets |
|---|---|---|
| flat, 1 unit | +0.0010 units (± 0.0001) | +0.10% |
| spread 1 to 8 | +0.0026 units (± 0.0003) | +0.20% |

- With a 1 to 8 spread that nearly doubles the counter's edge, from +0.23% to about +0.43% of the starting bets. The gain is bigger with a spread because most changed plays happen at high counts, when the big bets are out.

## 7. Bankroll: Kelly bets and risk of ruin (Dec 12, 2026)
- Kelly says bet your edge divided by how much a hand swings. For blackjack that's about 1.3, since doubles and splits put more money out. Edges are the 40 million round figures from section 5.

| True count | Edge | Full Kelly (% of bankroll) | Half Kelly |
|---|---|---|---|
| +1 | +0.54% | 0.42% | 0.21% |
| +2 | +0.96% | 0.76% | 0.38% |
| +3 | +1.50% | 1.20% | 0.60% |
| +4 | +2.09% | 1.67% | 0.84% |
| +5 | +2.50% | 2.03% | 1.02% |
| +6 or higher | +3.22% | 2.66% | 1.33% |

- So with $10,000 and half Kelly you'd bet about $60 at +3. At 0 or below there's no edge and Kelly says don't bet, so a counter bets the table minimum or leaves.
- Chance of going broke with a 1 to 8 spread. The formula assumes you play forever. The sim plays 2,000 bankrolls for 100,000 rounds each, using rounds picked at random from the simulated ones.

| Bankroll (units) | Broke within 100,000 rounds (sim) | Broke ever (formula) |
|---|---|---|
| 100 | 78% | 84% |
| 250 | 51% | 64% |
| 500 | 23% | 41% |
| 1,000 | 3.3% | 17% |
| 2,000 | 0% | 2.8% |

- With this spread, 1,000 units (1,000 minimum bets) still leaves a 17% chance of going broke eventually, and 2,000 units brings it under 3%. After 100,000 rounds, 31% of players are still behind.

## 8. Shuffling early (Dec 12, 2026)
- Why: section 5 deals 75% of the shoe before shuffling, but the casino picks that number. High counts need lots of cards gone, so shuffling early should take away the counter's best rounds.
- Setup: penetration.py, same counter as section 5 (Hi-Lo, full basic strategy with surrender, 1 to 8 spread, no index plays). Cut card at 3, 4, 4.5 and 5 decks out of 6. 40,000,000 rounds at each depth (`python penetration.py 40000000`, output in out/penetration.txt).
- Also scored: a back-counter who watches the table and only plays rounds at a true count of +1 or more (called wonging, after Stanford Wong). Same 1 to 8 bets on the rounds played.

| Decks dealt | Flat bet | True count +4 or more | 1 to 8 spread, share of starting bets | Rounds until 95% ahead | Back-counter, share of starting bets | Rounds the back-counter plays |
|---|---|---|---|---|---|---|
| 3 of 6 | -0.38% (± 0.035) | 1.2% | -0.15% (± 0.04) | never | +1.04% (± 0.09) | 20.8% |
| 4 of 6 | -0.35% | 3.2% | +0.10% (± 0.04) | 4.5 million | +1.47% (± 0.08) | 24.7% |
| 4.5 of 6 | -0.34% | 4.6% | +0.28% (± 0.04) | 650,000 | +1.74% (± 0.08) | 26.5% |
| 5 of 6 | -0.35% | 6.3% | +0.48% (± 0.05) | 250,000 | +2.00% (± 0.08) | 27.9% |

- The flat bet stays around -0.35% at every depth. A player who never changes the bet gets nothing from the count, so how deep the dealer goes doesn't matter to them.
- Shuffling at halfway turns the counter's +0.28% into -0.15%. Each extra deck dealt is worth more the deeper you go: about +0.25% from 3 to 4 decks and about +0.37% from 4 to 5.
- The back-counter's edge per dollar is much higher because they skip the rounds where the house is ahead. But at 3 decks they sit out four rounds in five, and a casino that spots someone joining only at good counts can stop them, which is why some tables have a "no mid-shoe entry" rule.
- The 4.5 deck row is the same setup as section 5 on a different random run. Section 5 got +0.23% (± 0.04) and -0.38% flat; this run got +0.28% and -0.34%. Both gaps are inside the combined margin of error, so I've left section 5 as it was.

## 9. When to sit down (Dec 15, 2026)
- Why: in section 8 the back-counter made +1.04% to +2.00% of the starting bets, far more than the counter who plays every round. But that's per dollar. The rounds they sit out still take time at the table, so it doesn't say who wins more for the hours put in.
- Setup: wonging.py, same counter and the same four depths as section 8, on a new random run. 40,000,000 rounds per depth (`python wonging.py 40000000`, output in out/wonging.txt). Each choice is scored per round dealt, whether the counter plays it or only watches, so time at the table is the same for everyone. Sit-down counts tried: every round, then 0, +1, +2, +3 and +4 (true count rounded down).
- How: rounds get added up by true count, so any sit-down count can be scored straight from the totals. The page does the same live, and a test checks it matches scoring round by round.

Units won per 100 rounds dealt (95% range about ± 0.02 to 0.06):

| Decks dealt | Every round | 0 or more | +1 or more | +2 or more | +3 or more | +4 or more |
|---|---|---|---|---|---|---|
| 3 of 6 | -0.15 | +0.35 | **+0.39** | +0.33 | +0.22 | +0.12 |
| 4 of 6 | +0.12 | +0.71 | **+0.73** | +0.67 | +0.53 | +0.39 |
| 4.5 of 6 | +0.32 | +0.96 | **+0.99** | +0.92 | +0.77 | +0.62 |
| 5 of 6 | +0.62 | +1.33 | **+1.35** | +1.28 | +1.14 | +0.99 |

Rounds dealt until 95% of counters are ahead:

| Decks dealt | Every round | +1 or more | +4 or more |
|---|---|---|---|
| 3 of 6 | never | 172,683 | 543,398 |
| 4 of 6 | 5,464,746 | 91,885 | 170,564 |
| 4.5 of 6 | 876,639 | 67,863 | 109,129 |
| 5 of 6 | 296,550 | 48,228 | 65,057 |

- Sitting down at +1 wins the most per round dealt at every depth, and it also gets 95% of counters ahead soonest. At 4.5 decks it makes 0.99 units per 100 rounds dealt against 0.32 for playing every round, three times as much, and needs about 68,000 rounds instead of 877,000.
- 0 and +1 are close (0.96 against 0.99 at 4.5 decks), so I measured the rounds with a true count between 0 and +1 on their own. With a 1 unit bet they lost 0.14% (± 0.06) at 3 decks, 0.09% (± 0.07) at 4, 0.10% (± 0.07) at 4.5 and 0.10% (± 0.07) at 5. All four ranges stay below zero, so those rounds are worth skipping. This fits section 5, where the edge crossed zero at about +0.7.
- Waiting for a higher count raises the return on the starting bets (+1.95% at +1 up to +2.94% at +4, with 5 decks) but the counter plays so few rounds that the total won drops, from 1.35 to 0.99 units per 100 rounds dealt.
- The halfway shuffle beat the counter who plays every round in section 8. A back-counter at that same table still makes 0.39 units per 100 rounds dealt, about what the every-round counter makes at 4.5 decks (0.32).
- Every-round and +1 rows here repeat section 8 on a different random run: 4.5 decks every round gives +0.24% of the starting bets here against +0.28% there, and +1 or more gives +1.67% against +1.74%. Both gaps are inside the margin.
- What this leaves out: it watches one table, so a real back-counter who walks to another table when the count drops would see more good rounds per hour. It also assumes they can join any round, which a "no mid-shoe entry" table stops, and that a casino doesn't notice someone who only ever bets at good counts.

## 10. Walking between tables (Dec 23, 2026)
- Why: section 9 had the counter standing at one table. Real back-counters walk off when the count drops.
- How: the tables are separate shoes, so how often the highest of 2 or 3 of them is at each count follows from how often one table is. hopping.py works it out from the 40,000,000 rounds per depth saved in section 9, so nothing big had to be run again. The counter sits down at +1.

Units won per 100 rounds:

| Decks dealt | 1 table | 2 tables | 3 tables |
|---|---|---|---|
| 3 of 6 | +0.39 | +0.75 | +1.07 |
| 4 of 6 | +0.73 | +1.39 | +1.99 |
| 4.5 of 6 | +0.99 | +1.87 | +2.67 |
| 5 of 6 | +1.35 | +2.57 | +3.67 |

- Check: 2,000,000 rounds at 4.5 decks, really walking between three shoes dealt card by card, gave +0.96, +1.88 and +2.79 (95% range up to ± 0.36). All three agree with the table above.
- With 3 tables at 4.5 decks the counter plays 60% of rounds against 27% with one, and makes 2.7 times as much.
- +1 is still the best count to sit down at with 2 or 3 tables, at all four depths.
- What this leaves out: time spent walking, mistakes from keeping three counts at once, tables that don't let you join mid-shoe, and a casino noticing someone who follows the good counts around. So the real gain would be smaller.

## 11. Everything at once (Dec 23, 2026)
- Why: each earlier section changed one thing. This one puts the deep shoe, the changed plays and sitting down at +1 together, and asks how likely that counter is to go broke.
- How: 40,000,000 rounds at each of two depths. Every round is played twice from the same cards, with and without the changed plays. The bet is 1 unit up to a count of +1, then one more per count, up to 8. Then 2,000 made up bankrolls play 100,000 rounds each.

| Decks dealt | How they play | Units per 100 rounds | Broke with 250 units | with 500 | with 1,000 |
|---|---|---|---|---|---|
| 4.5 of 6 | Plain counting, every round | +0.40 | 47.6% | 19.1% | 2.7% |
| 4.5 of 6 | Sits down at +1 | +1.06 | 11.3% | 1.2% | 0.1% |
| 4.5 of 6 | Changed plays, every round | +0.64 | 37.3% | 12.8% | 1.7% |
| 4.5 of 6 | Changed plays, sits down at +1 | +1.26 | 8.6% | 0.9% | 0.0% |
| 5 of 6 | Plain counting, every round | +0.73 | 39.2% | 14.6% | 2.2% |
| 5 of 6 | Sits down at +1 | +1.46 | 10.9% | 1.1% | 0.0% |
| 5 of 6 | Changed plays, every round | +1.12 | 27.9% | 7.7% | 0.4% |
| 5 of 6 | Changed plays, sits down at +1 | +1.80 | 7.8% | 0.5% | 0.0% |

- Sitting down at +1 cuts the risk far more than the changed plays do.
- This run landed on the high side. A second one on other cards gave 0.67 instead of 0.73 for plain counting at 5 decks, and 1.72 instead of 1.80 for the best counter. So read the units to within about 0.1.
- What this leaves out: the same things as section 10, plus betting mistakes and a casino asking a counter to leave.

## 12. Can the casino tell? (Dec 26, 2026)
- Why: the last three sections each end by saying a casino might notice. This one measures how fast it would.
- The casino's test: it sees every card, so it keeps the same count. After each shoe it adds up (bet minus the player's average bet) times the true count over every round, which is above zero when more money was out at high counts. It divides that by the noise the total would have if the bets ignored the cards.
- The noise: inside a shoe the expected true count after the next round is about the count now (a martingale). So the count can be written as the sum of its moves since the shuffle, and the total as each move times the bets still to come in that shoe. The moves don't correlate with each other, so their variances add. How much the count moves at each point of a shoe comes from the cards alone.
- Setup: 4,000 players of each kind play 5,000 rounds at 4.5 of 6 decks, with full basic strategy. Nobody is judged before 5 finished shoes. The alarm line, 3.62, is the lowest one that no kind of non-counter crosses more than 1 time in 100.

| How the counter bets | Half flagged by round | 95% flagged by | Units won before the flag | Units per 100 rounds dealt |
|---|---|---|---|---|
| 1 to 8 with the count | 566 | 966 | +1.92 | +0.33 |
| 1 to 2 with the count | 482 | 835 | -0.58 | -0.12 |
| 1 to 8, moves only with the streak | 658 | 1,135 | +1.61 | +0.23 |
| 1 to 8, 1 bet in 10 at random | 647 | 1,182 | +0.91 | +0.13 |
| Sits down at +1, 1 to 8 | 477 | 744 | +4.73 | +0.99 |
| Sits down at +1, never changes the bet | 396 | 651 | +1.29 | +0.31 |

| Non-counter (on other cards) | Ever flagged |
|---|---|
| Random bets from 1 to 8 | 0.22% |
| Doubles after a win | 0.15% |
| Doubles after a loss | 0.60% |
| 1 unit, gets up and sits back down at random | 0.25% |

- Every counter in every row above was flagged within 5,000 rounds.
- The streak counter only raises the bet after a win and only lowers it after a loss, so it looks like someone riding luck. That delays the flag by about 90 rounds.
- A camera that looks at bets and ignores the rounds you stand out changes one player completely. Flat betting from +1 is never flagged, because every bet they make is the same, and they win 15.4 units over the 5,000 rounds. The same camera takes 1,525 rounds (half) to flag the 1 to 8 player who sits down at +1.
- Judged on winnings alone, the 1 to 8 counter would take about 700,000 rounds to stand out by the same margin. That one is from a formula, not a simulation.
- Doubling after a loss looks a little like counting. The true count rose by 0.049 on average after a lost round and fell by 0.039 after a won one (959,395 and 828,294 rounds), so the bigger bets land on slightly higher counts.
- Check on the noise formula: for 4,000 players of each non-counter kind, the spread of the scores was between 0.98 and 1.02 after 5, 25 and 100 shoes, where it should be 1.
- What this leaves out: the casino here never miscounts and never looks away, and it doesn't look at how hands are played. The counter never miscounts either. The four non-counters are made up, and a real crowd would be more mixed, which would move the line.

Charts: `assets/kelly.png`, `assets/blackjack.png`, `assets/counting.png`, `assets/roulette.png`, `assets/penetration.png`, `assets/wonging.png`, `assets/hopping.png`, `assets/surveillance.png`, and the interactive page in `docs/`.
