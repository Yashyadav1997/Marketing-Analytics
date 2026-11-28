# Lesson 2. Operating leverage

Fixed costs make a P&L asymmetrical. Once they are covered, each extra order drops most of its contribution into profit; before they are covered, each missing order takes the same amount out. *Operating leverage* measures how sharply that works at a given volume.

## The degree of operating leverage

```
degree of operating leverage = contribution / operating profit
```

It says: for a 1% change in sales volume, profit changes by this many per cent. For Lumen in month 0 it is 1,393,800 / 233,800 = 5.96, and the code confirms it independently by bumping the order volume by 1% and measuring the change in profit (`numeric_leverage` also gives 5.96). A 1% rise in orders raises operating profit by about 6%; a 1% fall cuts it by the same.

There is a second way to read the same number. The break-even volume is 83% of current orders, which leaves a margin of safety of 16.8%, and 1 ÷ 0.168 = 5.96. Leverage is the reciprocal of the cushion: the nearer a business sits to break-even, the larger the swing in profit from a small move in sales. The two are not separate facts but one fact stated twice, which is why a thin margin of safety and violent profit swings arrive together.

## What the leverage does as volume changes

`analysis.py` evaluates it at several volumes:

| Orders per month | Operating profit | Leverage |
|---|---|---|
| 6,000 | −114,650 | −9.12 |
| 7,000 | 59,575 | 20.47 |
| 8,000 | 233,800 | 5.96 |
| 10,000 | 582,250 | 2.99 |
| 16,000 | 1,627,600 | 1.71 |

Read the table in both directions. Moving from 8,000 to 10,000 orders (a 25% rise) lifts profit from 233,800 to 582,250, an increase of about 149%. Moving from 8,000 down to 6,000 (a 25% fall) takes profit from a gain of 233,800 to a loss of 114,650. At 7,000 orders, leverage is 20.5, because profit is tiny and any change is large in proportion; at 6,000 it is negative, which means that the ratio has stopped being interpretable (profit has changed sign). Leverage numbers near break-even are alarms, not estimates, and quoting "20.47" to a board as a measurable quantity would overstate what it says.

At high volume the effect fades: by 16,000 orders leverage is down to 1.71, because profit has grown large relative to the fixed cost that created the leverage. A mature, high-margin business is less sensitive to sales swings than a young one, and that is the whole point of scale.

## The assumption that decides the answer

All of this depends on what you call fixed. When media is variable, as in the base model, the degree of leverage is 5.96. Treat media as a fixed commitment, held at its month-0 level whatever happens to orders, and the formula (adding media back into contribution, since it is no longer variable) and the measurement agree on **14.44**.

| Media treated as | Leverage |
|---|---|
| Variable (scales with sales) | 5.96 |
| Fixed (held at month-0 level) | 14.44 |

The second figure says that if the brand could sell 1% more without spending any more on media, profit would rise by 14.4%. It is the right answer to the question "what if volume rose and the budget did not?", and the wrong one if getting that volume requires more advertising. Modules 4 to 6 give reason to doubt the cheap version: extra volume from media is bought at rising marginal cost. So the honest range for Lumen's leverage runs from about 6 to about 14, and where a real decision falls inside that range depends on the marginal return of the next unit of spend, a quantity Module 6 showed to be hard to identify.

## Why this belongs in a marketing course

**Targets are not symmetrical.** A team asked to hit a revenue number 10% below plan is not 10% short on profit; at this leverage it is far more. Finance teams know this and marketing teams often do not, which explains some budget conversations in a downturn.

**A growth plan has an upside that is easy to overstate.** Applying a high leverage multiplier to an ambitious sales forecast produces a spectacular profit forecast. The multiplier holds only while fixed costs stay fixed, and in practice they do not: growth beyond a point requires more people, more warehouse and more support. In the model the fixed costs are held at 1,160,000 even when volume rises fivefold in the fastest scenario of the next lesson, which is not credible, and it means the profit figures there are optimistic.

**Leverage cuts both ways for risk.** A business with high operating leverage and thin cash has no room for a bad quarter. The next lesson takes the asymmetry from the P&L into the cash flow, where it becomes more severe.

## Check your understanding

1. At what volume would degree of operating leverage be exactly 2? What does that imply about the margin of safety?
2. Suppose the other fixed costs rise to 1,000,000 a month. Recompute break-even volume and leverage at 8,000 orders. Why is a business with more fixed cost more exposed to its sales forecast?
3. A founder says, "With leverage of 6, doubling sales will multiply profit by seven." Where is the arithmetic wrong, and where is the premise wrong?
