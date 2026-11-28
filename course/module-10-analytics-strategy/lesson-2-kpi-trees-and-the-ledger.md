# Lesson 2. KPI trees and the assumption ledger

## From assumptions to numbers

A strategy produces assumptions; assumptions produce the metrics worth tracking. The path has two instruments, a *KPI tree* that shows how the outcome is built, and a *ledger* that ties each metric to a decision and a belief.

## The KPI tree

A KPI tree decomposes a headline outcome into the quantities that produce it. Lumen's monthly contribution (gross profit less marketing cost) breaks down as

```
contribution = gross_profit − marketing_cost
gross_profit = revenue × gross_margin
revenue      = sessions × conversion_rate × aov
marketing    = media + agency_fees + creative + tools
```

with 400,000 sessions, a 2.0% conversion rate, an average order value of 1,150, a 52% margin and marketing costs of 2,000,000 media, 180,000 agency fees, 140,000 creative and 40,000 tools. `kpi_tree.py` computes revenue of 9,200,000, gross profit of 4,784,000, marketing cost of 2,360,000 and contribution of 2,424,000.

The tree is more useful than the headline for three reasons. It tells you where to look when the outcome moves. It makes the dependence explicit, so that no one can claim improvement in a ratio that leaves the headline unchanged. And it gives a common vocabulary, so that the performance team, the finance team and the founder are discussing the same quantities.

## Arithmetic sensitivity, and its limit

`elasticities` asks how much the root moves when each leaf changes by 1%, others held fixed:

| Driver | Effect on contribution of a +1% change |
|---|---|
| Sessions, conversion rate, order value, gross margin | +1.97% each |
| Media | −0.83% |
| Agency fees | −0.07% |
| Creative | −0.06% |
| Tools | −0.02% |

Two points follow. The four multiplicative drivers have identical elasticity of 1.97, which equals gross profit divided by contribution (4,784,000 / 2,424,000): this is the operating leverage of Module 1, since the cost line sits *below* revenue and a 1% improvement in any driver of revenue becomes a nearly 2% improvement in what is left. And agency fees, creative and tools, which seem to be the things everyone argues about, barely register compared with media.

Now the limit, which is the most important thing in this lesson. **The tree is arithmetic, not causation.** It says how contribution responds if sessions change and nothing else does. In reality sessions, conversion and media are linked: raising media raises sessions, probably with falling conversion as the audience widens, and the trade-off is exactly what Modules 4 to 6 spent their length on. A reader who takes "conversion rate has the same elasticity as sessions" as advice to pursue whichever is easier has confused the algebra with the economics. Use the tree to see what a change would be worth *if you could make it*; use experiments to learn whether you can.

## Reconciling the tree with the dashboard

The tree gives a second use: a check on reported numbers. Lumen's dashboard reports

| Item | Dashboard | Tree | Gap |
|---|---|---|---|
| Marketing cost | 2,000,000 | 2,360,000 | −15.3% |
| Contribution | 2,784,000 | 2,424,000 | +14.9% |

The dashboard's "marketing cost" counts media only. Agency fees, creative and tools are missing, so contribution is overstated by nearly 15%. `reconcile` finds both mismatches and no others. Any decision made from the dashboard, a payback calculation or a budget case, inherits that error, and it takes only one missing line to produce it. This is the same lesson as Module 1's loaded CAC, arriving now as a property of the whole reporting layer.

## The assumption ledger

The ledger links four things: the **decision** a KPI informs, the **assumption** it tests, the **event** it depends on, and a **review date**. `ledger.py` loads Lumen's six assumptions and seven KPIs and runs checks. The full output:

| Severity | Finding | Subject |
|---|---|---|
| High | Assumption has no stated test | A4, A6 |
| High | KPI needs an event the tracking spec does not record | marketplace_12m_value (needs `marketplace_order`) |
| High | Review overdue | A2 (8 days), A5 (28 days) |
| Medium | Assumption measured by no KPI | A6 |
| Medium | KPI tests no assumption | revenue, social_followers |
| Medium | No decision depends on the KPI | revenue, social_followers |
| Info | Person-level KPI, so device counts will distort it (Module 3) | repeat_purchase_rate, marketplace_12m_value |

Five high-severity findings, five medium, two informational, on a strategy that looks sensible on paper. Each is a distinct failure:

**Untested assumptions (A4, A6)** are bets with no mechanism for finding out. A4 matters, since the strategy refuses marketplace volume on the strength of it, and a refusal that rests on an untested belief is expensive if the belief is wrong.

**An untracked event** is the sharpest finding: a decision-bearing KPI that the tracking spec cannot compute. Module 3's audit would never flag it, because it checks only the events that exist. Only a ledger that starts from decisions can notice the hole.

**Overdue reviews** (A5 by 28 days) show how assumptions are dropped without being resolved. The promotion that A5 is about has presumably already run.

**Orphan KPIs.** `social_followers` informs no decision and tests no assumption. It survives because it is easy to report and moves in the right direction. Revenue also lacks a stated decision, which is less damning (it is a necessary anchor) but worth saying explicitly: it is a control total, not a lever.

**Identity-dependent KPIs.** The info rows connect to Module 3: repeat-purchase rate counts people, and device-level data will understate it. The ledger cannot fix this, but it marks the metrics where the warning applies.

## Metric hygiene

A definition belongs next to each KPI: how it is computed, from which events, over what window, with what exclusions, owned by whom. Two teams computing "conversion rate" differently (sessions versus users, with or without bots) will produce different numbers and a quarrel. And remember Goodhart's warning that a measure which becomes a target ceases to be a good measure. A KPI that people are rewarded for will be improved by whatever means are cheapest, including ones that do nothing for the strategy. The ledger's tie to an assumption is the defence: if a KPI moves and the assumption it tests is unchanged, treat that as a sign of gaming or noise.

## Check your understanding

1. Using `kpi_tree.py`, add a node for returns (a refund rate reducing revenue) and recompute the elasticities. Which drivers' elasticities change and why?
2. Why does the tree overstate the benefit of raising sessions by 10% if it comes from higher media spend? Use Modules 4 to 6 in your answer.
3. Add two checks of your own to the ledger (for instance, KPI without an owner, or assumption older than a year). What would each protect against?
