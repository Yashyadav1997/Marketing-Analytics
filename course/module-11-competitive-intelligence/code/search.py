"""Share of search and growth estimates from short windows.

Each brand has a true weekly growth rate in branded search. A tracker sees noisy weekly counts. We
estimate growth in two consecutive 26-week windows and ask whether the growth ranking is stable.

    python search.py
"""

from __future__ import annotations

import math
import random
import statistics as st

from league import spearman
from simulate import WEEKS, simulate

SEEDS = range(501, 521)


def log_slope(counts):
    """Least-squares slope of log(count) on week, with its standard error."""
    ys = [math.log(max(c, 1)) for c in counts]
    xs = list(range(len(ys)))
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    resid = [y - (my + b * (x - mx)) for x, y in zip(xs, ys)]
    se = math.sqrt(sum(r * r for r in resid) / (len(xs) - 2) / sxx)
    return b, se


def brand_series(world, tool_noise=0.0, rng=None):
    """Weekly search counts per brand. `tool_noise` multiplies each reading by a lognormal factor with
    this log-sd, standing in for estimator error in whatever tool supplies the numbers. It is an
    assumption to sweep, not a measured property of any real tool."""
    out = {}
    for s in world.snapshots:
        v = s.search * (math.exp(rng.gauss(0, tool_noise)) if tool_noise else 1.0)
        out.setdefault(s.brand, []).append(v)
    return out


def analyse(world, tool_noise=0.0, seed=1):
    ser = brand_series(world, tool_noise, random.Random(seed))
    n = len(world.brands)
    half = WEEKS // 2
    g1 = [log_slope(ser[i][:half])[0] for i in range(n)]
    g2 = [log_slope(ser[i][half:])[0] for i in range(n)]
    se = [log_slope(ser[i][:half])[1] for i in range(n)]
    true = [b.search_growth for b in world.brands]
    return dict(rho_between_windows=spearman(g1, g2), rho_first_vs_true=spearman(g1, true),
                rho_full_vs_true=spearman([log_slope(ser[i])[0] for i in range(n)], true),
                mean_se=st.mean(se), true_sd=st.pstdev(true))


def main():
    rows = [analyse(simulate(seed=s)) for s in SEEDS]
    print(f"{len(rows)} simulated worlds, 15 brands each\n")
    print("Spearman correlation of brand growth ranks")
    print(f"  26-week window 1 versus window 2:           mean {st.mean(r['rho_between_windows'] for r in rows):5.2f}")
    print(f"  26-week estimate versus the true growth:    mean {st.mean(r['rho_first_vs_true'] for r in rows):5.2f}")
    print(f"  full 52-week estimate versus the true growth: mean {st.mean(r['rho_full_vs_true'] for r in rows):5.2f}")
    print(f"\nTypical standard error of a 26-week growth estimate: {st.mean(r['mean_se'] for r in rows):.4f} per week; "
          f"the true growth rates differ across brands with sd {st.mean(r['true_sd'] for r in rows):.4f} per week")
    print("\nSame comparison when the search tool adds multiplicative reading error (log-sd per weekly reading)")
    print(f"  {'tool noise':>10s} {'window 1 vs 2':>14s} {'26-wk vs truth':>15s} {'52-wk vs truth':>15s}")
    worlds = [simulate(seed=s) for s in SEEDS]
    for tau in (0.0, 0.1, 0.25, 0.5, 1.0):
        rs = [analyse(w, tau, seed=i) for i, w in enumerate(worlds)]
        print(f"  {tau:10.2f} {st.mean(r['rho_between_windows'] for r in rs):14.2f} "
              f"{st.mean(r['rho_first_vs_true'] for r in rs):15.2f} {st.mean(r['rho_full_vs_true'] for r in rs):15.2f}")


if __name__ == "__main__":
    main()
