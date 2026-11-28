"""A programme of creative-angle tests with known true effects: winner's curse, confirmation,
shrinkage, and adaptive allocation.

Twelve angles are each tested against a shared control on a conversion rate p0. Most angles do
nothing; a few help; two hurt. Counts are drawn from the normal approximation to the binomial.

    python creative_tests.py
"""

from __future__ import annotations

import math
import random
import sys
from math import sqrt
from pathlib import Path
from statistics import NormalDist

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "module-05-experimentation" / "code"))
from power import n_per_arm  # noqa: E402

_N = NormalDist()
P0 = 0.02
# true relative lift of each angle over control
TRUE_LIFT = [0.12, 0.08, 0.05, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.05, -0.10]
TRUE_RATE = [P0 * (1 + l) for l in TRUE_LIFT]


def _count(rng, n, p):
    x = round(rng.gauss(n * p, sqrt(n * p * (1 - p))))
    return max(0, min(n, x))


def run_programme(rng, n):
    """One round: n users on control and on each angle. Returns observed rates (control, angles)."""
    c = _count(rng, n, P0) / n
    return c, [_count(rng, n, p) / n for p in TRUE_RATE]


def se_diff(pa, pc, n):
    return sqrt(max(pa * (1 - pa), 1e-12) / n + max(pc * (1 - pc), 1e-12) / n)


def one_replication(rng, n, confirm_n=None):
    """Select the best-looking angle; optionally confirm it on fresh data. Returns a record."""
    c, rates = run_programme(rng, n)
    diffs = [r - c for r in rates]
    best = max(range(len(diffs)), key=diffs.__getitem__)
    rec = dict(best=best, observed_rel=diffs[best] / c if c else 0.0, true_rel=TRUE_LIFT[best],
               diff=diffs[best], se=se_diff(rates[best], c, n))
    # empirical-Bayes shrinkage of the selected angle's difference toward the mean of all angles
    ses = [se_diff(r, c, n) for r in rates]
    mean_d = sum(diffs) / len(diffs)
    var_obs = sum((d - mean_d) ** 2 for d in diffs) / (len(diffs) - 1)
    mean_se2 = sum(s * s for s in ses) / len(ses)
    tau2 = max(var_obs - mean_se2, 0.0)                 # estimated variance of TRUE differences
    b = tau2 / (tau2 + ses[best] ** 2) if tau2 + ses[best] ** 2 > 0 else 0.0
    shrunk = mean_d + b * (diffs[best] - mean_d)
    rec["shrunk_rel"] = shrunk / c if c else 0.0
    if confirm_n:
        c2 = _count(rng, confirm_n, P0) / confirm_n
        a2 = _count(rng, confirm_n, TRUE_RATE[best]) / confirm_n
        z = (a2 - c2) / se_diff(a2, c2, confirm_n)
        rec["confirmed"] = z > _N.inv_cdf(0.95)         # one-sided 5%
        rec["confirm_rel"] = (a2 - c2) / c2 if c2 else 0.0
    return rec


def summarise(n, confirm_n=None, reps=2000, seed=1):
    rng = random.Random(seed)
    rs = [one_replication(rng, n, confirm_n) for _ in range(reps)]
    out = dict(
        n=n,
        mean_observed=sum(r["observed_rel"] for r in rs) / reps,
        mean_true=sum(r["true_rel"] for r in rs) / reps,
        mean_shrunk=sum(r["shrunk_rel"] for r in rs) / reps,
        picked_best_angle=sum(r["best"] == 0 for r in rs) / reps,
        picked_a_helpful=sum(TRUE_LIFT[r["best"]] > 0 for r in rs) / reps,
        picked_null_or_harmful=sum(TRUE_LIFT[r["best"]] <= 0 for r in rs) / reps,
    )
    if confirm_n:
        shipped = [r for r in rs if r["confirmed"]]
        out["ship_rate"] = len(shipped) / reps
        out["shipped_null_or_harmful"] = (sum(TRUE_LIFT[r["best"]] <= 0 for r in shipped) / len(shipped)) if shipped else float("nan")
        out["mean_true_if_shipped"] = (sum(r["true_rel"] for r in shipped) / len(shipped)) if shipped else float("nan")
        out["mean_confirm_if_shipped"] = (sum(r["confirm_rel"] for r in shipped) / len(shipped)) if shipped else float("nan")
    return out


