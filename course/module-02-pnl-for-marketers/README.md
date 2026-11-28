# Module 2. Reading a P&L as a marketer

## Why a marketer needs this

A marketing team is usually judged on revenue and efficiency ratios and funded from cash. The first two are P&L ideas; the third is a balance-sheet idea, and the two diverge more often than people expect. A brand can post a profit in every month of a year and still be unable to pay its suppliers in the fourth quarter. When that happens, the marketing plan that produced the growth gets blamed, usually after the fact and usually without anyone having drawn the line between the two statements.

Module 1 built the unit economics of a single customer. This module places those customers inside a business: which costs move with volume and which do not, how much a percentage change in sales does to profit, and why growth consumes cash even when every order is profitable. The vehicle is a small month-by-month model of the fictional brand from Modules 1 and 10, written in plain Python so every line can be read and changed.

## Outcomes

1. Read a P&L from gross sales down to operating profit, and say which lines are variable and which are fixed.
2. Compute contribution margin by channel and explain why the highest-contribution channel is not necessarily the best one.
3. Compute and interpret the degree of operating leverage, including how it depends on whether media is treated as a fixed or variable cost.
4. Explain, with a worked model, how stock bought ahead of sales and money owed by marketplaces make a profitable business run short of cash.
5. Connect cohort payback (Module 1) to cash runway, and state what a growth plan needs to be funded.

## Contents

| Part | File | Time |
|---|---|---|
| Lesson 1 | [Reading the P&L: contribution, fixed and variable](lesson-1-reading-the-pnl.md) | 60 min |
| Lesson 2 | [Operating leverage](lesson-2-operating-leverage.md) | 45 min |
| Lesson 3 | [Profit is not cash](lesson-3-profit-is-not-cash.md) | 90 min |
| Exercises | [exercises.md](exercises.md) | 4 hours |
| Code | [code/](code/) | reference |

## Running it

Standard library only. Two scripts reuse Module 1's payback function, so the modules must sit side by side as they do in this repository.

```bash
cd course/module-02-pnl-for-marketers/code
python3 -m unittest -v     # 19 tests
python3 scenarios.py       # growth scenarios; also writes ../data/scenario_results.csv
python3 analysis.py        # channel waterfall, operating leverage, payback against cash
```

## About the model

`model.py` runs 18 months. Every figure is invented, set before any scenario was run, and chosen to be consistent with Modules 1 and 10: 8,000 orders a month at an average order value of 1,150, cost of goods at 48% of gross sales, a 9% refund rate, and marketing costs close to those in the earlier modules. The additions are invented too: a 35% marketplace share paying 18% commission with a 45-day payout, 800,000 a month of other fixed costs, stock bought three months ahead and paid for one month after purchase, and 6,000,000 of opening cash.

What the model leaves out matters. It has no taxes, depreciation, interest or external financing. It assumes the brand forecasts its own sales exactly, so stock is neither short nor in excess. It holds fixed costs flat as volume rises, which stops being plausible at five times today's volume (the lessons say where). It begins from a steady state, with earlier months equal to month 0. None of this is financial advice, and none of the figures is a benchmark.

The relationship to Module 10's tree is exact, not approximate, and a test checks it: that tree ignores refunds and marketplace commission and treats all marketing as one cost. Rebuilding its contribution line from this model's lines differs only by the refunds (828,000), the commission (579,600) and a media rounding difference of 17,400.
