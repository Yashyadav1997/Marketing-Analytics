# Lesson 2. Asking again, and knowing your accuracy

## Majority voting

A cheap way to improve a model's answers is to ask several times and keep the answer most attempts agree on. The intuition is that a correct answer is reached by many routes, while mistakes are idiosyncratic and scatter. When that holds, voting works well. When errors are consistent, it does not, and the difference matters because real models tend to repeat the *same* characteristic mistake.

The simulation has a parameter, `attractor`, for how correlated the analyst's errors are: the chance that, when wrong, it makes the most tempting mistake for that question (usually the missing status filter) instead of a random one. Five attempts per question, 200 trials per question:

| Error pattern | Single answer | Majority of 5 | All 5 agree | Right if all agree | All agree and wrong |
|---|---|---|---|---|---|
| Diverse (attractor 0.0) | 73.1% | 85.7% | 30.7% | 99.9% | 0.0% |
| Correlated (0.7) | 73.1% | 83.1% | 30.3% | 99.1% | 0.3% |
| Always the same mistake (1.0) | 75.4% | 81.6% | 30.7% | 98.4% | 0.5% |

(The single-answer figure moves by about two points because each row draws a fresh random sequence; the difference is sampling noise, not an effect of the setting.)

Voting helps a lot in every row, lifting accuracy by 6 to 13 points (the always-the-same-mistake row gains least, at about 6). The effect of correlated errors is real but modest in this simulation: it costs about two to four points of majority accuracy and lets a small share of unanimous answers (0.3 to 0.5% of all trials) be wrong.

**Unanimity is a strong signal and a rare one.** When all five attempts agreed, they were right 98 to 100% of the time. But they all agreed in only about 30% of trials. A system that accepts only unanimous answers is accurate and answers fewer than one question in three; it has to send the rest somewhere (a human, a more careful method).

## Where voting helps least

Averages hide the structure. By question, with correlated errors:

| Question | Single-attempt accuracy | Majority of 5 | All agree | All agree and wrong |
|---|---|---|---|---|
| Q1 revenue in a month | 87% | 99% | 49% | 0.0% |
| Q2 delivered orders in Q1 | 87% | 98% | 51% | 0.0% |
| Q3 average order value | 77% | 95% | 27% | 0.0% |
| Q4 revenue by channel | 57% | 68% | 6% | 0.7% |
| Q5 customers with no orders | 72% | 85% | 21% | 1.0% |
| Q6 repeat-purchase share | 47% | 51% | 3% | 1.3% |
| Q7 sign-ups by channel | 62% | 82% | 7% | 0.0% |
| Q8 discount share | 72% | 88% | 17% | 0.0% |
| Q9 top city | 77% | 100% | 100% | 0.0% |
| Q10 cancellation share | 82% | 95% | 38% | 0.0% |
| Q11 month-on-month growth | 52% | 61% | 5% | 0.3% |

The pattern is the uncomfortable one. Voting transforms easy questions (Q1: 87% to 99%) and barely moves hard ones (Q6: 47% to 51%). On the hard questions, unanimity almost never occurs (3 to 7% of trials), so the "all agree" test has nearly nothing to say; and when it does fire there, it is the likeliest to be wrong (1.3% of Q6 trials). Majority voting is a technique that rewards you where you least need it. The questions where an analyst is weakest are precisely those where several attempts do not help, because most attempts are wrong and the attractor mistake wins the vote.

Q9 stands out: all five always agree, and always correctly, but recall from Lesson 1 that both wrong queries return the same city. The agreement is on the *answer* and tells you nothing about whether the queries are sound.

## How accurate is it, really?

Everything above used 3,300 simulated answers. A team has the opposite problem: perhaps 20 questions with known answers, run once. `golden_set_precision` draws random samples of size n from the simulated answers and builds a 95% Wilson interval for accuracy:

| Golden-set size | Interval covers the true accuracy | Mean interval width |
|---|---|---|
| 10 | 94.0% | 47.2 points |
| 20 | 96.0% | 35.9 points |
| 50 | 96.2% | 24.0 points |
| 200 | 94.5% | 12.4 points |

The coverage is right; the usefulness is not. With 20 test questions the interval spans about 36 points: a measured accuracy of 70% is consistent with anything from the low 50s to the high 80s. Comparing two models, or two prompts, on 20 questions detects only enormous differences. Even 200 questions leaves a 12-point interval.

Two further cautions on this table. The samples here resample *attempts* from a pool, which understates the uncertainty a real golden set has about *which questions it contains*, since questions differ greatly in difficulty (47% to 87% here). And the table says nothing about whether the golden set resembles what people will actually ask. Measured accuracy transfers to deployment only to the extent that the question mix does.

## A practical protocol

1. Build the golden set from real questions, with an owner who maintains the gold answers when definitions change.
2. Report accuracy *by question type* as well as overall, since averages conceal the hard cases.
3. Size it for the decision. To distinguish a 70% model from an 80% one you need hundreds of questions, not dozens.
4. Rerun it whenever the model, the prompt, the schema or the business definitions change. Results from last quarter's model are not evidence about this quarter's.
5. Use agreement across attempts as a *triage signal* (answer automatically only when unanimous; escalate otherwise) and not as proof of correctness.
6. Treat unanimous-and-wrong as the failure to watch, and look for it by sampling unanimous answers for review.

## Check your understanding

1. Using `SimulatedAnalyst(base_accuracy=0.4)`, what happens to majority voting? At what single-attempt accuracy does it start to hurt, and why does correlation of errors matter more there?
2. A manager proposes accepting any answer where three of five attempts agree. Using the by-question table, for which questions would this have been safe?
3. Design a golden set of 100 questions for your own business: how would you source them, how would you balance types, and who maintains the gold answers?
