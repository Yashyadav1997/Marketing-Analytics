# Module 10. Analytics strategy

## Why the course ends up here

Nine modules of method will not help a team whose analytics is disconnected from what it is trying to do. Most analytics failures are not computational. A dashboard measures what was easy to measure; a test answers a question nobody was going to act on; an assumption that the whole plan rests on is never checked because nobody wrote it down. Strategy is where measurement gets its purpose, and this module treats it as a design problem with checkable parts.

The organising idea is a distinction a good deal of marketing practice blurs. A *marketing plan* says how much to invest, in what, by whom, and how progress will be measured. A *marketing strategy* says which customers are worth pursuing, why they should prefer you, what you are deliberately not doing, and what you believe about customer behaviour that could turn out false. It is possible to execute a plan perfectly inside a failing strategy: the campaigns launch on time and hit efficiency targets while customers still have no reason to prefer the brand. Analytics that only tracks plan execution cannot see that failure. Analytics that tests the strategy's assumptions can.

## Outcomes

1. Separate strategy from plan, and write a strategy as choices with falsifiable assumptions.
2. Derive a KPI tree and an assumption ledger from a strategy, so every metric serves a decision and tests a belief.
3. Use arithmetic sensitivity on a KPI tree, and say exactly where its meaning stops.
4. Audit a measurement setup for orphan KPIs, untested assumptions, stale reviews and untracked events.
5. Keep a decision log and score it for calibration.

## Contents

| Part | File | Time |
|---|---|---|
| Lesson 1 | [Strategy first](lesson-1-strategy-first.md) | 60 min |
| Lesson 2 | [KPI trees and the assumption ledger](lesson-2-kpi-trees-and-the-ledger.md) | 75 min |
| Lesson 3 | [Decision logs and learning loops](lesson-3-decision-logs.md) | 60 min |
| Exercises | [exercises.md](exercises.md) | 4 hours |
| Code and data | [code/](code/), [data/lumen_strategy.json](data/lumen_strategy.json) | reference |

## Running it

Standard library only. The ledger review imports Module 3's tracking spec, so the modules must sit side by side as they do in this repository.

```bash
cd course/module-10-analytics-strategy/code
python3 -m unittest -v     # 16 tests
python3 ledger.py          # measurement review of the fictional brand's strategy
python3 decisions.py       # calibration of a simulated team's decision log
```

## The running example

Lumen Skin is the fictional skincare brand from Module 1's case study. `data/lumen_strategy.json` holds its strategy (a diagnosis, a guiding policy and four choices, two of them refusals), six assumptions with a stated probability and a test, seven KPIs, a profit tree, and what its dashboard currently reports. The file contains deliberate flaws for the review to find. They are the kind that accumulate in real measurement setups, and none is exotic.

**Anchor reading** (see [docs/references.md](../../docs/references.md)): Rumelt, *Good Strategy / Bad Strategy* (2011), for the "kernel" of a strategy (a diagnosis, a guiding policy and coherent action) and his criticism of goal lists passed off as strategy. The book itself was not consulted; the kernel was confirmed from several independent summaries. The sharper distinction this module draws between a *plan* and a *strategy* comes from the creator's public post described in `research/01-source-extraction.md`, not from Rumelt.
