"""Does a long-running ad mean a winning ad?

In a real ad library you see how long an ad has been live, not how well it performs. Here every ad
carries a true performance score, so we can measure how informative age is, and how that depends on
a behavioural assumption nobody outside the brand can observe: whether the brand switches off weak
ads (the CULL_SIGNAL) at all.

    python survivorship.py        # about 20 seconds
"""

from __future__ import annotations

import statistics as st

from league import spearman
from simulate import WEEKS, simulate

SEEDS = range(401, 411)


def active_ads_at_end(world):
    last = WEEKS - 1
    return [a for a in world.ads if a.ended is None and a.launched <= last]


def ad_level(world):
    """Spearman(age, true perf) among ads still active at the end, split by brand type."""
    last = WEEKS - 1
    out = {}
    for label, flag in (("attentive", False), ("neglectful", True)):
        ads = [a for a in active_ads_at_end(world) if (world.brands[a.brand].neglect > 0.5) == flag]
        if len(ads) > 10:
            out[label] = spearman([last - a.launched for a in ads], [a.perf for a in ads])
    return out


def copy_the_oldest(world):
    """If you copy each brand's longest-running ad, how often is it above that brand's median ad?"""
    last = WEEKS - 1
    hits = {"attentive": [], "neglectful": []}
    for bi, b in enumerate(world.brands):
        mine = [a for a in world.ads if a.brand == bi and a.launched >= -26]
        live = [a for a in mine if a.ended is None]
        if len(live) < 3 or len(mine) < 10:
            continue
        median = st.median(a.perf for a in mine)
        oldest = min(live, key=lambda a: a.launched)
        hits["neglectful" if b.neglect > 0.5 else "attentive"].append(oldest.perf > median)
    return hits


def sweep(signals=(0.0, 0.07, 0.14, 0.28), seeds=SEEDS):
    rows = []
    for sig in signals:
        rhos, hit = [], []
        for sd in seeds:
            w = simulate(seed=sd, cull_signal=sig)
            r = ad_level(w).get("attentive")
            if r is not None:
                rhos.append(r)
            hit += copy_the_oldest(w)["attentive"]
        rows.append((sig, st.mean(rhos), sum(hit), len(hit)))
    return rows


def main():
    worlds = [simulate(seed=sd) for sd in SEEDS]
    att = [ad_level(w).get("attentive") for w in worlds]
    neg = [ad_level(w).get("neglectful") for w in worlds]
    print(f"{len(worlds)} simulated worlds, default cull signal\n")
    print("Spearman between an active ad's age and its true performance")
    print(f"  attentive brands:   mean {st.mean(x for x in att if x is not None):.2f}")
    print(f"  neglectful brands:  mean {st.mean(x for x in neg if x is not None):.2f}")
    hits = {"attentive": [], "neglectful": []}
    for w in worlds:
        h = copy_the_oldest(w)
        for k in hits:
            hits[k] += h[k]
    print("\nCopy each brand's longest-running ad: share that beat the brand's median ad (chance = 50%)")
    for k, v in hits.items():
        print(f"  {k:11s} {sum(v)}/{len(v)} = {sum(v) / len(v):.0%}")
    pooled = {"attentive": [], "neglectful": []}
    for sd in range(601, 661):
        h = copy_the_oldest(simulate(seed=sd))
        for k in pooled:
            pooled[k] += h[k]
    print("\nThe same hit rate pooled over 60 further worlds (small samples mislead: compare the neglectful rows)")
    for k, v in pooled.items():
        print(f"  {k:11s} {sum(v)}/{len(v)} = {sum(v) / len(v):.1%}")
    print("\nHow much of that rests on the brand culling by performance? (attentive brands only)")
    print(f"  {'cull signal':>11s} {'age-vs-performance Spearman':>28s} {'oldest ad beats median':>24s}")
    for sig, rho, h, n in sweep():
        print(f"  {sig:11.2f} {rho:28.2f} {h:>12d}/{n:<4d} = {h / n:5.0%}")


if __name__ == "__main__":
    main()
