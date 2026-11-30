"""Verifying the numbers in a machine-written report, and what verification cannot see.

A report is a list of claims. Numeric claims cite a SQL query. A claim-writing agent (simulated, with
stated error modes) is checked at three levels:

  L1  recompute the cited query and compare it with the number written in the report
  L2  L1, plus compare revenue claims with finance's independent monthly ledger
  L3  L2, plus send every claim that cannot be recomputed (causal statements) to a human

The point is the pattern of what each level misses. In particular, a claim that cites the *wrong*
query passes L1 by construction, because the number and the query agree with each other.

    python claims.py
"""

from __future__ import annotations

import random
from dataclasses import dataclass

import shop_db
from analyst import execute

MONTHS = ["2026-02", "2026-03", "2026-04", "2026-05", "2026-06"]
TOL = 0.006      # 3-significant-figure rounding stays inside this

SQL = {
    "revenue": ("SELECT SUM(gross_value-discount) FROM orders WHERE status='delivered' AND substr(order_date,1,7)='{m}'",
                "SELECT SUM(gross_value-discount) FROM orders WHERE substr(order_date,1,7)='{m}'"),          # right, tempting-wrong
    "cancel_rate": ("SELECT 1.0*SUM(status='cancelled')/COUNT(*) FROM orders WHERE substr(order_date,1,7)='{m}'",
                    "SELECT 1.0*SUM(status='cancelled')/SUM(status='delivered') FROM orders WHERE substr(order_date,1,7)='{m}'"),
}
MODES = {"correct": 0.55, "rounding_drift": 0.07, "magnitude": 0.05, "stale_period": 0.08,
         "fabricated": 0.05, "wrong_query_consistent": 0.12, "causal_claim": 0.08}


@dataclass
class Claim:
    family: str          # revenue | cancel_rate | causal
    month: str
    number: float | None
    sql: str | None
    mode: str


def sig3(x: float) -> float:
    return float(f"{x:.3g}")


def value(db, family, month, wrong=False):
    return execute(db, SQL[family][1 if wrong else 0].format(m=month))[1][0][0]


def generate(db, n: int = 600, seed: int = 7):
    rng = random.Random(seed)
    names, weights = list(MODES), list(MODES.values())
    claims = []
    for _ in range(n):
        mode = rng.choices(names, weights)[0]
        month = rng.choice(MONTHS)
        if mode == "causal_claim":
            claims.append(Claim("causal", month, None, None, mode))
            continue
        fam = rng.choice(["revenue", "cancel_rate"])
        gold_sql = SQL[fam][0].format(m=month)
        true = value(db, fam, month)
        if mode == "correct":
            claims.append(Claim(fam, month, sig3(true), gold_sql, mode))
        elif mode == "rounding_drift":
            claims.append(Claim(fam, month, sig3(true * (1 + rng.choice([-1, 1]) * rng.uniform(0.03, 0.08))), gold_sql, mode))
        elif mode == "magnitude":
            claims.append(Claim(fam, month, sig3(true * rng.choice([10, 0.1])), gold_sql, mode))
        elif mode == "stale_period":
            prev = MONTHS[max(0, MONTHS.index(month) - 1)] if month != MONTHS[0] else "2026-01"
            claims.append(Claim(fam, month, sig3(value(db, fam, prev)), gold_sql, mode))
        elif mode == "fabricated":
            claims.append(Claim(fam, month, sig3(true * rng.uniform(0.8, 1.2)), None, mode))
        elif mode == "wrong_query_consistent":
            wrong_sql = SQL[fam][1].format(m=month)
            claims.append(Claim(fam, month, sig3(value(db, fam, month, wrong=True)), wrong_sql, mode))
    return claims


def verify(db, c: Claim, level: int) -> bool:
    """True means the claim is FLAGGED (needs attention)."""
    if c.family == "causal":
        return level >= 3                      # only L3 routes un-recomputable claims to a person
    if c.sql is None:
        return True                            # unsupported: no query cited
    got = execute(db, c.sql)[1][0][0]
    if abs(got - c.number) > TOL * abs(got):
        return True                            # L1: the number does not match its own query
    if level >= 2 and c.family == "revenue":
        ledger = db.execute("SELECT net_revenue FROM ledger_monthly WHERE month=?", (c.month,)).fetchone()[0]
        if abs(c.number - ledger) > TOL * ledger:
            return True                        # L2: the number disagrees with the independent ledger
    return False


def main():
    db = shop_db.build()
    claims = generate(db)
    bad = [c for c in claims if c.mode != "correct"]
    print(f"{len(claims)} claims in simulated reports; {len(bad)} are wrong or unverifiable ({len(bad) / len(claims):.0%})\n")
    print(f"{'error mode':24s} {'n':>5s} {'caught by L1':>13s} {'by L2':>7s} {'by L3':>7s}")
    for mode in MODES:
        if mode == "correct":
            continue
        grp = [c for c in claims if c.mode == mode]
        row = [sum(verify(db, c, L) for c in grp) / len(grp) for L in (1, 2, 3)]
        print(f"{mode:24s} {len(grp):5d} {row[0]:13.0%} {row[1]:7.0%} {row[2]:7.0%}")
    print("\nWhat gets through each level, and what it costs")
    print(f"{'level':6s} {'wrong claims passed':>20s} {'correct claims flagged':>23s} {'claims flagged for review':>27s}")
    good = [c for c in claims if c.mode == "correct"]
    for L in (1, 2, 3):
        passed = sum(not verify(db, c, L) for c in bad) / len(bad)
        fp = sum(verify(db, c, L) for c in good) / len(good)
        human = sum(verify(db, c, L) for c in claims) / len(claims)
        print(f"L{L:<5d} {passed:20.0%} {fp:23.0%} {human:27.0%}")
    print("\nWrong-query claims by family (L2 catches revenue only: finance publishes a ledger, not a cancellation-rate ledger)")
    for fam in ("revenue", "cancel_rate"):
        grp = [c for c in claims if c.mode == "wrong_query_consistent" and c.family == fam]
        print(f"  {fam:12s} n={len(grp):3d}  L1 {sum(verify(db, c, 1) for c in grp) / len(grp):4.0%}  L2 {sum(verify(db, c, 2) for c in grp) / len(grp):4.0%}")


if __name__ == "__main__":
    main()
