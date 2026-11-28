# Exercises

## Exercise 1. Rebuild the P&L and break it (60 min)

a. Without importing `model.py`, compute Lumen's month-0 P&L from the parameters in `Params` and reproduce every line of Lesson 1's table, ending at an operating profit of 233,800.
b. Raise the refund rate from 9% to 14%. Report contribution per order, operating profit, and the percentage change in operating profit. What does the result say about how much of the business's margin rests on one operational number?
c. Explain why a returned order still costs the full cost of goods in this model, and what would have to be true of the product for that to be wrong.

## Exercise 2. Channel comparisons under changed assumptions (60 min)

a. Rebuild the channel table assuming the marketplace needs 15% media to hold its sales. Which channel has the higher contribution?
b. Now also assume the own site's media falls to 25%. Which is higher?
c. Write three sentences for a founder on how far the channel ranking depends on the media allocation, and what data would let you stop guessing it.

## Exercise 3. Leverage (60 min)

a. At what monthly order volume is the degree of operating leverage exactly 2? What is the margin of safety there?
b. Raise other fixed costs to 1,000,000 a month. Recompute break-even volume, operating profit at 8,000 orders and leverage. Comment on the number you get.
c. Treat media as fixed at its month-0 level and ask by how much profit rises for a 10% rise in orders. Then explain, using Module 6, why that figure should not be used for a plan that adds orders by raising media.

## Exercise 4. Working capital (90 min)

Hold growth at 10% a month.

a. Find, by trying values, the smallest supplier payment delay (in whole months) and the longest marketplace payout time (in days) at which the funding gap disappears. Do the same for the inventory lead time. Which lever gives most room?
b. Combine two moderate improvements (for example one extra month of supplier credit and a 30-day marketplace payout) and report the lowest cash balance.
c. Explain why cumulative profit does not change in any of these runs, and what that implies about which team should own the negotiation.

## Exercise 5. Payback against runway (75 min)

a. Using `analysis.py` as a guide, recompute the cohort payback for a repeat profile of your own choosing (month-1 repeat rate and monthly decay). Over what range of profiles does payback stay below the month at which cash runs out in the 10% scenario?
b. Increase the opening cash and report how the first month of negative cash moves.
c. State which of the following would help the situation most, and why: cutting CAC by 20%, raising the repeat rate, or extending supplier credit by a month. Use the model to check, not intuition.

## Exercise 6. The funding memo (75 min, 500 words)

The marketing director wants to raise monthly growth from 6% to 10% by spending more on media. The finance director has the model in front of her. Write the memo that goes to both. Cover the profit case, the cash case, the funding requirement, which three assumptions drive the answer, what you would negotiate before spending anything, and the result that would make you advise against the plan.

---

## Hints and reference points

**Exercise 1b.** With a 14% refund rate, contribution per order falls from about 174 to about 117, and operating profit moves from +233,800 to −226,200, a swing of roughly two hundred per cent. A five-point change in an operational ratio turns the business loss-making, which is operating leverage at work before the lesson names it.

**Exercise 1c.** The returned goods are assumed non-resalable, as in Module 1's case study. If returned stock could be restocked, part of the cost of goods would be recovered, and the model's returns line would be too harsh.

**Exercise 2.** With 15% marketplace media, the marketplace contribution falls from 21.0 to 10.0 per 100 and the own site (12.0) is higher. With own-site media at 25% as well, the own site's contribution rises to 18.0, which is below the marketplace's 21.0 in the base case but above its 10.0 under the 15% assumption. The comparison flips on a single input, which is the point of part (c): a channel ranking is a statement about the media allocation behind it.

**Exercise 3a.** Leverage of 2 corresponds to a margin of safety of 50%, which in this model occurs at about 13,316 orders a month. **3b.** With other fixed costs of 1,000,000, break-even rises to about 7,806 orders, operating profit at 8,000 orders drops to about 33,800, and leverage becomes about 41. That figure is mathematically correct and practically useless as an estimate: it says only that the business is almost exactly at break-even.

**Exercise 4.** From the main lesson, with growth at 10% a month: a two-month supplier delay or a 7-day marketplace payout each removes the gap on its own; a 60-day payout raises it to 11.6 million. Work out the thresholds yourself. For (c): the timing levers move cash without changing profit, so the person who can change them is usually in finance or purchasing rather than in marketing.

**Exercise 5.** The 10% scenario runs out of cash in month 6 and a cohort with the Lesson 3 profile repays in 8.3 months, so with those parameters payback exceeds runway. Whether cutting CAC beats extending supplier credit is for you to test; the model gives a definite answer for each case.

**Exercise 6.** A strong memo does not reject the plan because cash goes negative, since the plan is profitable in every month. It prices the funding gap (7,366,331 in the base case), shows which terms close it, and names the point at which unrecovered acquisition cash exceeds the funding available. One further consideration: stock-buying uncertainty is absent from the model, so the real requirement would carry an allowance for it.

**A warning about the numbers.** Every figure here comes from an invented model with flat fixed costs and perfect foresight. Use them to learn the mechanism, never as benchmarks or as advice about any real business.
