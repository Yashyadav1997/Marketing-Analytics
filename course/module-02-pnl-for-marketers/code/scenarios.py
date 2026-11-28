"""Growth scenarios: profit versus cash. Writes ../data/scenario_results.csv.

    python scenarios.py
"""

from __future__ import annotations

import csv
from dataclasses import replace
from pathlib import Path

import model as m

DATA = Path(__file__).resolve().parent.parent / "data"
GROWTH = (0.0, 0.03, 0.06, 0.10)


def summarise(g: float, **over):
    p = replace(m.Params(), growth=g, **over)
    months = m.run(p)
    low = min(months, key=lambda x: x.closing_cash)
    return p, months, dict(
        growth=g,
        month0_profit=months[0].operating_profit,
        month17_profit=months[-1].operating_profit,
        months_profitable=sum(1 for x in months if x.operating_profit > 0),
        cumulative_profit=sum(x.operating_profit for x in months),
        cash_change=months[-1].closing_cash - p.opening_cash,
        lowest_cash=low.closing_cash,
        lowest_cash_month=low.t,
        funding_gap=m.funding_gap(months),
        months_cash_negative_flow=sum(1 for x in months if x.cash_flow < 0),
    )


def main():
    print("18 months, opening cash 6,000,000. Money in rupees; every figure invented.\n")
    print(f"{'growth/mo':>9s} {'profit m0':>10s} {'profit m17':>11s} {'profitable months':>18s} "
          f"{'cum. profit':>12s} {'cash change':>12s} {'lowest cash':>12s} {'funding gap':>12s}")
    rows = []
    for g in GROWTH:
        _, _, s = summarise(g)
        rows.append(s)
        print(f"{g:9.0%} {s['month0_profit']:10,.0f} {s['month17_profit']:11,.0f} {s['months_profitable']:18d} "
              f"{s['cumulative_profit']:12,.0f} {s['cash_change']:12,.0f} {s['lowest_cash']:12,.0f} {s['funding_gap']:12,.0f}")
    DATA.mkdir(exist_ok=True)
    with (DATA / "scenario_results.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print("\nWhere the cash goes (cumulative over 18 months)")
    print(f"{'growth/mo':>9s} {'op. profit':>12s} {'stock bought ahead':>19s} {'owed by marketplaces':>21s} {'= cash change':>14s}")
    for g in GROWTH:
        p, months, _ = summarise(g)
        b = m.bridge(p, months)
        print(f"{g:9.0%} {b['operating_profit']:12,.0f} {-b['inventory_build'] + 0.0:19,.0f} {-b['receivable_build'] + 0.0:21,.0f} {b['cash_change']:14,.0f}")


if __name__ == "__main__":
    main()
