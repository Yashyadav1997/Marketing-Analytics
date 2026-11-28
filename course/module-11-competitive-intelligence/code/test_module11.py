import math
import random
import statistics as st
import unittest

import detect
import league
import search
import survivorship
from simulate import (COVERAGE, MIN_TV_DISTANCE, WEEKS, Brand, poisson, series, simulate, survive_prob,
                      tv_distance)


class SimulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = simulate()

    def test_deterministic(self):
        again = simulate()
        self.assertEqual([s.stock_counts for s in again.snapshots[:50]], [s.stock_counts for s in self.w.snapshots[:50]])
        self.assertEqual(again.truth_changes, self.w.truth_changes)

    def test_shape(self):
        self.assertEqual(len(self.w.brands), 15)
        self.assertEqual(len(self.w.snapshots), 15 * WEEKS)

    def test_every_change_is_large_and_separated(self):
        for b in self.w.brands:
            prev = b.base_mix
            weeks = [w for w, _ in b.changes]
            for w, m in b.changes:
                self.assertGreaterEqual(tv_distance(prev, m), MIN_TV_DISTANCE)
                prev = m
            self.assertTrue(all(b2 - a >= 9 for a, b2 in zip(weeks, weeks[1:])))

    def test_mix_lookup_follows_changes(self):
        b = Brand("x", 0.5, 0.0, 5.0, [1, 0, 0, 0], changes=[(10, [0, 1, 0, 0])])
        self.assertEqual(b.mix_at(9), [1, 0, 0, 0])
        self.assertEqual(b.mix_at(10), [0, 1, 0, 0])

    def test_lower_coverage_sees_fewer_ads(self):
        low = simulate(coverage=0.4)
        self.assertLess(sum(s.n_active for s in low.snapshots), 0.7 * sum(s.n_active for s in self.w.snapshots))

    def test_neglect_keeps_ads_running(self):
        neg = Brand("n", 0.5, 1.0, 3.0, [.25] * 4)
        att = Brand("a", 0.5, 0.0, 3.0, [.25] * 4)
        self.assertGreater(survive_prob(neg, 0.1), survive_prob(att, 0.1))
        self.assertEqual(survive_prob(neg, 0.1), survive_prob(neg, 0.9))      # no culling on performance
        self.assertLess(survive_prob(att, 0.1), survive_prob(att, 0.9))

    def test_poisson_mean(self):
        rng = random.Random(1)
        self.assertAlmostEqual(st.mean(poisson(rng, 4.0) for _ in range(4000)), 4.0, delta=0.2)


