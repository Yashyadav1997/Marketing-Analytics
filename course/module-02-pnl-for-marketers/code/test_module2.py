import sys
import unittest
from dataclasses import replace
from pathlib import Path

import model as m

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "module-01-unit-economics" / "code"))
from unit_economics import cohort_payback_month  # noqa: E402


def run(**kw):
    p = replace(m.Params(), **kw)
    return p, m.run(p)


class Mechanics(unittest.TestCase):
    def test_delay_split(self):
        self.assertEqual(m.delay_split(45), [(1, 0.5), (1 + 1, 0.5)])
        self.assertEqual(m.delay_split(30), [(1, 1.0)])
        self.assertEqual(m.delay_split(0), [(0, 1.0)])

    def test_pnl_identities(self):
        for x in m.run(m.Params(growth=0.05)):
            self.assertAlmostEqual(x.gross_profit, x.net_revenue - x.cogs)
            self.assertAlmostEqual(x.contribution, x.gross_profit - x.commission - x.media)
            self.assertAlmostEqual(x.operating_profit, x.contribution - x.fixed)

    def test_deterministic(self):
        a = [x.closing_cash for x in m.run(m.Params(growth=0.07))]
        b = [x.closing_cash for x in m.run(m.Params(growth=0.07))]
        self.assertEqual(a, b)

    def test_steady_state_cash_equals_profit(self):
        _, months = run(growth=0.0)
        for x in months:
            self.assertAlmostEqual(x.cash_flow, x.operating_profit, places=4)

    def test_bridge_identity_holds(self):
        for g in (0.0, 0.03, 0.10):
            p, months = run(growth=g)
            b = m.bridge(p, months)
            self.assertAlmostEqual(b["operating_profit"] - b["inventory_build"] - b["receivable_build"],
                                   b["cash_change"], places=3)


class ProfitVersusCash(unittest.TestCase):
    def test_profitable_every_month_yet_short_of_cash(self):
        p, months = run(growth=0.10)
        self.assertTrue(all(x.operating_profit > 0 for x in months))
        self.assertGreater(m.funding_gap(months), 0)
        self.assertLess(months[-1].closing_cash - p.opening_cash, 0)
        self.assertIsNotNone(m.first_negative_cash_month(months))

    def test_no_growth_never_short(self):
        _, months = run(growth=0.0)
        self.assertEqual(m.funding_gap(months), 0.0)
        self.assertIsNone(m.first_negative_cash_month(months))

    def test_more_growth_more_profit_but_less_cash(self):
        profits, cash = [], []
        for g in (0.0, 0.03, 0.06, 0.10):
            p, months = run(growth=g)
            profits.append(sum(x.operating_profit for x in months))
            cash.append(months[-1].closing_cash)
        self.assertEqual(profits, sorted(profits))
        self.assertEqual(cash, sorted(cash, reverse=True))

    def test_payment_terms_move_cash_not_profit(self):
        base_p, base = run(growth=0.10)
        _, slower_supplier = run(growth=0.10, supplier_pay_months=2)
        _, longer_lead = run(growth=0.10, inventory_lead_months=5)
        _, fast_payout = run(growth=0.10, marketplace_payout_days=7)
        low = lambda ms: min(x.closing_cash for x in ms)
        self.assertGreater(low(slower_supplier), low(base))
        self.assertLess(low(longer_lead), low(base))
        self.assertGreater(low(fast_payout), low(base))
        total_profit = lambda ms: sum(x.operating_profit for x in ms)
        self.assertAlmostEqual(total_profit(slower_supplier), total_profit(base), places=3)
        self.assertAlmostEqual(total_profit(fast_payout), total_profit(base), places=3)


