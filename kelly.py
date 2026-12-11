"""Biased coin: you win 55% of the time, even-money payout. How much should you bet?
Kelly says bet 2p - 1 = 10% of your bankroll. Simulate a few fractions."""
import os
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(1)
p, rounds, paths = 0.55, 1000, 2000
os.makedirs("out", exist_ok=True)
for f in [0.02, 0.05, 0.10, 0.20, 0.30]:
    wins = rng.random((paths, rounds)) < p
    growth = np.where(wins, 1 + f, 1 - f)
    final = np.prod(growth, axis=1)
    print(f"bet {f:4.0%}: median bankroll x{np.median(final):10.2f} | chance you end below start {np.mean(final < 1):5.1%}")
    plt.plot(np.median(np.cumprod(growth, axis=1), axis=0), label=f"{f:.0%}")
plt.yscale("log"); plt.xlabel("Round"); plt.ylabel("Median bankroll (x start)")
plt.title("Kelly: betting 10% grows fastest"); plt.legend(); plt.savefig("out/kelly.png", dpi=120)
print("saved out/kelly.png")
