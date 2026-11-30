"""A simulated analyst whose error behaviour is controllable, so that checks can be evaluated.

A real model's errors are not independent coin flips, and the key parameter here is `attractor`:
the chance that, when wrong, it makes the *most tempting* mistake for that question. Real
models make correlated errors (the same missing filter again and again), which decides whether
asking several times and taking the majority helps. No language model is called; this is a stand-in
with stated, adjustable behaviour.
"""

from __future__ import annotations

import random
import sqlite3
from dataclasses import dataclass

from questions import Question


@dataclass
class Answer:
    sql: str
    mode: str                 # "gold", "equivalent" or the wrong-mode name
    status: str               # "ok" or "error"
    rows: tuple | None        # normalised result, None on error


def normalise(rows) -> tuple:
    out = []
    for r in rows:
        out.append(tuple(round(v, 2) if isinstance(v, float) and abs(v) >= 1 else (round(v, 4) if isinstance(v, float) else v) for v in r))
    return tuple(sorted(out, key=lambda t: tuple(str(x) for x in t)))


def execute(db: sqlite3.Connection, sql: str):
    try:
        return "ok", normalise(db.execute(sql).fetchall())
    except sqlite3.Error:
        return "error", None


class SimulatedAnalyst:
    def __init__(self, db, base_accuracy: float = 0.72, attractor: float = 0.7, seed: int = 0):
        self.db, self.base, self.attractor = db, base_accuracy, attractor
        self.rng = random.Random(seed)

    def accuracy_for(self, q: Question) -> float:
        return min(0.95, max(0.2, self.base + q.difficulty))

    def ask(self, q: Question) -> Answer:
        if self.rng.random() < self.accuracy_for(q):
            if q.equivalent and self.rng.random() < 0.3:
                mode, sql = "equivalent", self.rng.choice(q.equivalent)
            else:
                mode, sql = "gold", q.gold
        else:
            pick = q.wrong[0] if self.rng.random() < self.attractor else self.rng.choice(q.wrong)
            mode, sql = pick
        status, rows = execute(self.db, sql)
        return Answer(sql, mode, status, rows)
