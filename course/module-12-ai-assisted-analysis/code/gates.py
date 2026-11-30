"""Checks that can be applied to an analyst's answer without knowing the gold answer.

Each gate returns True (looks fine), False (reject), or None (no opinion: it does not apply to this
question). A gate that cannot see an error cannot catch it, and the evaluation reports coverage as
well as detection for exactly that reason.
"""

from __future__ import annotations

import sqlite3
from collections import Counter

from analyst import Answer
from questions import Question


def executes(q: Question, a: Answer, db) -> bool | None:
    return a.status == "ok"


def plausible(q: Question, a: Answer, db) -> bool | None:
    """Sanity bounds that need no reference data."""
    if a.status != "ok" or a.rows is None or not a.rows:
        return None
    if q.kind in ("count", "rate", "money", "revenue", "growth") and len(a.rows) == 1 and len(a.rows[0]) == 1:
        v = a.rows[0][0]
        if v is None:
            return False
        if q.kind == "count":
            return v >= 0 and float(v).is_integer()
        if q.kind == "rate":
            return 0.0 <= v <= 1.0
        if q.kind in ("money", "revenue"):
            return v > 0
        if q.kind == "growth":
            return -100.0 < v < 500.0
    return None


def _ledger(db, month):
    return db.execute("SELECT net_revenue FROM ledger_monthly WHERE month=?", (month,)).fetchone()[0]


def control_total(q: Question, a: Answer, db) -> bool | None:
    """Reconcile to finance's independent ledger where one exists (revenue-type answers only)."""
    if a.status != "ok" or not a.rows:
        return None
    if q.qid == "Q1" and len(a.rows) == 1:
        return abs(a.rows[0][0] - _ledger(db, "2026-03")) / _ledger(db, "2026-03") <= 0.01
    if q.qid == "Q4":
        total = sum(r[1] for r in a.rows)
        return abs(total - _ledger(db, "2026-05")) / _ledger(db, "2026-05") <= 0.01
    if q.qid == "Q11" and len(a.rows) == 1:
        feb, mar = _ledger(db, "2026-02"), _ledger(db, "2026-03")
        return abs(a.rows[0][0] - 100.0 * (mar - feb) / feb) <= 0.1
    return None


def accepted(q: Question, a: Answer, db) -> bool:
    """Combined gate: every gate that has an opinion must agree."""
    return all(g(q, a, db) is not False for g in (executes, plausible, control_total))


GATES = {"executes": executes, "plausible": plausible, "control total": control_total}


def plurality(answers: list[Answer]):
    """Most common normalised result among answers that ran; returns (result, share_agreeing)."""
    results = [a.rows for a in answers if a.status == "ok"]
    if not results:
        return None, 0.0
    c = Counter(results)
    top, n = c.most_common(1)[0]
    return top, n / len(answers)
