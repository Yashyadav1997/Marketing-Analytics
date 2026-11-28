"""Simulate a weekly ad-library tracker for 15 fictional brands in a fictional category.

Each brand runs a stock of ads. Every week some ads are switched off, new ones are launched, and each
new ad is pointed at a landing destination (product page, homepage, marketplace listing, quiz) drawn
from the brand's current destination mix. A few brands change that mix at some point, which is the
structural "funnel change" a tracker is trying to catch.

Two properties make the data realistic in the ways that matter for the lessons:

  * Ads persist. An ad launched under the old funnel stays in the library until it is switched off, so
    the destination mix of the ACTIVE stock lags the mix of NEW launches, most of all for brands that
    rarely switch ads off ("neglect").
  * Every ad has a true performance score, known here and never available in a real library. Attentive
    brands switch off poor performers (to a degree set by CULL_SIGNAL); neglectful brands leave
    everything running regardless. So an ad's age is informative about quality for the first kind of
    brand and not for the second. How strongly it is informative depends on a behavioural assumption
    that cannot be observed from outside, which is why the survivorship analysis sweeps it.

The snapshot a tracker sees is a thinned copy of the truth: each active ad is observed with probability
COVERAGE. Brands, names and figures are all invented and describe no real company.

    python simulate.py
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

SEED = 11_2026
BURN = 26            # weeks simulated before tracking starts, so stocks are established
WEEKS = 52           # tracked weeks
COVERAGE = 0.85      # share of active ads the tracker actually sees
DESTS = ["product", "homepage", "marketplace", "quiz"]
NAMES = ["Alder", "Birch", "Cedar", "Dune", "Ember", "Fjord", "Glade", "Harbor",
         "Iris", "Juniper", "Kestrel", "Larch", "Moss", "Nimbus", "Opal"]
N_CHANGING = 7
MIN_TV_DISTANCE = 0.35   # a funnel change must move at least this much probability mass


@dataclass
class Ad:
    brand: int
    launched: int          # absolute week (burn-in weeks are negative once shifted)
    dest: int
    perf: float            # true performance, 0 to 1
    ended: int | None = None


@dataclass
class Brand:
    name: str
    quality: float          # mean true ad performance
    neglect: float          # 0 = attentive, near 1 = leaves everything running
    launch_rate: float      # new ads per week
    base_mix: list[float]
    changes: list[tuple[int, list[float]]] = field(default_factory=list)   # (tracked week, new mix)
    search_level: float = 1000.0
    search_growth: float = 0.0   # true weekly log-growth of branded search

    def mix_at(self, week: int) -> list[float]:
        mix = self.base_mix
        for w, m in self.changes:
            if w <= week:
                mix = m
        return mix


def poisson(rng: random.Random, lam: float) -> int:
    if lam > 30:
        return max(0, round(rng.gauss(lam, math.sqrt(lam))))
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1


def _dirichlet(rng, alpha):
    g = [rng.gammavariate(a, 1.0) for a in alpha]
    s = sum(g)
    return [x / s for x in g]


def tv_distance(a, b) -> float:
    return 0.5 * sum(abs(x - y) for x, y in zip(a, b))


def make_brands(rng: random.Random) -> list[Brand]:
    brands = []
    for name in NAMES:
        neglectful = rng.random() < 0.35
        brands.append(Brand(
            name=name,
            quality=rng.uniform(0.25, 0.85),
            neglect=1.0 if neglectful else 0.0,
            launch_rate=(rng.uniform(1.0, 3.0) if neglectful else rng.uniform(3.0, 10.0)),
            base_mix=_dirichlet(rng, [4, 2, 2, 1.5]),
            search_level=math.exp(rng.gauss(7.0, 0.7)),
            search_growth=rng.gauss(0.002, 0.004),
        ))
    changers = rng.sample(range(len(brands)), N_CHANGING)
    for i in changers:
        b = brands[i]
        weeks, last = [], 0
        for _ in range(rng.choice([1, 2, 3])):
            w = rng.randint(max(last + 9, 8), WEEKS - 9) if last + 9 < WEEKS - 9 else None
            if w is None:
                break
            weeks.append(w)
            last = w
        prev = b.base_mix
        for w in weeks:
            while True:
                m = _dirichlet(rng, [1.2, 1.2, 1.2, 1.2])
                if tv_distance(prev, m) >= MIN_TV_DISTANCE:
                    break
            b.changes.append((w, m))
            prev = m
    return brands


@dataclass
class Snapshot:
    brand: int
    week: int
    n_active: int                 # observed active ads
    stock_counts: list[int]       # observed active ads by destination
    new_counts: list[int]         # observed ads launched this week, by destination
    longest_age: int              # weeks since launch of the oldest observed ad
    search: int                   # branded search volume this week (a noisy count)


@dataclass
class World:
    brands: list[Brand]
    snapshots: list[Snapshot]
    ads: list[Ad]                  # every ad ever created, with ground truth
    truth_changes: list[tuple[int, int]]   # (brand index, tracked week)


CULL_SIGNAL = 0.28   # how strongly an attentive brand's switch-off decision depends on performance
MEAN_PERF = 0.55


def survive_prob(brand: Brand, perf: float, cull_signal: float = CULL_SIGNAL) -> float:
    """Weekly chance an ad stays on. Neglectful brands (neglect = 1) never cull on performance.
    Attentive brands do, to the degree set by `cull_signal`; the baseline is shifted so the average
    survival is the same whatever the signal strength (0 means ad age carries no quality information)."""
    attentive = (0.854 - cull_signal * MEAN_PERF) + cull_signal * perf
    return brand.neglect * 0.985 + (1 - brand.neglect) * attentive


def simulate(seed: int = SEED, coverage: float = COVERAGE, weeks: int = WEEKS,
             cull_signal: float = CULL_SIGNAL) -> World:
    rng = random.Random(seed)
    brands = make_brands(rng)
    ads: list[Ad] = []
    active: list[list[Ad]] = [[] for _ in brands]
    snaps: list[Snapshot] = []
    for t in range(-BURN, weeks):
        for bi, b in enumerate(brands):
            for ad in list(active[bi]):
                if rng.random() > survive_prob(b, ad.perf, cull_signal):
                    ad.ended = t
                    active[bi].remove(ad)
            mix = b.mix_at(t)
            new_here = []
            for _ in range(poisson(rng, b.launch_rate)):
                dest = rng.choices(range(4), weights=mix)[0]
                ad = Ad(bi, t, dest, min(1.0, max(0.0, b.quality + rng.gauss(0, 0.15))))
                ads.append(ad)
                active[bi].append(ad)
                new_here.append(ad)
            if t >= 0:
                seen = [a for a in active[bi] if rng.random() < coverage]
                stock = [0] * 4
                new = [0] * 4
                for a in seen:
                    stock[a.dest] += 1
                    if a.launched == t:
                        new[a.dest] += 1
                longest = max((t - a.launched for a in seen), default=0)
                expected = b.search_level * math.exp(b.search_growth * t) * (1 + 0.15 * math.sin(2 * math.pi * t / 52))
                search = max(0, round(rng.gauss(expected, math.sqrt(expected))))
                snaps.append(Snapshot(bi, t, len(seen), stock, new, longest, search))
    truth = [(bi, w) for bi, b in enumerate(brands) for w, _ in b.changes]
    return World(brands, snaps, ads, truth)


def series(world: World, brand: int, what: str):
    """Per-week count vectors for one brand: what is 'stock' or 'new'."""
    out = []
    for s in world.snapshots:
        if s.brand == brand:
            out.append(s.stock_counts if what == "stock" else s.new_counts)
    return out


if __name__ == "__main__":
    w = simulate()
    print(f"{len(w.brands)} fictional brands, {WEEKS} tracked weeks, coverage {COVERAGE:.0%}")
    print(f"{len(w.ads):,} ads simulated; {len(w.truth_changes)} injected funnel changes in "
          f"{len({b for b, _ in w.truth_changes})} brands\n")
    print(f"{'brand':9s} {'quality':>7s} {'neglect':>7s} {'launch/wk':>9s} {'changes (week)':>16s}")
    for i, b in enumerate(w.brands):
        print(f"{b.name:9s} {b.quality:7.2f} {b.neglect:7.1f} {b.launch_rate:9.1f} "
              f"{', '.join(str(wk) for wk, _ in b.changes) or '-':>16s}")
