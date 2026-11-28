# Lesson 3. Profit is not cash

A P&L records when something was earned or incurred. A cash flow records when money moved. For a business that sells the same amount each month the two track each other closely; for one that is growing, they come apart, and they come apart in the unwelcome direction.

## Three timing differences

**Stock is bought before it is sold.** Lumen's goods are made to order with a three-month lead, so purchasing for March's sales happens in December, and the supplier is paid one month after that. The cost of goods appears in the P&L in March, when the sale happens. The cash leaves in January. In the model the inventory cash paid in month *t* equals the cost of goods for month *t + 2*.

**Marketplaces pay late.** A marketplace sale is revenue the day it happens and cash 45 days later, net of commission. The model spreads each month's payout half into the second month and half into the third (`delay_split`).

**Marketing is paid immediately.** Media is spent in the month it runs, and agencies and staff are paid on schedule. Only the revenue side waits.

At a constant sales volume these gaps persist but do not grow: the cash paid for next quarter's stock roughly equals the cash freed up by last quarter's. With 0% growth, cash flow equals operating profit in every month (233,800), which the tests confirm. Growth is what turns a timing difference into a cumulative drain, since each month's stock purchase is larger than the cost of goods being recognised that month.

## The scenarios

`scenarios.py` runs 18 months at four monthly growth rates in orders, from 6,000,000 of opening cash:

| Monthly growth | Profit, month 0 | Profit, month 17 | Profitable months | Cumulative operating profit | Change in cash | Lowest cash | Funding gap |
|---|---|---|---|---|---|---|---|
| 0% | 233,800 | 233,800 | 18 of 18 | 4,208,400 | +4,208,400 | 6,233,800 | 0 |
| 3% | 233,800 | 1,143,739 | 18 of 18 | 11,755,040 | +3,212,798 | 5,768,061 | 0 |
| 6% | 233,800 | 2,593,187 | 18 of 18 | 22,196,299 | −461,958 | 3,258,443 | 0 |
| 10% | 233,800 | 5,884,921 | 18 of 18 | 42,676,128 | −13,366,331 | −7,366,331 | 7,366,331 |

Look at the last two rows. At 6% growth the business earns 22.2 million of operating profit over eighteen months and ends with *less* cash than it started with. At 10% growth, profitable in every single month and 42.7 million ahead on paper, it burns 13.4 million, spends the whole of its opening cash, runs out in month 6, and needs an additional 7.4 million of funding to keep going. Cash flow is negative in all eighteen months.

The 10% scenario is not a forecast. It implies orders rising 5.05 times, from 8,000 to 40,436 a month. Its purpose is to show the mechanism at a magnitude where it cannot be missed.

## Where the cash goes

`bridge` splits the difference between profit and cash for the whole window:

| Monthly growth | Operating profit | Stock bought ahead | Owed by marketplaces | = Change in cash |
|---|---|---|---|---|
| 0% | 4,208,400 | 0 | 0 | 4,208,400 |
| 3% | 11,755,040 | −6,296,947 | −2,245,295 | 3,212,798 |
| 6% | 22,196,299 | −16,868,849 | −5,789,407 | −461,958 |
| 10% | 42,676,128 | −42,286,849 | −13,755,610 | −13,366,331 |

The bridge is an identity, not an estimate (a test checks that it adds up). Stock bought ahead is the larger of the two, in every growth scenario by more than a factor of two, and money still owed by marketplaces is the smaller. At 10% growth, stock alone absorbs almost the whole of the operating profit (42.3 million against 42.7 million).

## What changes the answer

The same model lets you ask which lever buys the most relief. Holding growth at 10% and changing one assumption at a time:

