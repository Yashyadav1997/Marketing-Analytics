"""Repeat the detection comparison over several simulated worlds and split recall by brand type.

    python robustness.py        # about 45 seconds
"""

from __future__ import annotations

import statistics as st

from detect import brand_false_alarm_rate, detect_all, score
from simulate import simulate

SEEDS = range(201, 211)


def run(seeds=SEEDS, coverage=0.85):
    rows = []
    for sd in seeds:
        w = simulate(seed=sd, coverage=coverage)
        out = {"seed": sd, "n_true": len(w.truth_changes)}
        for what in ("new", "stock"):
            det = detect_all(w, what)
            s = score(det, w.truth_changes)
            out[what] = dict(s, quiet=brand_false_alarm_rate(det, w))
            caught_truth = []
            # recall split: which true changes were caught, by brand neglect
            matched = set()
            for bi, wk in det:
                for t in w.truth_changes:
                    if t[0] == bi and t[1] - 3 <= wk <= t[1] + 14 and t not in matched:
                        matched.add(t)
                        break
            for t in w.truth_changes:
                out.setdefault(what + "_split", []).append((w.brands[t[0]].neglect > 0.5, t in matched))
        rows.append(out)
    return rows


def summarise(rows):
    print(f"{len(rows)} simulated worlds, {sum(r['n_true'] for r in rows)} true changes in total\n")
    print(f"{'series':26s} {'precision (mean)':>17s} {'recall (mean)':>14s} {'mean delay':>11s} {'quiet brands flagged':>21s}")
    for label, key in (("new launches each week", "new"), ("active stock each week", "stock")):
        prec = [r[key]["precision"] for r in rows if r[key]["precision"] == r[key]["precision"]]
        rec = [r[key]["recall"] for r in rows if r[key]["recall"] == r[key]["recall"]]
        dly = [r[key]["mean_delay"] for r in rows if r[key]["mean_delay"] == r[key]["mean_delay"]]
        quiet = [r[key]["quiet"] for r in rows]
        print(f"{label:26s} {st.mean(prec):17.0%} {st.mean(rec):14.0%} {st.mean(dly):10.1f}w {st.mean(quiet):21.0%}")
    for key, label in (("new_split", "new-launch"), ("stock_split", "active-stock")):
        print(f"\nRecall of the {label} detector by brand type")
        for flag, name in ((False, "attentive brands (launch 3-10 ads/week)"), (True, "neglectful brands (launch 1-3 ads/week)")):
            pairs = [x for r in rows for x in r[key] if x[0] == flag]
            if pairs:
                print(f"  {name:42s} {sum(c for _, c in pairs)}/{len(pairs)} caught")


def dependence_check(seeds=SEEDS):
    """Lag-1 autocorrelation of the weekly 'product' share for brands with no injected change."""
    from simulate import series

    def ac1(xs):
        m = st.mean(xs)
        den = sum((a - m) ** 2 for a in xs)
        return sum((a - m) * (b - m) for a, b in zip(xs, xs[1:])) / den if den else 0.0

    out = {"stock": [], "new": []}
    for sd in seeds:
        w = simulate(seed=sd)
        changed = {b for b, _ in w.truth_changes}
        for bi in range(len(w.brands)):
            if bi in changed:
                continue
            for what in out:
                rows = series(w, bi, what)
                out[what].append(ac1([(r[0] / sum(r)) if sum(r) else 0.5 for r in rows]))
    print("\nWeek-to-week dependence (lag-1 autocorrelation of the product share, brands with no change)")
    print(f"  active stock {st.mean(out['stock']):5.2f}    new launches {st.mean(out['new']):5.2f}")


def coverage_sweep(coverages=(0.85, 0.5, 0.25), seeds=range(201, 206)):
    print("\nNew-launch detector as the tracker sees fewer of the active ads (5 worlds)")
    print(f"  {'coverage':>8s} {'precision':>10s} {'recall':>7s}")
    for c in coverages:
        rows = run(seeds, coverage=c)
        prec = [r["new"]["precision"] for r in rows if r["new"]["precision"] == r["new"]["precision"]]
        rec = [r["new"]["recall"] for r in rows if r["new"]["recall"] == r["new"]["recall"]]
        print(f"  {c:8.0%} {st.mean(prec):10.0%} {st.mean(rec):7.0%}")


if __name__ == "__main__":
    summarise(run())
    dependence_check()
    coverage_sweep()
