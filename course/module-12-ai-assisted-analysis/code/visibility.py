"""Measuring how often an AI answer engine mentions each brand, and how sure you can be.

A simulated engine mentions brand b in a response to prompt j with probability p[b][j]. Probabilities
differ by brand (intercept), by prompt (some questions invite more brands) and by brand x prompt
interaction (some prompts favour particular brands). Each run of a prompt is a Bernoulli draw. The
true visibility of a brand is its mean probability over a large population of prompts.

Repeated runs of one prompt share that prompt's probability, so they are correlated. Treating all
runs as independent gives intervals that are too narrow; the unit of analysis is the prompt.

    python visibility.py
"""

from __future__ import annotations

import math
import random
from math import sqrt

SEED = 12_2027
BRANDS = ["Alder", "Birch", "Cedar", "Dune", "Ember", "Fjord"]
INTERCEPT = [-0.6, -0.9, -1.3, -1.6, -1.8, -2.2]
PROMPT_SD, INTERACTION_SD = 0.8, 1.0


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


def make_world(n_prompts: int = 4000, seed: int = SEED, shift: dict | None = None):
    """p[b][j] for a large prompt population; `shift` adds to a brand's intercept (an engine change)."""
    rng = random.Random(seed)
    shift = shift or {}
    u = [rng.gauss(0, PROMPT_SD) for _ in range(n_prompts)]
    e = [[rng.gauss(0, INTERACTION_SD) for _ in range(n_prompts)] for _ in BRANDS]
    p = [[sigmoid(INTERCEPT[b] + shift.get(BRANDS[b], 0.0) + u[j] + e[b][j]) for j in range(n_prompts)]
         for b in range(len(BRANDS))]
    truth = [sum(row) / n_prompts for row in p]
    return dict(p=p, truth=truth, n=n_prompts)


def run_study(world, m: int, r: int, rng: random.Random):
    """Sample m prompts, run each r times. Returns mentions[b][i] in 0..r."""
    idx = rng.sample(range(world["n"]), m)
    return [[sum(rng.random() < world["p"][b][j] for _ in range(r)) for j in idx] for b in range(len(BRANDS))]


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def naive_interval(counts, r):
    """Treats every run as an independent trial."""
    return wilson(sum(counts), len(counts) * r)


def cluster_bootstrap_interval(counts, r, rng, B=200):
    """Resample prompts, not runs."""
    m = len(counts)
    means = []
    for _ in range(B):
        means.append(sum(counts[rng.randrange(m)] for _ in range(m)) / (m * r))
    means.sort()
    return means[int(0.025 * B)], means[int(0.975 * B) - 1]


def coverage(world, m, r, brands=(0, 2, 5), reps=250, seed=1):
    rng = random.Random(seed)
    res = {b: dict(naive=0, boot=0, w_naive=0.0, w_boot=0.0) for b in brands}
    for _ in range(reps):
        study = run_study(world, m, r, rng)
        for b in brands:
            t = world["truth"][b]
            lo, hi = naive_interval(study[b], r)
            res[b]["naive"] += lo <= t <= hi
            res[b]["w_naive"] += hi - lo
            lo, hi = cluster_bootstrap_interval(study[b], r, rng)
            res[b]["boot"] += lo <= t <= hi
            res[b]["w_boot"] += hi - lo
    return {b: dict(naive_cov=v["naive"] / reps, boot_cov=v["boot"] / reps,
                    naive_w=v["w_naive"] / reps, boot_w=v["w_boot"] / reps) for b, v in res.items()}


def design_effect(world, m, r, brand=0, seed=2):
    """Ratio of the true sampling variance of the estimate to what independence would imply."""
    rng = random.Random(seed)
    ests = []
    for _ in range(400):
        c = run_study(world, m, r, rng)[brand]
        ests.append(sum(c) / (m * r))
    mean = sum(ests) / len(ests)
    var = sum((x - mean) ** 2 for x in ests) / (len(ests) - 1)
    t = world["truth"][brand]
    return var / (t * (1 - t) / (m * r)), mean


