import copy
import unittest
from datetime import date

import decisions as dc
import kpi_tree as kt
from ledger import load, review


class TreeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load()
        cls.tree = cls.d["tree"]

    def test_arithmetic(self):
        v = kt.values(self.tree)
        self.assertAlmostEqual(v["revenue"], 9_200_000)
        self.assertAlmostEqual(v["gross_profit"], 4_784_000)
        self.assertAlmostEqual(v["marketing_cost"], 2_360_000)
        self.assertAlmostEqual(v["contribution"], 2_424_000)

    def test_multiplicative_drivers_share_one_elasticity(self):
        e = kt.elasticities(self.tree)
        expected = 4_784_000 / 2_424_000
        for name in ("sessions", "conversion_rate", "aov", "gross_margin"):
            self.assertAlmostEqual(e[name], expected, delta=0.03)
        self.assertLess(e["media"], 0)
        self.assertAlmostEqual(e["media"], -2_000_000 / 2_424_000, delta=0.02)

    def test_dashboard_mismatch_detected(self):
        names = {r[0] for r in kt.reconcile(self.tree, self.d["dashboard_reported"])}
        self.assertEqual(names, {"marketing_cost", "contribution"})

    def test_consistent_dashboard_passes(self):
        good = kt.values(self.tree)
        self.assertEqual(kt.reconcile(self.tree, {k: good[k] for k in ("revenue", "contribution")}), [])

    def test_bad_op_raises(self):
        with self.assertRaises(ValueError):
            kt.evaluate({"name": "x", "op": "mystery", "children": [{"name": "a", "value": 1}]})


class LedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load()

    def codes(self, findings, code):
        return {f[2] for f in findings if f[1] == code}

    def test_expected_findings(self):
        f = review(self.d)
        self.assertEqual(self.codes(f, "ASSUMPTION_NO_TEST"), {"A4", "A6"})
        self.assertEqual(self.codes(f, "REVIEW_OVERDUE"), {"A2", "A5"})
        self.assertEqual(self.codes(f, "EVENT_NOT_TRACKED"), {"marketplace_12m_value"})
        self.assertEqual(self.codes(f, "KPI_NO_DECISION"), {"revenue", "social_followers"})
        self.assertEqual(self.codes(f, "ASSUMPTION_NO_KPI"), {"A6"})

    def test_overdue_depends_on_date(self):
        self.assertEqual(self.codes(review(self.d, today=date(2026, 10, 1)), "REVIEW_OVERDUE"), set())

    def test_tracking_the_event_clears_the_finding(self):
        f = review(self.d, tracked_events=["page_view", "purchase", "marketplace_order"])
        self.assertEqual(self.codes(f, "EVENT_NOT_TRACKED"), set())

    def test_unknown_assumption_reference_flagged(self):
        d = copy.deepcopy(self.d)
        d["kpis"][0]["assumptions"] = ["A99"]
        self.assertEqual(self.codes(review(d), "UNKNOWN_ASSUMPTION"), {"repeat_purchase_rate"})

    def test_severity_ordering(self):
        sev = [f[0] for f in review(self.d)]
        self.assertEqual(sev, sorted(sev, key=["high", "medium", "info"].index))


class DecisionTests(unittest.TestCase):
    def test_brier_extremes(self):
        self.assertEqual(dc.brier([1, 0, 1], [1, 0, 1]), 0.0)
        self.assertEqual(dc.brier([0.5] * 4, [1, 0, 1, 0]), 0.25)

    def test_recalibrate_identity(self):
        p = [0.1, 0.5, 0.9]
        for a, b in zip(dc.recalibrate(p, 1.0), p):
            self.assertAlmostEqual(a, b)

    def test_calibration_table_accounts_for_everything(self):
        stated, _, outcomes = dc.simulate_team()
        self.assertEqual(sum(r[2] for r in dc.calibration_table(stated, outcomes)), len(stated))

    def test_overconfident_team_detected(self):
        stated, _, outcomes = dc.simulate_team()
        top = [r for r in dc.calibration_table(stated, outcomes) if r[0] >= 0.8][0]
        self.assertGreater(top[3] - top[4], 0.10)    # says ~90%, happens well under that
        bottom = dc.calibration_table(stated, outcomes)[0]
        self.assertGreater(bottom[4] - bottom[3], 0.08)

    def test_fitted_shrinkage_pulls_in(self):
        stated, _, outcomes = dc.simulate_team()
        self.assertLess(dc.fit_shrinkage(stated[:200], outcomes[:200]), 1.0)

    def test_oracle_beats_team(self):
        stated, true, outcomes = dc.simulate_team()
        self.assertLess(dc.brier(true, outcomes), dc.brier(stated, outcomes))


if __name__ == "__main__":
    unittest.main()
