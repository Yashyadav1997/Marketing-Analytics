"""A small seeded e-commerce database in SQLite (standard library) with a finance ledger.

Tables
  customers(customer_id, signup_date, channel, city)         ~5% of channels are NULL
  orders(order_id, customer_id, order_date, status, gross_value, discount)
  ledger_monthly(month, net_revenue)    finance's figure: delivered orders only, gross minus discount

Revenue is defined as gross_value - discount on DELIVERED orders only. Cancelled and returned orders
are not revenue. That definition is exactly the kind of context an analyst (human or model) must know.
All data is invented.
"""

from __future__ import annotations

import math
import random
import sqlite3

SEED = 12_2026
CHANNELS = ["paid_social", "search", "email", "organic", "marketplace"]
CITIES = ["Mumbai", "Delhi", "Bengaluru", "Pune", "Chennai", "Kolkata"]
MONTHS = ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"]


def build(seed: int = SEED, n_customers: int = 3000) -> sqlite3.Connection:
    rng = random.Random(seed)
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE customers(customer_id INTEGER PRIMARY KEY, signup_date TEXT, channel TEXT, city TEXT);
        CREATE TABLE orders(order_id INTEGER PRIMARY KEY, customer_id INTEGER, order_date TEXT,
                            status TEXT, gross_value REAL, discount REAL);
        CREATE TABLE ledger_monthly(month TEXT PRIMARY KEY, net_revenue REAL);
    """)
    cust = []
    for cid in range(1, n_customers + 1):
        month = rng.randint(0, 17)                       # signups across 18 months from 2025-01
        y, m = 2025 + month // 12, month % 12 + 1
        d = rng.randint(1, 28)
        channel = None if rng.random() < 0.05 else rng.choice(CHANNELS)
        cust.append((cid, f"{y}-{m:02d}-{d:02d}", channel, rng.choice(CITIES)))
    db.executemany("INSERT INTO customers VALUES (?,?,?,?)", cust)

    orders, oid = [], 0
    for cid, signup, channel, city in cust:
        if rng.random() < 0.15:                          # customers who never order
            continue
        taste = rng.gammavariate(1.2, 0.9)               # heavy-tailed number of orders
        k = max(1, int(rng.expovariate(1 / (1.3 * taste + 0.4))))
        for _ in range(min(k, 12)):
            m = rng.randint(1, 6)
            day = rng.randint(1, 30 if m != 2 else 28)
            oid += 1
            gross = round(math.exp(rng.gauss(math.log(1150), 0.4)), 2)
            disc = round(gross * rng.choice([0, 0, 0, 0.05, 0.10, 0.20]), 2)
            r = rng.random()
            status = "cancelled" if r < 0.10 else ("returned" if r < 0.18 else "delivered")
            orders.append((oid, cid, f"2026-{m:02d}-{day:02d}", status, gross, disc))
    db.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?)", orders)
    db.execute("""INSERT INTO ledger_monthly
                  SELECT substr(order_date,1,7), ROUND(SUM(gross_value - discount), 2)
                  FROM orders WHERE status='delivered' GROUP BY 1""")
    db.commit()
    return db


if __name__ == "__main__":
    db = build()
    for t in ("customers", "orders", "ledger_monthly"):
        print(t, db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
    print(db.execute("SELECT status, COUNT(*) FROM orders GROUP BY 1").fetchall())
    print(db.execute("SELECT * FROM ledger_monthly ORDER BY 1").fetchall())