class DetectorTests(unittest.TestCase):
    def synthetic(self, rng, mixes, weeks_each=20, n=12):
        rows = []
        for mix in mixes:
            for _ in range(weeks_each):
                c = [0] * 4
                for _ in range(n):
                    c[rng.choices(range(4), weights=mix)[0]] += 1
                rows.append(c)
        return rows

    def test_split_found_at_planted_change(self):
        rng = random.Random(3)
        rows = self.synthetic(rng, [[.7, .1, .1, .1], [.1, .1, .1, .7]])
        g, tau = detect.best_split(rows)
        self.assertTrue(abs(tau - 20) <= 2)
        self.assertLess(detect.permutation_p(rows, g, random.Random(1)), 0.01)

    def test_no_change_not_flagged(self):
        rng = random.Random(4)
        rows = self.synthetic(rng, [[.4, .3, .2, .1]], weeks_each=40)
        self.assertEqual(detect.find_changes(rows, random.Random(2)), [])

    def test_two_changes_found(self):
        rng = random.Random(5)
        rows = self.synthetic(rng, [[.7, .1, .1, .1], [.1, .7, .1, .1], [.1, .1, .1, .7]])
        found = detect.find_changes(rows, random.Random(2))
        self.assertEqual(len(found), 2)
        self.assertTrue(abs(found[0] - 20) <= 2 and abs(found[1] - 40) <= 2)

    def test_scoring_one_to_one(self):
        truth = [(0, 20), (1, 30)]
        # (0, 23) duplicates a change already matched by (0, 22); (1, 40) is 10 weeks late but inside the window
        s = detect.score([(0, 22), (0, 23), (1, 40)], truth)
        self.assertEqual(s["caught"], 2)
        self.assertAlmostEqual(s["precision"], 2 / 3)
        self.assertAlmostEqual(s["recall"], 1.0)
        self.assertEqual(s["delays"], [2, 10])
        # a detection outside the window is a false alarm
        self.assertEqual(detect.score([(1, 50)], truth)["caught"], 0)

    def test_launch_detector_is_precise_on_shipped_world(self):
        w = simulate()
        det = detect.detect_all(w, "new")
        s = detect.score(det, w.truth_changes)
        self.assertGreaterEqual(s["precision"], 0.9)
        self.assertGreaterEqual(s["recall"], 0.6)
        self.assertEqual(detect.brand_false_alarm_rate(det, w), 0.0)

    def test_stock_series_breaks_exchangeability(self):
        w = simulate()
        det = detect.detect_all(w, "stock")
        self.assertGreater(detect.brand_false_alarm_rate(det, w), 0.5)
        self.assertLess(detect.score(det, w.truth_changes)["precision"], 0.5)


class LeagueTests(unittest.TestCase):
    def test_rank_statistics(self):
        self.assertAlmostEqual(league.kendall_tau([1, 2, 3, 4], [1, 2, 3, 4]), 1.0)
        self.assertAlmostEqual(league.kendall_tau([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        self.assertAlmostEqual(league.spearman([1, 2, 3], [3, 2, 1]), -1.0)
        self.assertEqual(league.average_ranks([5, 5, 7]), [1.5, 1.5, 3.0])

    def test_weight_draws_are_valid(self):
        for w in league.weight_draws(50):
            self.assertAlmostEqual(sum(w), 1.0)
            self.assertTrue(all(x > 0 for x in w))

    def test_composite_and_ranks(self):
        norm = [[1.0, 0.0], [0.0, 1.0], [0.5, 0.5]]
        self.assertEqual(league.ranks_desc(league.composite(norm, [1.0, 0.0])), [1, 3, 2])
        self.assertEqual(league.ranks_desc(league.composite(norm, [0.0, 1.0])), [3, 1, 2])

    def test_ranking_is_not_stable_under_reweighting(self):
        res = league.sensitivity(simulate(), n_draws=300)
        self.assertLess(st.median(res["taus"]), 0.95)
        self.assertGreaterEqual(max(res["moved3"]), 4)
        self.assertTrue(all(0 <= t <= 1 for t in res["top3"]))


class SurvivorshipAndSearchTests(unittest.TestCase):
    def test_age_informative_only_when_brands_cull_on_performance(self):
        rows = survivorship.sweep(signals=(0.0, 0.28), seeds=range(401, 406))
        (_, rho0, h0, n0), (_, rho1, h1, n1) = rows
        self.assertLess(abs(rho0), 0.15)
        self.assertGreater(rho1, 0.3)
        self.assertGreater(h1 / n1, h0 / n0 + 0.15)

    def test_log_slope_exact_on_exponential(self):
        counts = [100 * math.exp(0.02 * t) for t in range(30)]
        b, se = search.log_slope(counts)
        self.assertAlmostEqual(b, 0.02, places=6)
        self.assertLess(se, 1e-6)

    def test_tool_noise_degrades_growth_ranking(self):
        w = simulate(seed=501)
        clean = search.analyse(w, 0.0)["rho_first_vs_true"]
        noisy = search.analyse(w, 0.5, seed=2)["rho_first_vs_true"]
        self.assertGreater(clean, noisy + 0.2)


if __name__ == "__main__":
    unittest.main()
