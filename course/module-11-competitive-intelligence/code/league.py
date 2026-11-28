"""A composite league table from observable activity metrics, and how fragile its ranking is.

Metrics are computed from the last 8 tracked weeks of what a tracker could see. Each is converted to a
percentile rank across brands, and the composite is a weighted sum. The sensitivity analysis then
re-weights thousands of times and asks how much the ranking moves, and how it relates to true quality
(which a real tracker never has).

    python league.py
"""

from __future__ import annotations

import random

from simulate import World, simulate

METRICS = ["volume", "freshness", "longevity", "own_site_share", "search_share"]
WINDOW = 8
BASE_WEIGHTS = [0.2] * 5


def average_ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def spearman(xs, ys) -> float:
    rx, ry = average_ranks(list(xs)), average_ranks(list(ys))
    n = len(rx)
    mx, my = sum(rx) / n, sum(ry) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx) ** 0.5
    vy = sum((b - my) ** 2 for b in ry) ** 0.5
    return cov / (vx * vy)


def kendall_tau(xs, ys) -> float:
    n, conc, disc = len(xs), 0, 0
    for i in range(n):
        for j in range(i + 1, n):
            s = (xs[i] - xs[j]) * (ys[i] - ys[j])
            conc += s > 0
            disc += s < 0
    return (conc - disc) / (n * (n - 1) / 2)


def raw_metrics(world: World, window: int = WINDOW):
    n = len(world.brands)
    last = max(s.week for s in world.snapshots) - window + 1
    totals_search = [0] * n
    rows = [dict() for _ in range(n)]
    acc = [dict(vol=[], fresh=[], age=[], own=[]) for _ in range(n)]
    for s in world.snapshots:
        if s.week < last:
            continue
        a = acc[s.brand]
        a["vol"].append(s.n_active)
        a["fresh"].append(sum(s.new_counts) / s.n_active if s.n_active else 0.0)
        a["age"].append(s.longest_age)
        tot = sum(s.stock_counts)
        a["own"].append((s.stock_counts[0] + s.stock_counts[3]) / tot if tot else 0.0)
        totals_search[s.brand] += s.search
    cat = sum(totals_search)
    for i in range(n):
        a = acc[i]
        rows[i] = dict(volume=sum(a["vol"]) / len(a["vol"]), freshness=sum(a["fresh"]) / len(a["fresh"]),
                       longevity=sum(a["age"]) / len(a["age"]), own_site_share=sum(a["own"]) / len(a["own"]),
                       search_share=totals_search[i] / cat)
    return rows


def normalised(rows):
    n = len(rows)
    cols = {}
    for m in METRICS:
        r = average_ranks([row[m] for row in rows])
        cols[m] = [(x - 1) / (n - 1) for x in r]
    return [[cols[m][i] for m in METRICS] for i in range(n)]


def composite(norm, weights):
    return [sum(w * v for w, v in zip(weights, row)) for row in norm]


def ranks_desc(scores):
    return [int(r) for r in average_ranks([-s for s in scores])]


def weight_draws(n_draws=2000, concentration=20.0, seed=3):
    rng = random.Random(seed)
    alpha = [concentration * w for w in BASE_WEIGHTS]
    for _ in range(n_draws):
        g = [rng.gammavariate(a, 1.0) for a in alpha]
        s = sum(g)
        yield [x / s for x in g]


def sensitivity(world: World, n_draws=2000, concentration=20.0):
    rows = raw_metrics(world)
    norm = normalised(rows)
    base = composite(norm, BASE_WEIGHTS)
    base_rank = ranks_desc(base)
    quality = [b.quality for b in world.brands]
    n = len(rows)
    taus, moved3, rho_q, top3 = [], [], [], [0] * n
    rank_hist = [[] for _ in range(n)]
    for w in weight_draws(n_draws, concentration):
        sc = composite(norm, w)
        rk = ranks_desc(sc)
        taus.append(kendall_tau(base, sc))
        moved3.append(sum(1 for a, b in zip(base_rank, rk) if abs(a - b) >= 3))
        rho_q.append(spearman(sc, quality))
        for i, r in enumerate(rk):
            rank_hist[i].append(r)
            top3[i] += r <= 3
    return dict(rows=rows, norm=norm, base_scores=base, base_rank=base_rank, taus=taus, moved3=moved3,
                rho_q=rho_q, rank_hist=rank_hist, top3=[t / n_draws for t in top3], quality=quality,
                base_rho_q=spearman(base, quality))


