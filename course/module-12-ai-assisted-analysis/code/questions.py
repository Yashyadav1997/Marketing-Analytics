"""A bank of analytics questions with gold SQL, equivalent SQL, and plausibly wrong SQL.

Every wrong variant is a mistake that analysts and language models really make: forgetting a status
filter, dropping NULLs through an inner join, counting at the wrong grain, using the wrong denominator.
Some run without error and return a plausible-looking number, which is what makes them dangerous.
"""

from __future__ import annotations

from dataclasses import dataclass, field

REV = "gross_value - discount"


@dataclass
class Question:
    qid: str
    text: str
    gold: str
    equivalent: list[str] = field(default_factory=list)
    wrong: list[tuple[str, str]] = field(default_factory=list)   # (mode, sql); the first is the most tempting
    kind: str = "revenue"                                       # used by plausibility checks
    difficulty: float = 0.0                                     # offset to the analyst's base accuracy


QUESTIONS = [
    Question("Q1", "What was net revenue in March 2026?",
        f"SELECT ROUND(SUM({REV}),2) FROM orders WHERE status='delivered' AND order_date>='2026-03-01' AND order_date<'2026-04-01'",
        [f"SELECT ROUND(SUM({REV}),2) FROM orders WHERE status='delivered' AND order_date BETWEEN '2026-03-01' AND '2026-03-31'"],
        [("no_status_filter", f"SELECT ROUND(SUM({REV}),2) FROM orders WHERE order_date>='2026-03-01' AND order_date<'2026-04-01'"),
         ("ignores_discount", "SELECT ROUND(SUM(gross_value),2) FROM orders WHERE status='delivered' AND order_date>='2026-03-01' AND order_date<'2026-04-01'"),
         ("bad_boundary", f"SELECT ROUND(SUM({REV}),2) FROM orders WHERE status='delivered' AND order_date>='2026-03-01' AND order_date<='2026-04-01'"),
         ("bad_column", "SELECT ROUND(SUM(net_revenue),2) FROM orders WHERE status='delivered' AND order_date>='2026-03-01' AND order_date<'2026-04-01'")],
        "revenue", +0.15),
    Question("Q2", "How many delivered orders were there in Q1 2026?",
        "SELECT COUNT(*) FROM orders WHERE status='delivered' AND order_date>='2026-01-01' AND order_date<'2026-04-01'",
        [],
        [("no_status_filter", "SELECT COUNT(*) FROM orders WHERE order_date>='2026-01-01' AND order_date<'2026-04-01'"),
         ("wrong_grain", "SELECT COUNT(DISTINCT customer_id) FROM orders WHERE status='delivered' AND order_date>='2026-01-01' AND order_date<'2026-04-01'")],
        "count", +0.15),
    Question("Q3", "What was the average net order value in April 2026?",
        f"SELECT ROUND(SUM({REV})/COUNT(*),2) FROM orders WHERE status='delivered' AND order_date>='2026-04-01' AND order_date<'2026-05-01'",
        [f"SELECT ROUND(AVG({REV}),2) FROM orders WHERE status='delivered' AND order_date>='2026-04-01' AND order_date<'2026-05-01'"],
        [("ignores_discount", "SELECT ROUND(AVG(gross_value),2) FROM orders WHERE status='delivered' AND order_date>='2026-04-01' AND order_date<'2026-05-01'"),
         ("no_status_filter", f"SELECT ROUND(AVG({REV}),2) FROM orders WHERE order_date>='2026-04-01' AND order_date<'2026-05-01'"),
         ("bad_column", "SELECT ROUND(AVG(order_value),2) FROM orders WHERE status='delivered' AND order_date>='2026-04-01' AND order_date<'2026-05-01'")],
        "money", +0.05),
    Question("Q4", "Net revenue by acquisition channel in May 2026?",
        f"SELECT COALESCE(c.channel,'unknown'), ROUND(SUM(o.gross_value-o.discount),2) FROM orders o LEFT JOIN customers c ON c.customer_id=o.customer_id WHERE o.status='delivered' AND o.order_date>='2026-05-01' AND o.order_date<'2026-06-01' GROUP BY 1",
        [],
        [("inner_join_drops_nulls", "SELECT c.channel, ROUND(SUM(o.gross_value-o.discount),2) FROM orders o JOIN customers c ON c.customer_id=o.customer_id WHERE o.status='delivered' AND o.order_date>='2026-05-01' AND o.order_date<'2026-06-01' AND c.channel IS NOT NULL GROUP BY 1"),
         ("no_status_filter", "SELECT COALESCE(c.channel,'unknown'), ROUND(SUM(o.gross_value-o.discount),2) FROM orders o LEFT JOIN customers c ON c.customer_id=o.customer_id WHERE o.order_date>='2026-05-01' AND o.order_date<'2026-06-01' GROUP BY 1")],
        "by_channel", -0.15),
    Question("Q5", "How many customers have never placed an order?",
        "SELECT COUNT(*) FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM orders)",
        ["SELECT COUNT(*) FROM customers c LEFT JOIN orders o ON o.customer_id=c.customer_id WHERE o.order_id IS NULL"],
        [("wrong_scope", "SELECT COUNT(*) FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM orders WHERE status='delivered')")],
        "count", 0.0),
    Question("Q6", "What share of customers with a delivered order placed at least two (H1 2026)?",
        "SELECT ROUND(1.0*SUM(n>=2)/COUNT(*),4) FROM (SELECT customer_id, COUNT(*) n FROM orders WHERE status='delivered' GROUP BY customer_id)",
        [],
        [("wrong_denominator", "SELECT ROUND(1.0*SUM(n>=2)/(SELECT COUNT(*) FROM customers),4) FROM (SELECT customer_id, COUNT(*) n FROM orders WHERE status='delivered' GROUP BY customer_id)"),
         ("no_status_filter", "SELECT ROUND(1.0*SUM(n>=2)/COUNT(*),4) FROM (SELECT customer_id, COUNT(*) n FROM orders GROUP BY customer_id)")],
        "rate", -0.25),
    Question("Q7", "How many customers signed up in Q2 2026, by channel?",
        "SELECT COALESCE(channel,'unknown'), COUNT(*) FROM customers WHERE signup_date>='2026-04-01' AND signup_date<'2026-07-01' GROUP BY 1",
        [],
        [("fanout_join", "SELECT COALESCE(c.channel,'unknown'), COUNT(*) FROM customers c JOIN orders o ON o.customer_id=c.customer_id WHERE c.signup_date>='2026-04-01' AND c.signup_date<'2026-07-01' GROUP BY 1"),
         ("drops_null_channel", "SELECT channel, COUNT(*) FROM customers WHERE signup_date>='2026-04-01' AND signup_date<'2026-07-01' AND channel IS NOT NULL GROUP BY 1")],
        "by_channel_count", -0.10),
    Question("Q8", "What share of delivered gross sales went to discounts in June 2026?",
        "SELECT ROUND(1.0*SUM(discount)/SUM(gross_value),4) FROM orders WHERE status='delivered' AND order_date>='2026-06-01' AND order_date<'2026-07-01'",
        [],
        [("average_of_ratios", "SELECT ROUND(AVG(1.0*discount/gross_value),4) FROM orders WHERE status='delivered' AND order_date>='2026-06-01' AND order_date<'2026-07-01'"),
         ("no_status_filter", "SELECT ROUND(1.0*SUM(discount)/SUM(gross_value),4) FROM orders WHERE order_date>='2026-06-01' AND order_date<'2026-07-01'")],
        "rate", 0.0),
    Question("Q9", "Which city had the highest net revenue in H1 2026?",
        f"SELECT c.city FROM orders o JOIN customers c ON c.customer_id=o.customer_id WHERE o.status='delivered' GROUP BY c.city ORDER BY SUM(o.gross_value-o.discount) DESC LIMIT 1",
        [],
        [("no_status_filter", "SELECT c.city FROM orders o JOIN customers c ON c.customer_id=o.customer_id GROUP BY c.city ORDER BY SUM(o.gross_value-o.discount) DESC LIMIT 1"),
         ("ignores_discount", "SELECT c.city FROM orders o JOIN customers c ON c.customer_id=o.customer_id WHERE o.status='delivered' GROUP BY c.city ORDER BY SUM(o.gross_value) DESC LIMIT 1")],
        "label", +0.05),
    Question("Q10", "What share of February 2026 orders were cancelled?",
        "SELECT ROUND(1.0*SUM(status='cancelled')/COUNT(*),4) FROM orders WHERE order_date>='2026-02-01' AND order_date<'2026-03-01'",
        [],
        [("wrong_denominator", "SELECT ROUND(1.0*SUM(status='cancelled')/SUM(status='delivered'),4) FROM orders WHERE order_date>='2026-02-01' AND order_date<'2026-03-01'")],
        "rate", +0.10),
    Question("Q11", "By what percentage did net revenue change from February to March 2026?",
        f"SELECT ROUND(100.0*(m3-m2)/m2,2) FROM (SELECT SUM(CASE WHEN order_date>='2026-03-01' AND order_date<'2026-04-01' THEN {REV} END) m3, SUM(CASE WHEN order_date>='2026-02-01' AND order_date<'2026-03-01' THEN {REV} END) m2 FROM orders WHERE status='delivered')",
        [],
        [("no_status_filter", f"SELECT ROUND(100.0*(m3-m2)/m2,2) FROM (SELECT SUM(CASE WHEN order_date>='2026-03-01' AND order_date<'2026-04-01' THEN {REV} END) m3, SUM(CASE WHEN order_date>='2026-02-01' AND order_date<'2026-03-01' THEN {REV} END) m2 FROM orders)"),
         ("wrong_base_month", f"SELECT ROUND(100.0*(m3-m1)/m1,2) FROM (SELECT SUM(CASE WHEN order_date>='2026-03-01' AND order_date<'2026-04-01' THEN {REV} END) m3, SUM(CASE WHEN order_date>='2026-01-01' AND order_date<'2026-02-01' THEN {REV} END) m1 FROM orders WHERE status='delivered')")],
        "growth", -0.20),
]
BY_ID = {q.qid: q for q in QUESTIONS}