class Leverage(unittest.TestCase):
    def test_formula_matches_measurement(self):
        for media_variable in (True, False):
            p = replace(m.Params(), media_variable=media_variable)
            self.assertAlmostEqual(m.operating_leverage(p), m.numeric_leverage(p), places=3)

    def test_fixed_media_raises_leverage(self):
        self.assertGreater(m.operating_leverage(replace(m.Params(), media_variable=False)),
                           m.operating_leverage(m.Params()))

    def test_leverage_is_inverse_of_margin_of_safety(self):
        p = m.Params()
        mos = 1 - m.break_even_orders(p) / p.orders0
        self.assertAlmostEqual(m.operating_leverage(p), 1 / mos, places=6)

    def test_break_even_gives_zero_profit(self):
        p = m.Params()
        self.assertAlmostEqual(m.month_pnl(p, m.break_even_orders(p), p.orders0)["operating_profit"], 0.0, places=4)


class ChannelsAndModuleOneLink(unittest.TestCase):
    def test_channel_waterfall(self):
        p = m.Params()
        self.assertAlmostEqual(m.channel_waterfall(p, "own_site")["contribution"], 12.0)
        self.assertAlmostEqual(m.channel_waterfall(p, "marketplace")["contribution"], 21.0)
        self.assertEqual(m.channel_waterfall(p, "marketplace")["days until cash"], 45.0)
        with self.assertRaises(ValueError):
            m.channel_waterfall(p, "pop-up")

    def test_unit_economics_match_module_one_case(self):
        u = m.unit_economics(m.Params())
        self.assertAlmostEqual(u["first_order_gp"], 494.5)
        self.assertTrue(800 < u["loaded_cac"] < 870)

    def test_cumulative_profit_curve(self):
        cum = m.cumulative_gross_profit(m.Params(), 0.14, 0.85)
        self.assertAlmostEqual(cum[0], 494.5)
        gains = [b - a for a, b in zip(cum, cum[1:])]
        self.assertTrue(all(g > 0 for g in gains))
        self.assertTrue(all(g2 < g1 for g1, g2 in zip(gains, gains[1:])))

    def test_payback_uses_module_one_function(self):
        p = m.Params()
        pb = cohort_payback_month(m.unit_economics(p)["loaded_cac"], m.cumulative_gross_profit(p, 0.14, 0.85))
        self.assertTrue(7 < pb < 10)

    def test_cohort_funding_plateaus_without_growth_and_rises_with_it(self):
        flat = m.cohort_funding_need(m.Params(), 0.14, 0.85)
        self.assertAlmostEqual(flat[-1], flat[-3], delta=0.01 * flat[-1])
        fast = m.cohort_funding_need(replace(m.Params(), growth=0.10), 0.14, 0.85)
        self.assertGreater(max(fast), 3 * max(flat))


class ReconcilesToModuleTen(unittest.TestCase):
    def test_same_business_different_cut(self):
        """Module 10's tree ignores returns and marketplace commission and treats all marketing as one
        cost. Rebuild its contribution from this model's lines and confirm the difference is exactly
        refunds + commission, less the small media difference from rounding the blended media rate."""
        import json
        d = json.loads((Path(__file__).resolve().parents[2] / "module-10-analytics-strategy" / "data"
                        / "lumen_strategy.json").read_text())
        leaves = {}
        def walk(n):
            if "value" in n:
                leaves[n["name"]] = n["value"]
            for c in n.get("children", []):
                walk(c)
        walk(d["tree"])
        m10_contribution = (leaves["sessions"] * leaves["conversion_rate"] * leaves["aov"] * leaves["gross_margin"]
                            - (leaves["media"] + leaves["agency_fees"] + leaves["creative"] + leaves["tools"]))
        p = m.Params()
        pnl = m.month_pnl(p, p.orders0, p.orders0)
        here = pnl["contribution"] - p.fixed_marketing          # contribution after ALL marketing
        media_gap = leaves["media"] - pnl["media"]
        self.assertAlmostEqual(m10_contribution - pnl["refunds"] - pnl["commission"] + media_gap, here, places=3)


if __name__ == "__main__":
    unittest.main()
