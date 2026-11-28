# Lesson 3. Allocation, stopping and what to ship

## Spending the test budget

A fixed-allocation test gives every arm the same number of users. That wastes impressions on angles that are clearly poor, and it waits until the end to act on what it has learned. An *adaptive* design shifts traffic toward the better-looking arms as evidence accumulates. The standard method is Thompson sampling: keep a posterior distribution for each arm's conversion rate, and give each batch of traffic to arms in proportion to the probability that they are the best.

`thompson_vs_equal` compares the two on the same twelve angles plus control, with a fixed budget of 260,000 impressions in batches of 2,000, over 300 repeated experiments:

| Allocation | Identifies the best angle | Expected conversions earned during the test |
|---|---|---|
| Equal split | 62.0% | 5,240 |
| Thompson sampling | 74.7% | 5,458 |

Adaptive allocation does both jobs better. It is more likely to find the best angle (about 13 points, well outside the roughly 3-point sampling error on each figure), and it earns about 4% more conversions along the way, because less traffic is wasted on weak arms. For a business spending real media budget on the test itself, the second number is money.

## What it does not do

The comparison is on stationary, simulated rates with immediate conversions, and several real conditions weaken the case for adaptive designs:

**Conversions arrive late.** If a click converts days after exposure, a bandit that updates every few hours is steering on incomplete data and will favour angles that convert quickly over angles that convert well.

**Rates move.** Creative fatigue, seasonality and audience mix shift the true rate over time. An adaptive rule can lock onto an arm that was good in week one. This simulation contains no drift, so it says nothing about how badly this happens.

**Estimates are biased.** Arms that are favoured early are sampled more and their estimates are tighter; arms that are dropped keep wide, noisy estimates. Adaptive designs optimise performance during the test, and are worse than equal allocation at producing an unbiased, comparable estimate of each arm's effect. If the purpose is a cost-benefit decision that needs the effect size, use a design built to measure it.

**It measures relative performance, not incrementality.** All twelve angles are compared against one another and a control that is itself an ad. Whether *any* of them is incremental over no ad at all is Module 5's question and needs a holdout.

The practical split: use adaptive allocation to *optimise delivery* among options already believed to be reasonable, and fixed, powered, pre-registered tests to *learn what is true*.

## A testing programme, in Who × Now terms

Putting the module together as a design:

1. **Discover and size situations** (Lesson 1), with a validated tagger and a stated recall. The output is a ranked list of situations, with intervals.
2. **Build the matrix.** Rows are audiences (the Who), columns are situations (the Now). Most cells are empty or tiny. Fill in expected volume per cell, from search, first-party data or survey, and discard cells too small to test.
3. **Write angles for the cells that remain,** with a stated hypothesis for each (this belongs in Module 10's assumption ledger, as assumption A2 of Lumen Skin does).
4. **Power the test** per cell, or pool cells where theory allows it, and compute the smallest lift worth acting on.
5. **Run it fixed or adaptive** depending on the goal above.
6. **Confirm, then plan on a fraction.** Record the predicted and realised lift in the decision log.
7. **Feed the result back.** A situation whose angle wins strengthens the case for the market sizing in step 1; one that loses may mean the situation exists in reviews but not in buying.

## What counts as shipping

Shipping a creative is a decision with a cost: it replaces something else and consumes attention. A reasonable standard asks three things. Is the lift credible (adequately powered, confirmed, observed lift discounted)? Is it large enough to matter given the cost of the swap? And is it incremental where that matters, or merely better than the previous ad?

An angle that wins a creative test by 8% in clicks may or may not change what customers buy. Treat creative testing as a way to rank messages, and use incrementality tests (Module 5) and the marginal-return thinking of Modules 1 and 6 to decide how much to spend behind the winner.

## Check your understanding

1. Describe a situation in which Thompson sampling would be clearly worse than an equal split, and say which of the failures above is responsible.
2. A brand has strong situational insight for gifting but gifting is only 6% of its audience. Use the programme above to say whether to test it, and how.
3. Write the pre-registered decision rule for a creative test: primary metric, sample size, what happens at each outcome.