def across_worlds(seeds=range(300, 330)):
    """Relationship between the composite (and each metric) and TRUE quality over many worlds."""
    comp, per_metric, overlap = [], {m: [] for m in METRICS}, []
    for sd in seeds:
        w = simulate(seed=sd)
        norm = normalised(raw_metrics(w))
        q = [b.quality for b in w.brands]
        sc = composite(norm, BASE_WEIGHTS)
        comp.append(spearman(sc, q))
        for i, m in enumerate(METRICS):
            per_metric[m].append(spearman([r[i] for r in norm], q))
        rk, qr = ranks_desc(sc), ranks_desc(q)
        overlap.append(len({i for i in range(len(rk)) if rk[i] <= 3} & {i for i in range(len(qr)) if qr[i] <= 3}))
    return comp, per_metric, overlap


def pct(xs, p):
    s = sorted(xs)
    return s[min(len(s) - 1, int(p * len(s)))]


def main():
    world = simulate()
    res = sensitivity(world)
    names = [b.name for b in world.brands]
    print("Baseline composite (equal weights over", ", ".join(METRICS) + ")\n")
    print(f"{'rank':>4s} {'brand':9s} {'score':>6s} {'rank range (5th-95th pct)':>27s} {'in top 3':>9s} {'true quality rank':>18s}")
    order = sorted(range(len(names)), key=lambda i: res["base_rank"][i])
    qrank = ranks_desc(res["quality"])
    for i in order:
        h = res["rank_hist"][i]
        print(f"{res['base_rank'][i]:4d} {names[i]:9s} {res['base_scores'][i]:6.2f} "
              f"{pct(h, .05):>14d} to {pct(h, .95):<9d} {res['top3'][i]:9.0%} {qrank[i]:18d}")
    taus, mv = res["taus"], res["moved3"]
    print(f"\n{len(taus)} re-weightings (Dirichlet around equal weights)")
    print(f"  Kendall tau against baseline ranking: median {pct(taus, .5):.2f}, 5th percentile {pct(taus, .05):.2f}")
    print(f"  brands moving 3+ places: median {pct(mv, .5)}, 95th percentile {pct(mv, .95)} of {len(names)}")
    rq = res["rho_q"]
    print(f"  Spearman of composite with TRUE quality: baseline {res['base_rho_q']:.2f}; "
          f"across re-weightings median {pct(rq, .5):.2f}, range {min(rq):.2f} to {max(rq):.2f}")
    print("\nSpearman of each single metric with true quality (this world)")
    for m_i, m in enumerate(METRICS):
        print(f"  {m:15s} {spearman([r[m_i] for r in res['norm']], res['quality']):6.2f}")
    import statistics as st
    comp, per_metric, overlap = across_worlds()
    print(f"\nThe same questions over {len(comp)} simulated worlds (a single league table is one draw)")
    print(f"  composite vs true quality: mean {st.mean(comp):.2f}, sd {st.stdev(comp):.2f}, range {min(comp):.2f} to {max(comp):.2f}")
    for m in METRICS:
        print(f"  {m:15s} mean {st.mean(per_metric[m]):5.2f}, sd {st.stdev(per_metric[m]):.2f}")
    print(f"  brands in both the composite's top 3 and the true top 3: mean {st.mean(overlap):.2f} of 3 (chance: 0.60)")


if __name__ == "__main__":
    main()
