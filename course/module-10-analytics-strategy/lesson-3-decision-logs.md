# Lesson 3. Decision logs and learning loops

An analytics function is judged, in the end, by whether the organisation decides better. Almost no organisation checks. The decisions are made, the outcomes arrive months later, and the connection between what people believed at the time and what happened is lost, to memory edited by hindsight.

A decision log restores it. It is deliberately dull: for every significant decision, record what was decided, which assumptions it rests on, the probability the team put on the expected outcome, what result would count as failure (the *kill criterion*), and a date to review. The probability is recorded *before* the outcome is known. That single discipline makes learning measurable.

## Pre-commitment

Module 5 showed how peeking inflates false positives: a team that decides what counts as success after seeing the data will find success. The log applies the same defence at the level of business decisions. A kill criterion written in advance ("if second-order rate in the first three cohorts is under 20%, we stop the reminder programme") cannot be reinterpreted when the number arrives. It also saves argument: the discussion happens once, calmly, when it can still be about principles.

## Scoring forecasts

If every entry carries a stated probability and, later, an outcome, the log can be scored. `decisions.py` simulates a team that logged 400 decisions, with probabilities that are *too extreme*: where the truth is 70%, they tend to say about 83%; where it is 30%, about 17% (the simulation stretches log-odds by a factor of 1.9, plus noise). This is the characteristic error of confident experts. The team wins 51% of the time, so overall they are not systematically optimistic. The mistake is in the spread.

A calibration table groups the stated probabilities and compares them with what happened:

| Stated range | Decisions | Mean stated | What actually happened |
|---|---|---|---|
| 0.0 to 0.2 | 104 | 10% | 25% |
| 0.2 to 0.4 | 63 | 30% | 40% |
| 0.4 to 0.6 | 73 | 51% | 60% |
| 0.6 to 0.8 | 74 | 70% | 62% |
| 0.8 to 1.0 | 86 | 91% | 73% |

When the team said it was about 91% sure, it was right 73% of the time. When it said 10%, the thing happened a quarter of the time. A manager who hears "we're 90% sure" from this team should mentally translate it to about three in four.

## A single score hides it

The Brier score (mean squared error of the probabilities; 0 is perfect, 0.25 is what saying "50%" every time earns) summarises quality in a number. On the second half of the log:

| Forecaster | Brier score |
|---|---|
| Always say 50% | 0.250 |
| The team as stated | 0.208 |
| Team recalibrated (log-odds scaled by 0.35, fitted on the first half only) | 0.205 |
| A forecaster who knew the true probabilities | 0.196 |

The team beats a coin and is separated from perfection by 0.012. Recalibration, which corrects the large miscalibration visible in the table, improves the score by only 0.003.

That is worth sitting with. The calibration table shows a team that is wrong by 18 points at the top and 15 at the bottom, a difference any decision-maker would care about. The Brier score barely moves, because it mostly measures *resolution*, how well the forecaster separates likely from unlikely events, and much of the remaining gap to the best achievable score is irreducible chance. The lesson is not that calibration does not matter. It is that **the table is the instrument for diagnosing it; the score alone is too blunt**, and that the achievable improvement from better calibration, in this setting, is modest and should not be oversold.

## What the log changes in practice

**It makes learning rates visible.** Teams discover whether they are improving, which areas they are overconfident in (creative decisions, pricing, channel launches), and whether the loudest voice is also the best-calibrated.

**It disciplines priors.** The probabilities in Lesson 1's assumption table become inputs to a record rather than decoration. After testing A3 the team can see how far the result moved them.

**It values analytics.** A concrete if rough way to ask what a piece of analysis was worth is to ask how often it changed a decision and what was at stake when it did. Module 1's lesson on pricing a fee applies to an internal team too: a team costing a given amount per year must change decisions worth more than that, at the margin the business earns. The log is the only place where such a claim can be audited.

**It protects against hindsight.** After the festive promotion, nobody can say they always knew it would pull demand forward if the log says 55%.

## Limits

A decision log is cheap and easy to start, and easy to fill with trivia. Log decisions with consequences, where the outcome will be known within a few months, and where a different choice was genuinely possible. It also needs candour about outcomes: if "success" can be redefined afterwards, the discipline is gone. And it measures the team's forecasts, not the quality of its choices, since a good decision can have a bad outcome. Over a few dozen decisions that noise averages out. Over three, it does not.

## Check your understanding

1. Write a log entry for a real decision you face: the decision, assumptions, probability, kill criterion, review date.
2. In the table above, which bins would you trust a forecast from, and which would you discount? How many entries per bin would you want before adjusting your trust?
3. Explain why a team could have a better Brier score than another and still be worse at deciding.
