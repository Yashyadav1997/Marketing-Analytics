"""Review a strategy's measurement: does every KPI serve a decision, every assumption have a test,
and does the tracking spec (Module 3) actually record what each KPI needs?

    python ledger.py
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "module-03-measurement" / "code"))
from spec import SPEC  # noqa: E402

DATA = HERE.parent / "data" / "lumen_strategy.json"


def load(path: Path = DATA) -> dict:
    return json.loads(path.read_text())


def review(data: dict, today: date | None = None, tracked_events=None):
    """Return findings as (severity, code, subject, message)."""
    today = today or date.fromisoformat(data["as_of"])
    tracked = set(tracked_events if tracked_events is not None else SPEC)
    findings = []
    assumption_ids = {a["id"] for a in data["assumptions"]}
    referenced = {aid for k in data["kpis"] for aid in k["assumptions"]}

    for k in data["kpis"]:
        if not k["decision"]:
            findings.append(("medium", "KPI_NO_DECISION", k["name"], "no decision depends on this KPI"))
        if not k["assumptions"]:
            findings.append(("medium", "KPI_NO_ASSUMPTION", k["name"], "tests no stated assumption"))
        for aid in k["assumptions"]:
            if aid not in assumption_ids:
                findings.append(("high", "UNKNOWN_ASSUMPTION", k["name"], f"refers to {aid}, which does not exist"))
        missing = [e for e in k["events"] if e not in tracked]
        if missing and k["decision"]:
            findings.append(("high", "EVENT_NOT_TRACKED", k["name"],
                             f"needs event(s) {missing} that the tracking spec does not record"))
        if k["needs_identity"]:
            findings.append(("info", "NEEDS_IDENTITY", k["name"],
                             "person-level KPI: expect device-level counts to distort it (Module 3)"))

    for a in data["assumptions"]:
        if a["id"] not in referenced:
            findings.append(("medium", "ASSUMPTION_NO_KPI", a["id"], "no KPI measures this assumption"))
        if not a["test"].strip():
            findings.append(("high", "ASSUMPTION_NO_TEST", a["id"], "no stated way to test it"))
        if date.fromisoformat(a["review_by"]) < today:
            days = (today - date.fromisoformat(a["review_by"])).days
            findings.append(("high", "REVIEW_OVERDUE", a["id"], f"review was due {days} days ago"))
    order = {"high": 0, "medium": 1, "info": 2}
    return sorted(findings, key=lambda f: (order[f[0]], f[1], f[2]))


def main():
    data = load()
    findings = review(data)
    print(f"{data['brand']}: {len(data['assumptions'])} assumptions, {len(data['kpis'])} KPIs, as of {data['as_of']}\n")
    for sev, code, subject, msg in findings:
        print(f"[{sev:6s}] {code:18s} {subject:32s} {msg}")
    counts = {s: sum(1 for f in findings if f[0] == s) for s in ("high", "medium", "info")}
    print(f"\n{counts['high']} high, {counts['medium']} medium, {counts['info']} informational")


if __name__ == "__main__":
    main()
