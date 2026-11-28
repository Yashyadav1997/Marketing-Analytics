"""Detect structural changes in a brand's landing-destination mix.

Method: for a series of weekly destination-count vectors, find the split week that maximises a
likelihood-ratio statistic (G) comparing "one mix" with "one mix before, another after". Significance
comes from a permutation test that shuffles whole weeks, which is valid only if weeks are exchangeable
under "no change". New launches roughly satisfy that. The active stock does not (the same ad is counted
week after week), and the lessons show what that costs. Several changes are found by recursively
splitting segments that are still significant (binary segmentation).

    python detect.py
"""

from __future__ import annotations

import math
import random

from simulate import World, series, simulate

MIN_SEG = 5
N_PERM = 200
ALPHA = 0.01
MATCH_BEFORE, MATCH_AFTER = 3, 14   # a detection counts if it falls in [true-3, true+14]


def _xlogx(x: float) -> float:
    return x * math.log(x) if x > 0 else 0.0


def _ll(counts: list[float]) -> float:
    n = sum(counts)
    return sum(_xlogx(c) for c in counts) - _xlogx(n)


def best_split(rows: list[list[int]], min_seg: int = MIN_SEG):
    """(best G, split index) over splits leaving at least `min_seg` weeks on each side."""
    T, K = len(rows), len(rows[0])
    prefix = [[0] * K]
    for r in rows:
        prefix.append([a + b for a, b in zip(prefix[-1], r)])
    total = prefix[-1]
    ll_all = _ll(total)
    best, arg = 0.0, None
    for tau in range(min_seg, T - min_seg + 1):
        left = prefix[tau]
        right = [t - l for t, l in zip(total, left)]
        g = 2.0 * (_ll(left) + _ll(right) - ll_all)
        if g > best:
            best, arg = g, tau
    return best, arg


def permutation_p(rows, observed, rng, n_perm=N_PERM, min_seg=MIN_SEG) -> float:
    ge = 0
    for _ in range(n_perm):
        shuffled = rows[:]
        rng.shuffle(shuffled)
        g, _ = best_split(shuffled, min_seg)
        ge += g >= observed
    return (1 + ge) / (1 + n_perm)


def find_changes(rows, rng, alpha=ALPHA, min_seg=MIN_SEG, n_perm=N_PERM, offset=0) -> list[int]:
    """Binary segmentation; returns sorted split weeks (first week of each new regime)."""
    if len(rows) < 2 * min_seg or sum(map(sum, rows)) == 0:
        return []
    g, tau = best_split(rows, min_seg)
    if tau is None or permutation_p(rows, g, rng, n_perm, min_seg) > alpha:
        return []
    return (find_changes(rows[:tau], rng, alpha, min_seg, n_perm, offset)
            + [offset + tau]
            + find_changes(rows[tau:], rng, alpha, min_seg, n_perm, offset + tau))


def detect_all(world: World, what: str, seed: int = 5, **kw) -> list[tuple[int, int]]:
    rng = random.Random(seed)
    out = []
    for bi in range(len(world.brands)):
        for w in find_changes(series(world, bi, what), rng, **kw):
            out.append((bi, w))
    return out


def score(detected, truth, before=MATCH_BEFORE, after=MATCH_AFTER):
    """One-to-one matching of detections to true changes. Returns a dict of metrics."""
    unmatched = list(truth)
    delays = []
    tp = 0
    for bi, w in sorted(detected, key=lambda d: (d[0], d[1])):
        cands = [t for t in unmatched if t[0] == bi and t[1] - before <= w <= t[1] + after]
        if cands:
            t = min(cands, key=lambda c: abs(c[1] - w))
            unmatched.remove(t)
            delays.append(w - t[1])
            tp += 1
    precision = tp / len(detected) if detected else float("nan")
    recall = tp / len(truth) if truth else float("nan")
    return dict(detections=len(detected), true_changes=len(truth), caught=tp,
                precision=precision, recall=recall,
                mean_delay=(sum(delays) / len(delays)) if delays else float("nan"), delays=delays)


def brand_false_alarm_rate(detected, world: World) -> float:
    """Share of brands with NO injected change that nevertheless received any detection."""
    changed = {b for b, _ in world.truth_changes}
    quiet = [i for i in range(len(world.brands)) if i not in changed]
    flagged = {b for b, _ in detected}
    return sum(1 for i in quiet if i in flagged) / len(quiet)


def main():
    world = simulate()
    print(f"{len(world.truth_changes)} true changes in {len({b for b, _ in world.truth_changes})} of "
          f"{len(world.brands)} brands; permutation test, alpha {ALPHA}\n")
    print(f"{'series':26s} {'detections':>10s} {'caught':>7s} {'precision':>10s} {'recall':>7s} {'mean delay':>11s} {'quiet brands flagged':>21s}")
    for label, what in (("new launches each week", "new"), ("active stock each week", "stock")):
        det = detect_all(world, what)
        s = score(det, world.truth_changes)
        print(f"{label:26s} {s['detections']:10d} {s['caught']:7d} {s['precision']:10.0%} {s['recall']:7.0%} "
              f"{s['mean_delay']:10.1f}w {brand_false_alarm_rate(det, world):21.0%}")


if __name__ == "__main__":
    main()
