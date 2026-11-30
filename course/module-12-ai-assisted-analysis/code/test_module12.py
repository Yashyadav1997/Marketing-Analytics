import random
import unittest

import analyst as A
import claims as C
import evaluate as E
import gates as G
import questions as Q
import shop_db
import visibility as V


class Database(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = shop_db.build()
        cls.addClassCleanup(cls.db.close)

    def test_deterministic(self):
        again = shop_db.build()
        self.assertEqual(again.execute("SELECT SUM(gross_value) FROM orders").fetchone(),
                         self.db.execute("SELECT SUM(gross_value) FROM orders").fetchone())

    def test_ledger_matches_definition(self):
        for month, rev in self.db.execute("SELECT month, net_revenue FROM ledger_monthly"):
            direct = self.db.execute("SELECT SUM(gross_value-discount) FROM orders WHERE status='delivered' AND substr(order_date,1,7)=?", (month,)).fetchone()[0]
            self.assertAlmostEqual(rev, round(direct, 2), places=1)

    def test_some_customers_have_null_channel_and_none_ordered(self):
        self.assertGreater(self.db.execute("SELECT COUNT(*) FROM customers WHERE channel IS NULL").fetchone()[0], 50)
        self.assertGreater(self.db.execute("SELECT COUNT(*) FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM orders)").fetchone()[0], 200)


class QuestionBank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = shop_db.build()
        cls.addClassCleanup(cls.db.close)
        cls.gold = E.gold_results(cls.db)

    def test_gold_runs_everywhere(self):
        for q in Q.QUESTIONS:
            self.assertEqual(A.execute(self.db, q.gold)[0], "ok", q.qid)

    def test_equivalents_match_gold(self):
        for q in Q.QUESTIONS:
            for sql in q.equivalent:
                self.assertEqual(A.execute(self.db, sql)[1], self.gold[q.qid], q.qid)

    def test_wrong_variants_really_differ_except_known_coincidence(self):
        coincidences = []
        for q in Q.QUESTIONS:
            for mode, sql in q.wrong:
                status, rows = A.execute(self.db, sql)
                if status == "ok" and rows == self.gold[q.qid]:
                    coincidences.append((q.qid, mode))
        self.assertEqual({c[0] for c in coincidences}, {"Q9"})     # right answer, wrong query

    def test_bad_column_variants_error(self):
        for q in Q.QUESTIONS:
            for mode, sql in q.wrong:
                if mode == "bad_column":
                    self.assertEqual(A.execute(self.db, sql)[0], "error")

    def test_most_wrong_answers_run_silently(self):
        silent = total = 0
        for q in Q.QUESTIONS:
            for mode, sql in q.wrong:
                total += 1
                silent += A.execute(self.db, sql)[0] == "ok"
        self.assertGreater(silent / total, 0.85)


class Gates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = shop_db.build()
        cls.addClassCleanup(cls.db.close)
        cls.rows, cls.gold = E.collect(cls.db, n_per_q=60)

    def test_analyst_accuracy_near_configured(self):
        acc = sum(ok for _, _, ok in self.rows) / len(self.rows)
        self.assertTrue(0.62 < acc < 0.82, acc)

    def test_execution_gate_misses_nearly_everything(self):
        g = E.gate_table(self.db, self.rows)["executes"]
        self.assertLess(g["catches"], 0.05)

    def test_control_total_catches_where_it_applies_and_never_rejects_right_answers(self):
        g = E.gate_table(self.db, self.rows)["control total"]
        self.assertAlmostEqual(g["catches"], g["applies_to"], places=2)
        self.assertEqual(g["false_rejects"], 0.0)
        self.assertLess(g["applies_to"], 0.5)

    def test_combined_gate_improves_accepted_accuracy_modestly(self):
        t = E.gate_table(self.db, self.rows)
        base = sum(ok for _, _, ok in self.rows) / len(self.rows)
        self.assertGreater(t["ALL COMBINED"]["accepted_accuracy"], base + 0.03)
        self.assertLess(t["ALL COMBINED"]["accepted_accuracy"], 0.95)

    def test_plurality(self):
        a = lambda rows: A.Answer("", "gold", "ok", rows)
        top, share = G.plurality([a((1,)), a((1,)), a((2,))])
        self.assertEqual(top, (1,))
        self.assertAlmostEqual(share, 2 / 3)

    def test_voting_helps_easy_questions_more_than_hard_ones(self):
        r = E.self_consistency_by_question(self.db, self.gold, trials=80)
        gain = lambda k: r[k]["majority"] - r[k]["single"]
        self.assertGreater(gain("Q1") + gain("Q3"), 0)
        self.assertLess(r["Q6"]["majority"], 0.7)
        self.assertLess(r["Q6"]["unanimous"], 0.2)

    def test_wilson_interval_width_shrinks_with_n(self):
        w = lambda n: (lambda lo, hi: hi - lo)(*E.wilson(int(0.7 * n), n))
        self.assertGreater(w(10), w(50))
        self.assertGreater(w(50), w(200))


class Visibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = V.make_world(n_prompts=1500)

    def test_truth_ordered_by_intercept(self):
        t = self.world["truth"]
        self.assertEqual(t, sorted(t, reverse=True))

    def test_design_effect_exceeds_one_for_repeated_runs(self):
        deff, _ = V.design_effect(self.world, 40, 5)
        self.assertGreater(deff, 1.3)

    def test_design_effect_near_one_with_single_runs(self):
        deff, _ = V.design_effect(self.world, 100, 1)
        self.assertLess(deff, 1.5)

    def test_naive_intervals_undercover_with_few_prompts_many_runs(self):
        c = V.coverage(self.world, 20, 10, brands=(0,), reps=150)[0]
        self.assertLess(c["naive_cov"], 0.88)
        self.assertGreater(c["boot_cov"], c["naive_cov"] + 0.05)

    def test_more_prompts_beat_more_repeats_for_the_same_runs(self):
        a = V.coverage(self.world, 20, 10, brands=(0,), reps=80)[0]["boot_w"]
        b = V.coverage(self.world, 100, 2, brands=(0,), reps=80)[0]["boot_w"]
        self.assertLess(b, a)


class Claims(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = shop_db.build()
        cls.addClassCleanup(cls.db.close)
        cls.claims = C.generate(cls.db)

    def modes(self, mode):
        return [c for c in self.claims if c.mode == mode]

    def test_correct_claims_never_flagged(self):
        for L in (1, 2, 3):
            self.assertFalse(any(C.verify(self.db, c, L) for c in self.modes("correct")))

    def test_l1_misses_wrong_query_but_catches_magnitude_and_fabrication(self):
        self.assertFalse(any(C.verify(self.db, c, 1) for c in self.modes("wrong_query_consistent")))
        for mode in ("magnitude", "fabricated", "rounding_drift"):
            self.assertTrue(all(C.verify(self.db, c, 1) for c in self.modes(mode)), mode)

    def test_l2_catches_revenue_but_not_rate_wrong_queries(self):
        wq = self.modes("wrong_query_consistent")
        rev = [c for c in wq if c.family == "revenue"]
        rate = [c for c in wq if c.family == "cancel_rate"]
        self.assertTrue(all(C.verify(self.db, c, 2) for c in rev))
        self.assertFalse(any(C.verify(self.db, c, 2) for c in rate))

    def test_causal_claims_need_a_human(self):
        causal = self.modes("causal_claim")
        self.assertFalse(any(C.verify(self.db, c, 2) for c in causal))
        self.assertTrue(all(C.verify(self.db, c, 3) for c in causal))

    def test_some_wrong_claims_survive_every_level(self):
        bad = [c for c in self.claims if c.mode != "correct"]
        self.assertGreater(sum(not C.verify(self.db, c, 3) for c in bad), 0)


if __name__ == "__main__":
    unittest.main()
