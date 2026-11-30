"""Score the gates on a simulated analyst against ground truth.

    python evaluate.py
"""

from __future__ import annotations

import random
from math import sqrt

import shop_db
from analyst import SimulatedAnalyst, execute
from gates import GATES, accepted, plurality
from questions import QUESTIONS

N_PER_Q = 300


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def gold_results(db):
    return {q.qid: execute(db, q.gold)[1] for q in QUESTIONS}


def collect(db, base=0.72, attractor=0.7, n_per_q=N_PER_Q, seed=1):
    gold = gold_results(db)
    analyst = SimulatedAnalyst(db, base, attractor, seed)
    rows = []
    for q in QUESTIONS:
        for _ in range(n_per_q):
            a = analyst.ask(q)
            rows.append((q, a, a.status == "ok" and a.rows == gold[q.qid]))
    return rows, gold


def gate_table(db, rows):
    out = {}
    wrong = [(q, a) for q, a, ok in rows if not ok]
    right = [(q, a) for q, a, ok in rows if ok]
    for name, g in list(GATES.items()) + [("ALL COMBINED", None)]:
        if g is None:
            verdict = lambda q, a: accepted(q, a, db)
            applicable_wrong = len(wrong)
        else:
            verdict = lambda q, a, g=g: g(q, a, db)
        if g is not None:
            applicable_wrong = sum(1 for q, a in wrong if g(q, a, db) is not None)
        caught = sum(1 for q, a in wrong if verdict(q, a) is False)
        false_rej = sum(1 for q, a in right if verdict(q, a) is False)
        acc = [(q, a, ok) for q, a, ok in rows if verdict(q, a) is not False]
        out[name] = dict(
            applies_to=applicable_wrong / len(wrong),
            catches=caught / len(wrong),
            false_rejects=false_rej / len(right),
            accepted_share=len(acc) / len(rows),
            accepted_accuracy=sum(1 for _, _, ok in acc if ok) / len(acc),
        )
    return out


def self_consistency(db, gold, base=0.72, attractor=0.7, k=5, trials=200, seed=2):
    analyst = SimulatedAnalyst(db, base, attractor, seed)
    n = unanimous = unanimous_wrong = majority_ok = single_ok = 0
    for q in QUESTIONS:
        for _ in range(trials):
            answers = [analyst.ask(q) for _ in range(k)]
            top, share = plurality(answers)
            n += 1
            majority_ok += top == gold[q.qid]
            single_ok += answers[0].rows == gold[q.qid]
            if share == 1.0:
                unanimous += 1
                unanimous_wrong += top != gold[q.qid]
    return dict(single=single_ok / n, majority=majority_ok / n, unanimous=unanimous / n,
                accuracy_when_unanimous=1 - unanimous_wrong / unanimous if unanimous else float("nan"),
                unanimous_and_wrong=unanimous_wrong / n)


def self_consistency_by_question(db, gold, base=0.72, attractor=0.7, k=5, trials=300, seed=5):
    analyst = SimulatedAnalyst(db, base, attractor, seed)
    out = {}
    for q in QUESTIONS:
        ok = u = uw = 0
        for _ in range(trials):
            answers = [analyst.ask(q) for _ in range(k)]
            top, share = plurality(answers)
            ok += top == gold[q.qid]
            if share == 1.0:
                u += 1
                uw += top != gold[q.qid]
        out[q.qid] = dict(single=analyst.accuracy_for(q), majority=ok / trials, unanimous=u / trials, unanimous_wrong=uw / trials)
    return out


def golden_set_precision(rows, sizes=(10, 20, 50, 200), reps=2000, seed=3):
    rng = random.Random(seed)
    oks = [ok for _, _, ok in rows]
    true_acc = sum(oks) / len(oks)
    out = {"true": true_acc}
    for n in sizes:
        cover = width = 0
        for _ in range(reps):
            s = [rng.choice(oks) for _ in range(n)]
            lo, hi = wilson(sum(s), n)
            cover += lo <= true_acc <= hi
            width += hi - lo
        out[n] = (cover / reps, width / reps)
    return out


def by_question(rows):
    out = {}
    for q, a, ok in rows:
        out.setdefault(q.qid, []).append(ok)
    return {k: sum(v) / len(v) for k, v in out.items()}


def main():
    db = shop_db.build()
    rows, gold = collect(db)
    n = len(rows)
    acc = sum(ok for _, _, ok in rows) / n
    silent = sum(1 for _, a, ok in rows if not ok and a.status == "ok") / n
    print(f"{n} simulated answers across {len(QUESTIONS)} questions; analyst base accuracy 0.72, attractor 0.7")
    print(f"Single-answer accuracy (result matches the gold result): {acc:.1%}")
    print(f"Wrong answers that ran without error and looked like numbers: {silent:.1%} of all answers "
          f"({silent / (1 - acc):.0%} of the wrong ones)\n")
    print("Accuracy by question: " + "  ".join(f"{k} {v:.0%}" for k, v in by_question(rows).items()))
    print("\nGates (catches = share of ALL wrong answers rejected; false rejects = share of right answers rejected)")
    print(f"{'gate':14s} {'applies to':>11s} {'catches':>8s} {'false rej.':>11s} {'accepted':>9s} {'accuracy if accepted':>21s}")
    for name, g in gate_table(db, rows).items():
        print(f"{name:14s} {g['applies_to']:11.1%} {g['catches']:8.1%} {g['false_rejects']:11.1%} {g['accepted_share']:9.1%} {g['accepted_accuracy']:21.1%}")

    print("\nSelf-consistency: ask 5 times, take the most common result")
    print(f"{'error pattern':38s} {'single':>7s} {'majority':>9s} {'unanimous':>10s} {'right if unanimous':>19s} {'unanimous & wrong':>18s}")
    for label, att in (("diverse (attractor 0.0)", 0.0), ("correlated (attractor 0.7)", 0.7), ("always the same mistake (1.0)", 1.0)):
        s = self_consistency(db, gold, attractor=att)
        print(f"{label:38s} {s['single']:7.1%} {s['majority']:9.1%} {s['unanimous']:10.1%} {s['accuracy_when_unanimous']:19.1%} {s['unanimous_and_wrong']:18.1%}")

    print("\nBy question, correlated errors (attractor 0.7): voting helps least where the analyst is weakest")
    print(f"{'question':9s} {'single-ask accuracy':>20s} {'majority of 5':>14s} {'unanimous':>10s} {'unanimous & wrong':>18s}")
    for qid, r in self_consistency_by_question(db, gold).items():
        print(f"{qid:9s} {r['single']:20.0%} {r['majority']:14.0%} {r['unanimous']:10.0%} {r['unanimous_wrong']:18.1%}")

    print("\nEstimating the analyst's accuracy from a golden set of n questions (Wilson 95% interval)")
    g = golden_set_precision(rows)
    print(f"true accuracy {g['true']:.1%}")
    for k, v in g.items():
        if k != "true":
            print(f"  n = {k:>3d}: interval covers the truth {v[0]:.1%} of the time, mean width {v[1]:.1%}")


if __name__ == "__main__":
    main()
