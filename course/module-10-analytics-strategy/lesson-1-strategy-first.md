# Lesson 1. Strategy first

## Two documents that look alike

Picture a marketing deck with a channel mix, budgets by quarter, a campaign calendar, revenue targets and a measurement section. It is usually called a strategy. It is a plan. The tell is that it would survive almost any change in how customers think: replace the brand name and most of it still reads sensibly.

A strategy answers different questions. Which customers are worth pursuing, and which are not? Why should they choose us over the alternatives? What are we choosing *not* to do? And underneath those choices sits something a plan can avoid saying but a strategy cannot: a set of beliefs about customer behaviour that might be wrong.

The consequence is easy to state and uncomfortable to accept. You can execute 100% of a marketing plan and still have a failing marketing strategy. The campaigns ship, the content calendar is full, the ads hit their efficiency targets, and customers still have no particular reason to prefer you. Every dashboard is green while the thing that matters goes unmeasured, because the dashboards were built from the plan.

## What a strategy looks like when it is written to be tested

Lumen Skin's strategy in `lumen_strategy.json` has three parts.

**A diagnosis.** *Paid acquisition is getting dearer and first orders barely cover loaded CAC; the customers who stay are worth several times those who do not.* This is a claim about the world, and it can be checked against Module 1's economics and Module 7's cohorts.

**A guiding policy.** *Win on repeat purchase in a category where competitors chase first orders.* It is a choice that excludes others. A policy that nobody could disagree with ("delight customers") is not a policy.

**Choices, including refusals.** Two are positive (serve customers with a recurring need; spend on acquisition only where first-order plus 120-day repeat profit repays loaded CAC). Two are refusals: do not chase marketplace volume at the cost of owning the customer relationship, and do not run deep festive discounts that train customers to wait. Refusals matter because they cost something. A strategy with no refusals has not chosen.

## Assumptions: where analytics enters

Each choice rests on beliefs. The file lists six:

| ID | Assumption | Prior |
|---|---|---|
| A1 | At least 30% of first-time buyers place a second order within 120 days | 60% |
| A2 | Situation-led creative beats product-led creative on conversion by at least 15% relative | 45% |
| A3 | Brand search mostly harvests demand that already exists | 75% |
| A4 | Marketplace customers are worth less than own-site customers over 12 months | 65% |
| A5 | Festive discounting pulls demand forward rather than adding to it | 55% |
| A6 | Wellness-community followers will become customers | 30% |

Three features make these work as instruments rather than hopes.

*They are specific enough to be false.* "Customers value quality" can never be wrong; "at least 30% place a second order within 120 days" can be checked in a single cohort table.

*They carry a probability.* Writing 60% instead of "we believe" forces the team to say how surprised it would be. It also allows the later scoring in Lesson 3.

*They name a test.* A1's test is cohort analysis (Module 7), then a replenishment-reminder holdout (Module 5). A3's is a geo holdout, which Module 4 showed is the only credible way to learn whether brand search is incremental. An assumption whose test is blank (A4 and A6 in the file) is an opinion that has been given a number.

## Why assumptions need priors, not just tests

Priors turn analytics into a way of *updating* rather than a way of *confirming*. If the team is 75% sure about A3 and a geo holdout finds brand search is mostly incremental, that is a large update, and the strategy needs to change. If the team is 30% sure about A6 and it fails, nothing much changes, and the value of running the test was correspondingly small. Comparing priors with stakes tells you which tests to run first: the ones where a surprising answer would change a large decision.

## What goes wrong

**The strategy is the plan with a better title.** Test: can you name something the strategy rules out?

**Assumptions are implicit.** Most teams can say what they are doing and cannot list what they must believe for it to work. Ask for the list and notice how long it takes.

**Metrics are chosen before assumptions.** It is natural to start from the dashboard the tools provide. The effect is that the strategy is bent to fit what is measured, instead of the measurement being built to test the strategy.

**The strategy never gets reviewed.** Assumptions have review dates, and Lesson 2's ledger flags the ones that are overdue.

## Check your understanding

1. Take a company you know. Write its diagnosis, guiding policy and two refusals. Which was hardest, and what does that tell you?
2. Convert "customers prefer premium products" into a testable assumption with a threshold, a prior and a test.
3. A team's plan hit every target and revenue is flat. Which of the strategy's three parts would you question first, and why?
