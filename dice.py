"""roll a die. you can re-roll once but have to keep the second roll.
best play: re-roll on 1, 2 or 3. theory says EV = 4.25, let's check."""
import numpy as np
rng = np.random.default_rng(0)
N = 1_000_000
first = rng.integers(1, 7, N); second = rng.integers(1, 7, N)
for keep_at in range(1, 7):
    result = np.where(first >= keep_at, first, second)
    print(f"keep if >= {keep_at}: EV {result.mean():.4f}")
print("theory, keep if >= 4: 0.5 * 5 + 0.5 * 3.5 = 4.25")
