"""KPI trees: arithmetic decomposition, sensitivity, and consistency against a reported dashboard.

A tree is a nested dict. Leaves carry a value; internal nodes carry an operation over their
children: product, sum, or diff (first child minus the rest).
"""

from __future__ import annotations

import copy
from math import prod


def evaluate(node: dict) -> float:
    if "value" in node:
        return float(node["value"])
    vals = [evaluate(c) for c in node["children"]]
    op = node["op"]
    if op == "product":
        return prod(vals)
    if op == "sum":
        return sum(vals)
    if op == "diff":
        return vals[0] - sum(vals[1:])
    raise ValueError(f"unknown op {op!r}")


def values(node: dict, out: dict | None = None) -> dict[str, float]:
    """Every node's computed value by name."""
    out = {} if out is None else out
    out[node["name"]] = evaluate(node)
    for c in node.get("children", []):
        values(c, out)
    return out


def leaves(node: dict) -> list[dict]:
    if "value" in node:
        return [node]
    return [leaf for c in node["children"] for leaf in leaves(c)]


def elasticities(root: dict, bump: float = 0.01) -> dict[str, float]:
    """% change in the root for a 1% change in each leaf, holding every other leaf fixed.

    This is arithmetic sensitivity, not causation: it assumes leaves can move independently,
    which a tree of drivers that influence each other (spend raises sessions) does not guarantee.
    """
    base = evaluate(root)
    out = {}
    for leaf in leaves(root):
        t = copy.deepcopy(root)
        for l2 in leaves(t):
            if l2["name"] == leaf["name"]:
                l2["value"] = l2["value"] * (1 + bump)
        out[leaf["name"]] = (evaluate(t) / base - 1) / bump
    return out


def reconcile(root: dict, reported: dict[str, float], tol: float = 0.005):
    """Compare a dashboard's reported intermediate values with the tree's arithmetic.

    Returns (name, reported, computed, relative gap) for every mismatch above `tol`.
    """
    computed = values(root)
    rows = []
    for name, rep in reported.items():
        if name in computed:
            gap = (rep - computed[name]) / computed[name]
            if abs(gap) > tol:
                rows.append((name, rep, computed[name], gap))
    return rows