# ------------------------------------------------------------------ adaptive allocation

def thompson_vs_equal(total=260_000, batch=2_000, reps=300, seed=2):
    """Spend a fixed impression budget on control + 12 angles, either equally or by batched Thompson
    sampling (Beta posteriors). Reports how often each finds the best angle and what the test cost."""
    rng = random.Random(seed)
    rates = [P0] + TRUE_RATE            # arm 0 is control
    k = len(rates)
    best_arm = max(range(k), key=rates.__getitem__)
    res = {"equal": dict(found=0, conv=0.0), "thompson": dict(found=0, conv=0.0)}
    for _ in range(reps):
        # equal allocation
        n = total // k
        succ = [_count(rng, n, p) for p in rates]
        pick = max(range(k), key=lambda i: (succ[i] + 1) / (n + 2))
        res["equal"]["found"] += pick == best_arm
        res["equal"]["conv"] += sum(n * p for p in rates)
        # thompson
        a, b = [1] * k, [1] * k
        spent, exp_conv = 0, 0.0
        while spent < total:
            wins = [0] * k
            for _ in range(60):
                draws = [rng.betavariate(a[i], b[i]) for i in range(k)]
                wins[max(range(k), key=draws.__getitem__)] += 1
            for i in range(k):
                m = int(batch * wins[i] / 60)
                if m:
                    s = _count(rng, m, rates[i])
                    a[i] += s
                    b[i] += m - s
                    exp_conv += m * rates[i]
                    spent += m
        pick = max(range(k), key=lambda i: a[i] / (a[i] + b[i]))
        res["thompson"]["found"] += pick == best_arm
        res["thompson"]["conv"] += exp_conv
    return {m: dict(found_best=v["found"] / reps, conversions_during_test=v["conv"] / reps) for m, v in res.items()}


def main():
    need = n_per_arm(P0, 0.08)
    print(f"True effects (relative lift on a {P0:.0%} base): {TRUE_LIFT}")
    print(f"Users per arm to detect an 8% lift reliably (Module 5): {need:,}\n")
    print("Select the best-looking of 12 angles (2,000 replications of the whole programme)")
    print(f"{'users/arm':>10s} {'observed lift':>14s} {'true lift':>10s} {'shrunk est.':>12s} {'picked best':>12s} {'picked helpful':>15s} {'picked null/harm':>17s}")
    for n in (5_000, 20_000, 80_000):
        s = summarise(n)
        print(f"{n:10,d} {s['mean_observed']:14.1%} {s['mean_true']:10.1%} {s['mean_shrunk']:12.1%} "
              f"{s['picked_best_angle']:12.1%} {s['picked_a_helpful']:15.1%} {s['picked_null_or_harmful']:17.1%}")
    print("\nWith a confirmation test on fresh data (same size, one-sided 5%) before shipping")
    print(f"{'users/arm':>10s} {'shipped':>8s} {'shipped but null/harmful':>26s} {'true lift if shipped':>21s} {'confirmed lift if shipped':>26s}")
    for n in (5_000, 20_000, 80_000):
        s = summarise(n, confirm_n=n)
        print(f"{n:10,d} {s['ship_rate']:8.1%} {s['shipped_null_or_harmful']:26.1%} {s['mean_true_if_shipped']:21.1%} {s['mean_confirm_if_shipped']:26.1%}")
    t = thompson_vs_equal()
    print("\nSpending a fixed 260,000-impression budget: equal split vs adaptive (Thompson) allocation")
    for m, v in t.items():
        print(f"  {m:9s} finds the best angle {v['found_best']:.1%}; expected conversions during the test {v['conversions_during_test']:,.0f}")


if __name__ == "__main__":
    main()