def detect_difference(world, b1, b2, m, r, reps=200, seed=3):
    """How often a prompt-level bootstrap interval for (b1 - b2) excludes zero, and its mean estimate."""
    rng = random.Random(seed)
    hit = 0
    for _ in range(reps):
        s = run_study(world, m, r, rng)
        diffs = [(a - b) / r for a, b in zip(s[b1], s[b2])]
        mm = len(diffs)
        boots = sorted(sum(diffs[rng.randrange(mm)] for _ in range(mm)) / mm for _ in range(200))
        lo, hi = boots[5], boots[194]
        hit += (lo > 0 or hi < 0)
    return hit / reps


def change_detection(world_a, world_b, brand, m, r, reps=200, seed=4):
    """Two measurement waves (before/after an engine change), independent prompt samples and runs.
    Returns the share of wave pairs in which the brand's visibility looks significantly different."""
    rng = random.Random(seed)
    flagged = 0
    for _ in range(reps):
        a = run_study(world_a, m, r, rng)[brand]
        b = run_study(world_b, m, r, rng)[brand]
        ma, mb = sum(a) / (m * r), sum(b) / (m * r)
        va = sum((x / r - ma) ** 2 for x in a) / (m - 1) / m
        vb = sum((x / r - mb) ** 2 for x in b) / (m - 1) / m
        se = sqrt(va + vb)
        flagged += se > 0 and abs(ma - mb) > 1.96 * se
    return flagged / reps


def main():
    world = make_world()
    print("True visibility (mean mention probability over 4,000 prompts)")
    print("  " + "   ".join(f"{b} {t:.1%}" for b, t in zip(BRANDS, world["truth"])))

    deff, mean = design_effect(world, 40, 5)
    print(f"\nOne study = 40 prompts x 5 runs (200 runs). For {BRANDS[0]}: true sampling variance is "
          f"{deff:.1f}x what independent runs would give (standard errors {sqrt(deff):.1f}x wider).")

    print("\nCoverage of nominal 95% intervals, 250 repeated studies")
    print(f"{'design':26s} {'brand':>6s} {'naive coverage':>15s} {'naive width':>12s} {'prompt-bootstrap coverage':>26s} {'width':>7s}")
    for m, r in ((40, 5), (100, 2), (200, 1), (20, 10)):
        cov = coverage(world, m, r)
        for b, v in cov.items():
            print(f"{f'{m} prompts x {r} runs':26s} {BRANDS[b]:>6s} {v['naive_cov']:15.1%} {v['naive_w']:12.1%} {v['boot_cov']:26.1%} {v['boot_w']:7.1%}")

    print("\nTelling two brands apart (prompt-level bootstrap interval for the difference excludes zero)")
    print(f"{'comparison':20s} {'true gap':>9s} " + " ".join(f"{f'{m}x{r}':>9s}" for m, r in ((40, 5), (100, 2), (200, 1))))
    for b1, b2 in ((0, 1), (1, 2), (3, 4)):
        gap = world["truth"][b1] - world["truth"][b2]
        rates = [detect_difference(world, b1, b2, m, r) for m, r in ((40, 5), (100, 2), (200, 1))]
        print(f"{BRANDS[b1] + ' vs ' + BRANDS[b2]:20s} {gap:9.1%} " + " ".join(f"{x:9.0%}" for x in rates))

    changed = make_world(shift={"Cedar": -0.4})
    cedar = BRANDS.index("Cedar")
    gap = changed["truth"][cedar] - world["truth"][cedar]
    print(f"\nAn engine update lowers {BRANDS[cedar]}'s visibility from {world['truth'][cedar]:.1%} to {changed['truth'][cedar]:.1%} ({gap:+.1%}).")
    print(f"{'design':20s} {'flagged when it changed':>25s} {'flagged when nothing changed':>30s}")
    for m, r in ((40, 5), (100, 2)):
        print(f"{f'{m} prompts x {r} runs':20s} {change_detection(world, changed, cedar, m, r):25.0%} {change_detection(world, world, cedar, m, r):30.0%}")


if __name__ == "__main__":
    main()
