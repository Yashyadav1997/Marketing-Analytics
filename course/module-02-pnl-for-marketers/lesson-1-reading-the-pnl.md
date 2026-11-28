# Lesson 1. Reading the P&L: contribution, fixed and variable

## From the top line down

A profit and loss statement is a list of subtractions, and the useful skill is knowing which subtraction answers which question. `model.month_pnl` produces Lumen's month 0, with 8,000 orders at an average order value of 1,150:

| Line | Amount | What it answers |
|---|---|---|
| Gross sales | 9,200,000 | What customers were charged |
| less refunds | −828,000 | What was handed back (9%) |
| = Net revenue | 8,372,000 | What the business actually kept |
| less cost of goods | −4,416,000 | Product, shipping and payment fees (48% of gross sales) |
| = Gross profit | 3,956,000 | What is left to pay for everything else |
| less marketplace commission | −579,600 | Platform's cut on the 35% of sales sold there |
| less media | −1,982,600 | Advertising that rises and falls with sales |
| = Contribution | 1,393,800 | What each month's volume adds toward fixed costs and profit |
| less fixed costs | −1,160,000 | Agency, creative, tools, salaries, admin |
| = Operating profit | 233,800 | What is left after everything |

Two features of that table are worth fixing in mind. Refunds are deducted *and* the goods are still paid for: a returned order costs the full cost of goods, because these products cannot be resold. That is why gross profit is 43% of gross sales (1 − 0.09 − 0.48) rather than the 52% figure Module 1's case study started from. And operating profit is 2.8% of net revenue. A business that looks comfortable at the gross-profit line is thin by the bottom.

## The line that matters most to a marketer: contribution

*Contribution margin* is revenue minus the costs that vary with volume. It answers a more useful question than gross profit: if I sell one more order, how much does the business keep? Here, 1,393,800 over 8,000 orders is about 174 per order. That figure is the lever through which marketing decisions touch profit, and it is smaller than most people assume from looking at gross margin, because it has already paid for the returns, the platform's cut and the advertising that bought the order.

Contribution is also the reason fixed and variable are worth separating. The fixed costs (1,160,000 a month) do not care whether the month has 6,000 orders or 10,000. Every order beyond the break-even volume contributes 174 to profit; every order below it fails to cover its share of the rent. `break_even_orders` solves for the volume where operating profit is zero: 6,658 orders a month, which is 83% of today's. Put the other way round, sales could fall by about 17% before the month turned into a loss. That sounds like a comfortable cushion, and it is the subject of Lesson 2.

## Is media fixed or variable?

The model treats media as variable: it scales with sales at a blended 21.55% of gross sales (31% on own-site sales, 4% on marketplace). That is a modelling decision and it deserves scrutiny, since it determines what "one more order" costs.

In the short run a media budget is a fixed commitment: you set it and it is spent whether or not orders arrive. In the longer run budgets track sales, and the evidence of Modules 4 to 6 is that producing extra orders through paid media costs *more* per order at the margin than the average, not the same. Treating media as a constant percentage of sales is therefore a simplification that flatters growth: it assumes the next order costs the average amount to acquire. Lesson 2 shows how much the choice moves the answer.

## Channels

`channel_waterfall` computes the contribution of each rupee of gross sales through each channel:

| Per 100 of gross sales | Own site | Marketplace |
|---|---|---|
| Gross sales | 100.0 | 100.0 |
| Returns | −9.0 | −9.0 |
| Cost of goods | −48.0 | −48.0 |
| Marketplace commission | 0.0 | −18.0 |
| Media | −31.0 | −4.0 |
| **Contribution** | **12.0** | **21.0** |
| Days until cash arrives | 0 | 45 |

On contribution alone the marketplace looks better, by nine points. A reader who stopped here would shift effort toward it. Three things argue for slowing down.

*The media figure is the invented assumption driving the result.* The marketplace's 4% media rate is a number I chose; if it needed to buy visibility at anything like own-site rates, the ranking would reverse. A channel comparison is only as good as the allocation of shared costs behind it.

*Contribution ignores who owns the customer.* Lumen's strategy in Module 10 refuses marketplace volume at the cost of owning the relationship, and the assumption behind that refusal (marketplace customers are worth less over twelve months, A4) was one the ledger flagged as untested. A first-order contribution comparison says nothing about repeat purchase.

*The marketplace pays 45 days late.* Lesson 3 shows that this matters more than the nine points suggest when the business is growing.

The general lesson: contribution is the right place to *start* a channel comparison, and a poor place to stop.

## How this relates to the earlier modules

Module 1's loaded CAC is a statement about acquisition cost per customer; this lesson's media line is the same money viewed as a monthly total. Module 10's KPI tree was the same business cut differently: it deducted all marketing in one line and ignored returns and commission, so its contribution of 2,424,000 compares with 1,033,800 here for the like-for-like line (contribution after all marketing). The difference is exactly the refunds (828,000) and the commission (579,600), less 17,400 from rounding the media rate. The two statements describe one business; the choices about what to subtract first determine which numbers a team ends up arguing about.

## Check your understanding

1. Recompute contribution per order if the refund rate rises from 9% to 14%. By what percentage does operating profit change?
2. Rebuild the channel table assuming the marketplace needs 15% media to hold its sales. Which channel now has the higher contribution, and what does that say about trusting a single-assumption comparison?
3. A manager argues that agency fees should be treated as variable because "they scale with our media spend." What would change in the model if she were right, and when would she be wrong?
