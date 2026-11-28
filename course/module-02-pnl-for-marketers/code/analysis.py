"""Channel waterfall, operating leverage, and the link to Module 1's payback.

    python analysis.py
"""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import model as m

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "module-01-unit-economics" / "code"))
from unit_economics import cohort_payback_month  # noqa: E402

REPEAT0, DECAY = 0.14, 0.85   # invented repeat profile: 14% repeat in month 1, decaying 15% a month


def channels(p):
    print("Contribution per 100 of gross sales, by channel")
    own, mk = m.channel_waterfall(p, "own_site"), m.channel_waterfall(p, "marketplace")
    print(f"{'':30s} {'own site':>10s} {'marketplace':>12s}")
    for k in own:
        print(f"{k:30s} {own[k]:10.1f} {mk[k]:12.1f}")


def leverage(p):
    base = m.month_pnl(p, p.orders0, p.orders0)
    print(f"\nMonth-0 P&L: net revenue {base['net_revenue']:,.0f}; contribution {base['contribution']:,.0f} "
          f"({base['contribution'] / base['net_revenue']:.1%} of net revenue); fixed {base['fixed']:,.0f}; "
          f"operating profit {base['operating_profit']:,.0f} ({base['operating_profit'] / base['net_revenue']:.1%})")
    print(f"Break-even volume: {m.break_even_orders(p):,.0f} orders a month "
          f"({m.break_even_orders(p) / p.orders0:.0%} of today's {p.orders0:,.0f})")
    print(f"Degree of operating leverage: formula {m.operating_leverage(p):.2f}, measured by bumping volume "
          f"{m.numeric_leverage(p):.2f}")
    fixed_media = replace(p, media_variable=False)
    print(f"  if media is held fixed instead of scaling with sales: formula {m.operating_leverage(fixed_media):.2f}, "
          f"measured {m.numeric_leverage(fixed_media):.2f}")
    mos = 1 - m.break_even_orders(p) / p.orders0
    print(f"  margin of safety {mos:.1%}; 1 / margin of safety = {1 / mos:.2f}")
    print(f"\n{'orders/month':>13s} {'operating profit':>17s} {'leverage':>9s}")
    for o in (6_000, 7_000, 8_000, 10_000, 16_000):
        pnl = m.month_pnl(p, o, p.orders0)
        lev = pnl["contribution"] / pnl["operating_profit"] if pnl["operating_profit"] else float("inf")
        print(f"{o:13,.0f} {pnl['operating_profit']:17,.0f} {lev:9.2f}")


def payback(p):
    u = m.unit_economics(p)
    cum = m.cumulative_gross_profit(p, REPEAT0, DECAY)
    pb = cohort_payback_month(u["loaded_cac"], cum)
    print(f"\nLoaded CAC implied by the P&L: {u['loaded_cac']:,.0f}; first-order gross profit {u['first_order_gp']:,.1f} "
          f"({u['first_order_gp'] / u['loaded_cac']:.0%} of CAC)")
    print(f"Cohort payback (repeat 14% in month 1, decaying 15% a month): {pb:.1f} months")
    print(f"Unrecovered acquisition cash created each month at month-0 volume: {m.acquisition_cash_tied_up(p):,.0f}")
    for g in (0.06, 0.10):
        months = m.run(replace(p, growth=g))
        fn = m.first_negative_cash_month(months)
        print(f"Cash runs out in month {fn} at {g:.0%} monthly growth" if fn is not None
              else f"Cash never runs out within 18 months at {g:.0%} monthly growth (lowest balance "
                   f"{min(x.closing_cash for x in months):,.0f})")
    print(f"\n{'growth/mo':>9s} {'peak unrecovered acquisition cash (cohort view)':>48s}")
    for g in (0.0, 0.03, 0.06, 0.10):
        q = replace(p, growth=g)
        need = m.cohort_funding_need(q, REPEAT0, DECAY)
        print(f"{g:9.0%} {max(need):48,.0f}   (at month {need.index(max(need))})")


if __name__ == "__main__":
    p = m.Params()
    channels(p)
    leverage(p)
    payback(p)
