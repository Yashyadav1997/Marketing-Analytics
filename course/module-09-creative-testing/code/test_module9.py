import unittest
from collections import Counter

import creative_tests as ct
import reviews as rv


class Primitives(unittest.TestCase):
    def test_wilson_contains_point_and_is_ordered(self):
        lo, hi = rv.wilson(30, 100)
        self.assertTrue(lo < 0.30 < hi)
        self.assertEqual(rv.wilson(0, 0), (0.0, 0.0))

    def test_tagger_rules(self):
        lex = {"a": {"x", "y"}, "b": {"z"}}
        self.assertEqual(rv.tag(["x", "q"], lex), "a")
        self.assertEqual(rv.tag(["q", "r"], lex), "untagged")
        self.assertEqual(rv.tag(["x", "z"], lex), "untagged")      # tie
        self.assertEqual(rv.tag(["x", "y", "z"], lex), "a")

    def test_purity_perfect_and_worst(self):
        reviews = [("a", []), ("a", []), ("b", []), ("b", [])]
        self.assertEqual(rv.purity(reviews, [0, 0, 1, 1]), 1.0)
        self.assertEqual(rv.purity(reviews, [0, 1, 0, 1]), 0.5)

    def test_kmeans_separates_obvious_groups(self):
        docs = [("a", ["red", "red", "rose"])] * 20 + [("b", ["blue", "navy", "blue"])] * 20
        vecs, _ = rv.tfidf(docs, min_df=2)
        assign, _, _ = rv.kmeans(vecs, 2, seed=0)
        self.assertEqual(len(set(assign[:20])), 1)
        self.assertEqual(len(set(assign[20:])), 1)
        self.assertNotEqual(assign[0], assign[-1])

    def test_max_df_drops_common_words(self):
        docs = [("a", ["common", "rare1"]), ("a", ["common", "rare1"]), ("b", ["common", "rare2"]), ("b", ["common", "rare2"])]
        _, vocab = rv.tfidf(docs, min_df=2, max_df_frac=0.9)
        self.assertNotIn("common", vocab)


class Reviews(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reviews = rv.simulate()
        cls.res, cls.pred = rv.evaluate_tagger(cls.reviews)

    def test_deterministic(self):
        self.assertEqual(rv.simulate()[:20], self.reviews[:20])

    def test_lexicon_tagger_is_precise_but_misses_half(self):
        for s, r in self.res.items():
            self.assertGreater(r["precision"], 0.88, s)
            self.assertTrue(0.40 < r["recall"] < 0.70, s)

    def test_prevalence_is_underestimated(self):
        for s, r in self.res.items():
            self.assertLess(r["tagged_share"], 0.75 * r["true_share"], s)

    def test_unequal_lexicon_coverage_scrambles_the_ranking(self):
        cov = {"gifting": 2, "pre_event": 4, "post_baby": 4, "seasonal": 7, "travel": 4, "work_stress": 4}
        lex = {s: set(w[: cov[s]]) for s, (_, w) in rv.SITUATIONS.items()}
        pred = Counter(rv.tag(t, lex) for _, t in self.reviews)
        truth = Counter(tr for tr, _ in self.reviews)
        by_truth = sorted(rv.SITUATIONS, key=lambda s: -truth[s])
        by_tag = sorted(rv.SITUATIONS, key=lambda s: -pred[s])
        self.assertEqual(by_truth.index("gifting"), 1)
        self.assertGreaterEqual(by_tag.index("gifting"), 3)

    def test_richer_text_clusters_better(self):
        poor = rv.stability(self.reviews, k=6, seeds=range(3), max_df_frac=0.2)
        rich = rv.stability(rv.simulate(words_per_review=(3, 4)), k=6, seeds=range(3), max_df_frac=0.2)
        self.assertGreater(sorted(p for p, _ in rich)[1], sorted(p for p, _ in poor)[1] + 0.2)


class CreativeTests(unittest.TestCase):
    def test_power_link(self):
        self.assertAlmostEqual(ct.n_per_arm(ct.P0, 0.08), 124_888, delta=1_500)

    def test_winners_curse_at_small_n(self):
        s = ct.summarise(5_000, reps=500)
        self.assertGreater(s["mean_observed"], s["mean_true"] + 0.08)

    def test_curse_fades_when_powered(self):
        s = ct.summarise(80_000, reps=500)
        self.assertLess(abs(s["mean_observed"] - s["mean_true"]), 0.03)
        self.assertGreater(s["picked_a_helpful"], 0.99)

    def test_underpowered_programmes_pick_nulls_often(self):
        s = ct.summarise(5_000, reps=500)
        self.assertGreater(s["picked_null_or_harmful"], 0.2)

    def test_confirmation_inflated_when_underpowered(self):
        s = ct.summarise(5_000, confirm_n=5_000, reps=800)
        self.assertGreater(s["mean_confirm_if_shipped"], 2 * s["mean_true_if_shipped"])
        self.assertLess(s["ship_rate"], 0.25)

    def test_thompson_earns_more_during_the_test(self):
        t = ct.thompson_vs_equal(total=104_000, reps=25, seed=3)
        self.assertGreater(t["thompson"]["conversions_during_test"], t["equal"]["conversions_during_test"])


if __name__ == "__main__":
    unittest.main()
