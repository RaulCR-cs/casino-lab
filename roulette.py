"""Roulette martingale: bet 1 on red, double after every loss, go back to 1 after a win.
European wheel (one green zero): red wins 18/37 of the time and pays 1:1.

Setup: start with 1,023 units, which covers 10 bets in a row (1+2+4+...+512 = 1,023).
Goal: win 100 units, then walk away. If you lose 10 spins in a row you can't cover
the next bet (1,024), so you stop.

Theory first, then a spin-by-spin simulation, then a chart.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

P_WIN = 18 / 37
Q = 1 - P_WIN
K = 10            # bets you can afford in one losing streak
START = 2 ** K - 1  # 1,023
GOAL = 100        # each finished cycle wins exactly 1 unit

# ---------- theory ----------
q_bust = Q ** K                                   # lose 10 in a row
p_goal = (1 - q_bust) ** GOAL                     # 100 good cycles in a row
# if you bust after n good cycles you end at n - 1023
n = np.arange(GOAL)
p_bust_after_n = (1 - q_bust) ** n * q_bust
exp_profit = p_goal * GOAL + np.sum(p_bust_after_n * (n - START))
# expected money bet per cycle: bet 2^j on spin j+1 if the first j spins lost
spins_bet = np.array([Q ** j * 2 ** j for j in range(K)])
exp_bet_per_cycle = spins_bet.sum()
# how many cycles you play on average (the last one may be the bust)
exp_cycles = p_goal * GOAL + np.sum(p_bust_after_n * (n + 1))
exp_wagered = exp_cycles * exp_bet_per_cycle      # Wald's identity: cycles are independent of the future
print("THEORY")
print(f"  chance of losing 10 in a row:   {q_bust:.5f} (1 in {1 / q_bust:,.0f})")
print(f"  chance of reaching +{GOAL}:        {p_goal:.4f}")
print(f"  expected profit per session:    {exp_profit:+.2f} units")
print(f"  expected total bet per session: {exp_wagered:,.1f} units")
print(f"  profit / total bet:             {exp_profit / exp_wagered * 100:+.3f}%  (house edge on any bet: {-1 / 37 * 100:.3f}%)")

# ---------- simulation: every spin, every session ----------
rng = np.random.default_rng(7)
S = 200_000
bank = np.full(S, START, dtype=np.int64)
bet = np.ones(S, dtype=np.int64)
wagered = np.zeros(S, dtype=np.int64)
active = np.ones(S, dtype=bool)
spins = 0
while active.any():
    idx = np.flatnonzero(active)
    win = rng.random(idx.size) < P_WIN
    b = bet[idx]
    wagered[idx] += b
    bank[idx] += np.where(win, b, -b)
    bet[idx] = np.where(win, 1, 2 * b)
    spins += idx.size
    profit = bank[idx] - START
    can_cover = bet[idx] <= bank[idx]
    active[idx] = (profit < GOAL) & can_cover

profit = bank - START
print(f"\nSIMULATION ({S:,} sessions, {spins:,} spins)")
reached = (profit >= GOAL).mean()
se = (reached * (1 - reached) / S) ** 0.5
print(f"  reached +{GOAL}:                  {reached:.4f} (+/- {1.96 * se:.4f})")
print(f"  average profit per session:     {profit.mean():+.2f} (+/- {1.96 * profit.std() / S ** 0.5:.2f}) units")
print(f"  average total bet per session:  {wagered.mean():,.1f} units")
print(f"  profit / total bet:             {profit.sum() / wagered.sum() * 100:+.3f}%")
print(f"  worst session:                  {profit.min():+d} units")

# ---------- chart ----------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.5), gridspec_kw={"width_ratios": [1, 1.4]})
labels = [f"reach +{GOAL}\n(% of sessions)", "profit per\nsession (units)", "profit per unit\nbet (%)"]
theory = [p_goal * 100, exp_profit, exp_profit / exp_wagered * 100]
sim = [reached * 100, profit.mean(), profit.sum() / wagered.sum() * 100]
x = np.arange(3)
a1.bar(x - 0.2, theory, 0.4, label="theory", color="#4472c4")
a1.bar(x + 0.2, sim, 0.4, label="simulation", color="#ed7d31")
for xi, t, s in zip(x, theory, sim):
    a1.text(xi - 0.2, t, f"{t:.1f}", ha="center", va="bottom" if t >= 0 else "top", fontsize=9)
    a1.text(xi + 0.2, s, f"{s:.1f}", ha="center", va="bottom" if s >= 0 else "top", fontsize=9)
a1.axhline(0, color="black", lw=0.8)
a1.set_xticks(x, labels, fontsize=9)
a1.set_ylim(min(theory + sim) - 15, max(theory + sim) + 12)
a1.legend(loc="upper right")
a1.set_title("Theory vs simulation")

vals, counts = np.unique(profit, return_counts=True)
win_share = counts[vals >= GOAL].sum() / S
lose = vals < GOAL
a2.bar(["won +100"], [win_share * 100], color="#2a7f62")
a2.bar(["busted\n(lost 924 to 1,023)"], [counts[lose].sum() / S * 100], color="#c0504d")
for i, v in enumerate([win_share * 100, counts[lose].sum() / S * 100]):
    a2.text(i, v + 1, f"{v:.1f}%", ha="center")
a2.set_ylabel("% of sessions")
a2.set_ylim(0, 100)
a2.set_title(f"How {S:,} martingale sessions ended")
fig.suptitle("Martingale on red: usually wins small, sometimes loses big, loses 2.7% of every unit bet",
             fontsize=11)
fig.tight_layout()
fig.savefig("out/roulette.png", dpi=120)
print("saved out/roulette.png")