| Change | Lowest cash | Funding gap | Cumulative profit |
|---|---|---|---|
| Base case | −7,366,331 | 7,366,331 | 42,676,128 |
| Supplier paid 2 months after purchase, not 1 | 4,382,521 | 0 | 42,676,128 |
| Marketplace pays out in 7 days, not 45 | 1,009,552 | 0 | 42,676,128 |
| Marketplace pays out in 60 days | −11,591,503 | 11,591,503 | 42,676,128 |
| Stock bought 1 month ahead, not 3 | 6,233,800 | 0 | 42,676,128 |
| Stock bought 5 months ahead | −58,533,419 | 58,533,419 | 42,676,128 |
| Opening cash of 12,000,000 instead of 6,000,000 | −1,366,331 | 1,366,331 | 42,676,128 |

Cumulative profit is identical in every row: these are purely changes in *when* cash moves, which is the point. A month of extra supplier credit, or a faster marketplace payout, removes the gap altogether in this setting. The lead time is the most severe lever by far, because at 10% monthly growth each additional month of stock bought ahead means holding the cost of goods for sales that are 10% larger than the month before; the five-month case is an extreme illustration of compounding, not a realistic configuration. Doubling opening cash helps but does not close the gap.

So working-capital terms, which marketing teams rarely negotiate, can matter more to growth than a few points of media efficiency. A line of credit from a supplier is, in this model, worth more than a better ROAS.

## Connecting to payback

Module 1 asked how long a customer takes to repay their acquisition cost. This lesson asks whether the business can survive the wait. Using the loaded CAC implied by this P&L (837, since media plus fixed marketing of 2,342,600 is spread over 2,800 new customers a month) and a first-order gross profit of 494.5 (59% of CAC), cohort payback with an invented repeat profile (14% of customers repeat in month 1, decaying 15% a month) is 8.3 months, computed with Module 1's `cohort_payback_month`.

At month-0 volume, the brand creates about 958,000 a month of acquisition cost not yet repaid by first orders (`acquisition_cash_tied_up`). Viewed as cohorts (a separate lens on the same business, not an addition to the cash model), the unrecovered acquisition cash peaks at:

| Monthly growth | Peak unrecovered acquisition cash |
|---|---|
| 0% | 3,611,202 (reached by month 8, then flat) |
| 3% | 5,621,621 |
| 6% | 8,666,839 |
| 10% | 15,213,110 |

The comparison with runway is the one that matters. At 10% growth the model's cash runs out in month 6, while an acquired cohort takes 8.3 months to repay. The business is funding customers for longer than it can afford to. At 6% growth the cash never goes negative, though it falls to 3,258,443 by month 9 before recovering. A payback period that looks fine in isolation is a problem when it is longer than the runway, and the breakeven for the whole plan depends on both.

The two views give figures of the same order (a peak of 15.2 million of unrecovered acquisition cash against a cash change of −13.4 million at 10% growth) but they are not the same quantity, and the closeness should not be over-read: the cohort view uses a stylised repeat profile I invented.

## Limits worth stating

- **Perfect foresight.** The model buys stock for sales it knows will occur. Real stock-buying under uncertainty adds both shortfalls and excess stock.
- **Flat fixed costs.** At five times the volume, fixed costs would rise, reducing profit and cash further. The high-growth profits are optimistic and the cash conclusion, if anything, understated.
- **No financing.** The funding gap is what *must* be raised, not a statement about how.
- **A steady-state past.** Before month 0 the model assumes flat sales; a different history would change the first months.
- **Invented parameters.** The size of every number depends on lead times, terms and growth rates I chose. The mechanism is general; the magnitudes are illustrative.

## Check your understanding

1. At 6% growth the cash balance falls to 3,258,443 in month 9 and then recovers. Explain, using the bridge, why a business growing at a constant rate can have a cash low point in the middle of the period rather than at the end.
2. A supplier offers a 3% early-payment discount if invoices are paid at purchase rather than a month later. Using the model's 10% scenario, estimate whether the discount is worth taking and what you would need to know.
3. A growth marketer proposes raising media to speed up growth from 6% to 10%. Write the three numbers a finance director would ask for before approving it.
