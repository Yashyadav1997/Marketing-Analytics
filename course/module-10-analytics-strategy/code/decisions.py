"""A decision log scored for calibration.

Teams state beliefs ("70% sure the new creative wins") far more often than they check them.
Logging the probability before the outcome is known, then scoring it, makes overconfidence visible.

    python decisions.py
"""

from __future__ import annotations

import math
import random


def brier(probs, outcomes) -> float:
    """Mean squared error of probability forecasts; 0 is perfect, 0.25 is what 'always 50%' scores."""
    return sum((p - o) ** 2 for p, o in zip(probs, outcomes)) / len(probs)


def calibration_table(probs, outcomes, bins=(0.0, 0.2, 0.4, 0.6, 0.8, 1.0001)):
    """Per bin of stated probability: count, mean stated probability, observed frequency."""
    rows = []
    for lo, hi in zip(bins, bins[1:]):
        idx = [i for i, p in enumerate(probs) if lo <= p < hi]
        if idx:
            rows.append((lo, min(hi, 1.0), len(idx),
                         sum(probs[i] for i in idx) / len(idx), sum(outcomes[i] for i in idx) / len(idx)))
    return rows


def _logit(p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def _sigmoid(x):
    return 1 / (1 + math.exp(-x))


def recalibrate(probs, k):
    """Shrink (k<1) or sharpen (k>1) stated probabilities on the log-odds scale."""
    return [_sigmoid(k * _logit(p)) for p in probs]


def fit_shrinkage(probs, outcomes):
    """Grid-search the log-odds multiplier that minimises Brier on a log."""
    best = min((brier(recalibrate(probs, k / 20), outcomes), k / 20) for k in range(2, 41))
    return best[1]


def simulate_team(n: int = 400, overconfidence: float = 1.9, seed: int = 10_2026):
    """Stated probabilities that are too extreme: stated log-odds = overconfidence x true log-odds
    plus noise. Outcomes are drawn from the TRUE probabilities. Returns (stated, true, outcomes)."""
    rng = random.Random(seed)
    stated, true, outcomes = [], [], []
    for _ in range(n):
        p = rng.betavariate(2.2, 2.2)
        s = _sigmoid(overconfidence * _logit(p) + rng.gauss(0, 0.5))
        stated.append(min(max(s, 0.02), 0.98))
        true.append(p)
        outcomes.append(1 if rng.random() < p else 0)
    return stated, true, outcomes


def main():
    stated, true, outcomes = simulate_team()
    half = len(stated) // 2
    print(f"{len(stated)} logged decisions; the team wins {sum(outcomes) / len(outcomes):.0%} of the time\n")
    print("Calibration of stated probabilities (all decisions)")
    print(f"{'stated range':>14s} {'n':>5s} {'mean stated':>12s} {'actually happened':>18s}")
    for lo, hi, n, ms, obs in calibration_table(stated, outcomes):
        print(f"{lo:5.1f} to {hi:3.1f}   {n:5d} {ms:12.0%} {obs:18.0%}")
    k = fit_shrinkage(stated[:half], outcomes[:half])
    adj = recalibrate(stated[half:], k)
    print(f"\nBrier score, second half of the log (lower is better):")
    print(f"  always say 50%            {brier([0.5] * (len(stated) - half), outcomes[half:]):.3f}")
    print(f"  team as stated            {brier(stated[half:], outcomes[half:]):.3f}")
    print(f"  recalibrated (k = {k:.2f})    {brier(adj, outcomes[half:]):.3f}   (fitted on the first half only)")
    print(f"  forecaster who knew the true probabilities {brier(true[half:], outcomes[half:]):.3f}")


if __name__ == "__main__":
    main()
