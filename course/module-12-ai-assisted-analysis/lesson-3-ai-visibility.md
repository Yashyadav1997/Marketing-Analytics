# Lesson 3. Measuring AI-search visibility

## The question

More shopping and research questions now go to an AI answer engine instead of a results page: "what's a good serum for dry winter skin?" The answer mentions some brands and not others. Marketers want a number for how often their brand is mentioned, to track it, and to compare it with competitors. One public category-tracking index makes a caution worth taking seriously at the outset: the AI platforms do not publish prompt-level volumes, so a claim of precise growth in how often people ask a given question is a guess, and the defensible proxy is the search demand underneath it. What *can* be measured, with effort, is how often the engine mentions a brand when it is asked.

That measurement has a statistical structure that is easy to get wrong, and the usual mistakes make intervals look tighter than the evidence allows.

## The simulated engine

`visibility.py` builds six fictional brands and a population of 4,000 prompts. The chance that a response to prompt *j* mentions brand *b* combines three things: a brand-level tendency (stronger brands are mentioned more), a prompt effect (some questions invite more brands), and a brand-by-prompt interaction (some prompts favour particular brands). Each run of a prompt is a random draw from that probability. The true visibility of a brand is its average probability over the whole prompt population:

| Brand | Alder | Birch | Cedar | Dune | Ember | Fjord |
|---|---|---|---|---|---|---|
| True visibility | 38.9% | 33.3% | 26.8% | 22.1% | 19.9% | 15.1% |

A study chooses *m* prompts and runs each *r* times. The estimate is the share of runs that mention the brand.

## Runs of the same prompt are not independent

The probability of a mention is a property of the prompt, so runs of the same prompt are correlated: repeating a prompt five times gives five draws from the same biased coin. The correct unit of analysis is the prompt. Treating every run as an independent observation overstates the information.

For one study of 40 prompts with 5 runs each (200 runs), the true sampling variance of Alder's estimate is 1.9 times what independent runs would give, so standard errors are about 1.4 times wider. The effect grows with the number of repeats per prompt. Coverage of nominal 95% intervals over 250 repeated studies:

| Design (same prompt budget in runs) | Brand | Naive interval coverage | Prompt-bootstrap coverage | Naive width | Bootstrap width |
|---|---|---|---|---|---|
| 40 prompts × 5 runs | Alder | 88.0% | 95.2% | 13.3 pts | 18.0 pts |
| 40 prompts × 5 runs | Cedar | 82.8% | 92.8% | 12.1 pts | 16.0 pts |
| 20 prompts × 10 runs | Alder | 69.6% | 89.2% | 13.3 pts | 23.0 pts |
| 20 prompts × 10 runs | Cedar | 70.0% | 92.0% | 12.1 pts | 19.6 pts |
| 100 prompts × 2 runs | Alder | 92.8% | 94.0% | 13.4 pts | 14.7 pts |
| 200 prompts × 1 run | Alder | 97.2% | 94.8% | 13.4 pts | 13.2 pts |

The naive interval is the same width in every design (it depends only on the total runs), which is the giveaway: it cannot see the clustering. Its coverage drops to 70% when twenty prompts are each repeated ten times, so a "95% interval" captures the truth seven times in ten. The prompt-bootstrap interval (resampling prompts, not runs) is wider where it should be, and mostly close to nominal. With only 20 prompts it still under-covers slightly (89 to 92%): resampling needs enough clusters to resample from.

## Prompts matter more than repeats

For a fixed budget of 200 runs, the honest interval width for Alder falls steadily as the budget moves from repeats to prompts: 23.0 points at 20×10, 18.0 at 40×5, 14.7 at 100×2, 13.2 at 200×1. Repeating the same prompt buys little because the repeats share most of their information. The population you are trying to describe is a population of *questions*; to learn about it you need to ask many different ones.

(Repeats are not worthless. If the engine is very noisy at the level of a single prompt, a few repeats give a cleaner reading of that prompt. But when the target is the average across prompts, spread the budget across prompts.)

## What 200 runs can and cannot tell you

Interval widths of 13 to 18 points mean a single study pins visibility down only to about ±7 to ±9 points. That has consequences for comparisons and tracking.

**Ranking brands.** The probability that a prompt-level interval for the *difference* between two brands excludes zero:

| Comparison | True gap | 40×5 | 100×2 | 200×1 |
|---|---|---|---|---|
| Alder vs Birch | 5.5 pts | 18% | 23% | 24% |
| Birch vs Cedar | 6.5 pts | 24% | 28% | 36% |
| Dune vs Ember | 2.2 pts | 10% | 14% | 7% |

With 200 runs, real gaps of five to six points are detected a quarter to a third of the time. A league table built from one such study would rank neighbouring brands in an order that is mostly noise.

**Tracking change.** If an engine update lowers Cedar's visibility from 26.8% to 21.1% (a drop of 5.7 points), repeated pairs of studies flag the change in only 18% (40×5) or 28% (100×2) of cases. When nothing changed, they falsely flag it in 6 to 8%. A real, material drop is therefore usually invisible at this sample size, and a dashboard that moves a few points week to week is mostly showing sampling error. Because the interval narrows only with the square root of the number of prompts, halving it takes four times the prompts.

## Personalisation: what the sampling frame really is

A practitioner guide on measuring AI visibility makes a point the simulation does not model: assistants tailor what they cite to the person asking, so a brand that appears for a prompt today may not appear for the same prompt tomorrow for a different user, and a fixed list of prompts shows a snapshot, not the whole picture. That has a precise statistical meaning. The population being sampled is not prompts but prompts *crossed with user contexts* (location, history, stated preferences), and a study that runs prompts from one clean, logged-out session samples a thin slice of it. Its intervals describe visibility *for that slice*, and they can be exactly right about it while being silent about the real audience.

The guide's own conclusion is to track direction rather than a ranking number, and that is reasonable advice. What the simulation adds is the cost of doing so honestly: a direction needs enough prompts to be visible against sampling noise (a 5.7-point real drop was flagged only 18 to 28% of the time at 200 runs), and the contexts you sample should be named. The guide gives no sample sizes or intervals; the statistics in this lesson are this course's, not the guide's.

## Designing a study

- **Define the prompt population.** The estimand is *visibility over a population of prompts*, and the answer depends entirely on which prompts. Sample from a documented list (real customer questions, search queries, support logs), by category, with weights if some matter more. A hand-picked set of twenty favourable prompts measures the author's imagination.
- **Spread the budget across prompts**; use a small number of repeats to average out within-prompt noise.
- **Report intervals computed by resampling prompts**, and state the number of prompts.
- **Fix the measurement conditions.** Engines change, answers depend on location, personalisation and phrasing. Hold these constant and record them, or the comparison between two dates includes the change in conditions.
- **Keep a baseline.** Re-measure periodically with the same prompt set so that changes can be told from noise, and treat any movement smaller than the interval as no evidence.
- **Do not confuse mentions with traffic or sales.** Being mentioned is an intermediate outcome. Whether it matters is a question for the incrementality methods of Module 5.

## Check your understanding

1. Estimate how many prompts (at one run each) are needed to get an interval of about ±3 points for a brand near 25% visibility. Check against the code.
2. Why does the naive interval look the same for 20×10 and 200×1 designs? What does that reveal about what it measures?
3. A vendor reports "our visibility rose from 18% to 24% this month" from 50 prompts with 4 runs each. What would you ask, and what could you compute from the information they give?
