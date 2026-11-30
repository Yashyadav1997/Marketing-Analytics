# Lesson 1. Grading a model's SQL

## A question set with answers

Asking a model to write SQL for a business question is the most common AI-assisted analysis task, and the easiest to evaluate, because a query either returns the right result or it does not. The only requirement is a question set with known answers.

`shop_db.py` builds a small database: 3,000 customers, 4,668 orders over six months, and a finance ledger of monthly net revenue. One piece of context sits in the data and not in any column name: *revenue means delivered orders only, gross value less discount*. Cancelled and returned orders are not revenue. Anyone, human or model, who does not know this will write a plausible query that returns the wrong number.

`questions.py` holds eleven questions. For each there is a **gold** query, sometimes an **equivalent** (different SQL, same result), and two to four **wrong** queries, each a mistake that real analysts make: forgetting the status filter, ignoring the discount, using an inner join that drops customers with no channel, counting at the wrong grain, dividing by the wrong denominator, using the wrong base month. Two of them reference a column that does not exist.

Answers are compared by *result*, not by text. A model that writes `BETWEEN '2026-03-01' AND '2026-03-31'` where the gold used a half-open range has not made an error; two different strings returned identical results. Conversely, results can match for the wrong reason. In Q9 (the city with the highest revenue) both wrong queries, one with no status filter and one that ignores discounts, return the same city as the gold query on this data. Graded by result they count as correct. They are not good queries, and on another month they would fail. A result match is evidence, and weaker evidence than it looks.

## How wrong, and how visibly

The simulated analyst has a base accuracy of 72%, adjusted by question difficulty (a rate over a filtered denominator is harder than a count). Over 3,300 simulated answers:

- Single-answer accuracy is 71.7%.
- 28.0% of all answers were wrong yet ran without error and returned a number, which is 99% of the wrong answers.

Only a handful of wrong queries fail loudly (the nonexistent columns). Nearly every error is *silent*: a clean table, a believable figure. A team that relies on "if it errors we'll notice" is checking for 1% of its problems.

## What the checks catch

Three automated checks that need no reference answer:

- **Execution:** does the query run?
- **Plausibility:** is a count a non-negative integer, a rate between 0 and 1, a revenue positive?
- **Control total:** does a revenue answer reconcile with finance's independent ledger within 1%?

| Check | Applies to (share of wrong answers) | Catches | Falsely rejects right answers | Accuracy of accepted answers |
|---|---|---|---|---|
| Execution | 100% | 1.1% | 0% | 71.9% |
| Plausibility bounds | 71% | 0.0% | 0% | 71.7% |
| Control total | 33.7% | 33.7% | 0% | 79.3% |
| All three combined | 100% | 34.7% | 0% | 79.5% |

Three lessons sit in this table.

**Execution and plausibility catch almost nothing.** The wrong answers are fluent. A rate of 0.07 where the truth is 0.06 is a perfectly good rate. Bounds checks are cheap and worth having, and they should not make anyone feel safer.

**The control total is the real defence, and it is narrow.** It catches every wrong answer it applies to, with no false rejections, because wrong revenue differs from the ledger by far more than 1%. But it applies to only about a third of the wrong answers, since finance publishes a ledger for revenue and nothing for repeat rates or cancellation shares. A check is a coverage problem: its power on the questions it covers says little about the questions it does not.

**Even the combined gate leaves most of the problem.** It rejects about 35% of wrong answers, which lifts the accuracy of what is accepted from 71.7% to 79.5%. Roughly one accepted answer in five is still wrong.

## What this implies

**Build the control totals before you trust the tool.** Every number a business reconciles to an independent source (ledger, order system, bank) is a number a model's answer can be checked against automatically. Questions with no such anchor are the ones to treat as unverified.

**Supply the definitions.** The commonest error in the table is the missing status filter, and no model can guess it. Put business definitions (what revenue is, what a customer is, what a month is) where the model and the checker can both see them, and test whether the answers change.

**Do not infer quality from fluency.** The wrong answers look like the right ones. The question set is how you tell them apart.

## Gold answers are fallible too

The comparison above treats the gold query as truth. In the question bank that is defensible because I wrote each question with its definition stated (revenue means delivered orders, net of discount). In the wild it is not: Pourreza and Rafiei found that benchmark questions are often underspecified and that reference queries embed assumptions, so a model can disagree with the gold query and be defensible, or in rare cases better. A real golden set needs the same discipline as a test suite: each question's definition written down, an owner, and a process for correcting gold answers when they are found wrong.

## Limits of this simulation

The analyst is a stand-in with fixed probabilities, not a model. Its errors are drawn from a menu a human wrote, so they are the errors I thought of; a real model will make mistakes outside the menu, some of which a result-comparison against gold would catch and a control-total would not. The question set is eleven questions on one small schema, and real accuracy depends on schema size, naming, and documentation in ways not modelled here.

## Check your understanding

1. Add a question about repeat purchase by channel, with a gold query and three wrong ones. Which of the three gates could catch each wrong version, if any?
2. Why is comparing the SQL text with a reference query a poor way to grade? Give one case where it wrongly fails a correct answer and one where it wrongly passes a wrong one.
3. Your finance team publishes only monthly revenue. Name three other numbers in your own business that could serve as control totals for AI-written queries.
