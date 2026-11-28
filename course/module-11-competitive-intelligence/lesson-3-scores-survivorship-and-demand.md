# Lesson 3. Scores, survivorship and demand

Three questions, in descending order of how much space they deserve. How stable is a composite league table? Does a long-running ad mean a winning ad? How well can search data rank growth? In each case the simulation knows the answer and the tracker does not.

## A composite league table

A league table is irresistible: one number per brand, a ranking, a headline. `league.py` builds one from five observable metrics over the last eight tracked weeks: volume (mean active ads), freshness (new ads relative to the active stock), longevity (age of the oldest ad), own-site share (share of ads sent to product pages or the quiz) and search share (share of the category's branded search). Each metric is converted to a percentile rank across brands, and the composite is their equal-weighted sum.

On the shipped world the top of the table reads Birch, Alder, Kestrel, with Glade last. The question to ask first is: how much of that ordering is a property of the brands, and how much a property of the weights?

### Re-weighting

Equal weights are a choice, and a defensible one is only one of many. Draw 2,000 alternative weight sets from a distribution centred on equal weights (each weight typically varying by about 0.09 around 0.2, so no metric is ignored and none dominates), and compare each resulting ranking with the baseline:

- Kendall's tau between baseline and re-weighted rankings: median 0.80, and 0.50 at the 5th percentile.
- Brands moving three or more places: median 2, but 8 of 15 at the 95th percentile.
- Rank ranges (5th to 95th percentile of rank across draws): the leader, Birch, stays between 1st and 4th, while Opal, ranked sixth at baseline, ranges from 1st to 12th.

The shape of the result matters more than the figures. The extremes of the table are fairly stable (Birch is in the top three in 92% of re-weightings; Glade's rank stays between 12th and 15th from the 5th to the 95th percentile). The middle is a lottery. A table that invites the reader to compare the 5th and 9th brands is inviting a comparison the data cannot support, and any consultant who reports "movement of four places since last quarter" owes the reader a statement of how many places the weights alone can move a brand.

### Is the ranking related to quality?

This tracker's whole purpose is to say something about who is doing well, so we should ask. In this world every brand has a true quality, and the composite can be correlated with it. On the shipped world the baseline composite has a Spearman correlation of **-0.29** with true quality, and across re-weightings it ranges from -0.62 to +0.16. That is a bad draw, and it says something by itself: the brand with the best true quality (Fjord) sits 13th on the composite, and the second best (Larch) 14th.

One world is one draw. Over 30 simulated worlds the picture is different, and more instructive:

| Relationship with true quality | Mean Spearman | Spread (sd) |
|---|---|---|
| Composite (equal weights) | 0.21 | 0.24 (range -0.46 to 0.65) |
| Volume | 0.40 | 0.26 |
| Longevity | 0.40 | 0.31 |
| Own-site share | 0.05 | 0.28 |
| Search share | -0.05 | 0.27 |
| Freshness | -0.40 | 0.32 |

Averaged over many worlds the composite is mildly informative: its top three overlaps the true top three by 0.80 of 3 brands against 0.60 expected by chance. But a single table, with a standard deviation of 0.24 around a mean of 0.21, can be anywhere from strongly misleading to strongly informative, and nothing in the table tells you which.

Two entries deserve explanation, and one deserves caution. Search share has no relationship with quality because the simulation draws search levels independently of quality; the -0.62 on the shipped world is chance among 15 brands, which is the point about sampling. Freshness is *negatively* related to quality, and one mechanism the simulation builds in explains it: an attentive brand with good ads keeps them, so it launches few new ads relative to its stock, while a brand with poor ads churns. A high refresh rate may therefore indicate a healthy testing culture or a failing creative bench, and the metric alone cannot tell which. The caution: that is a mechanism *in this simulation*. Whether it holds in any real category is an empirical question this module cannot answer.

## Does a long-running ad mean a winner?

A tempting rule: find the ads that have been running longest, because brands do not keep paying for losers. `survivorship.py` tests it, since every simulated ad has a true performance score.

Among ads still active at the end of the tracked period, the rank correlation between an ad's age and its true performance is 0.47 in attentive brands and 0.00 in neglectful ones. Copying each brand's longest-running ad beats that brand's median ad 96% of the time among attentive brands (92 of 96 in ten worlds; 92.0% pooled over 60 more). For neglectful brands the ten-world run gave 65% (35 of 54), about two standard errors above the 50% chance level, but pooled over 60 further worlds it was 50.4% (177 of 351). The earlier figure was chance. It is reported here because small samples produce results like that, and a tracker with 54 observations would have called it a finding.

The rule works exactly as well as brands cull by performance, which no outsider can observe. Sweep that assumption (attentive brands only, ten worlds):

| How strongly the brand culls on performance | Age vs performance (Spearman) | Oldest ad beats the brand's median |
|---|---|---|
| None (0.00) | 0.01 | 55/96 = 57% |
| Weak (0.07) | 0.11 | 63/96 = 66% |
| Moderate (0.14) | 0.21 | 74/96 = 77% |
| Strong (0.28) | 0.47 | 92/96 = 96% |

So "longest-running ad" can be a nearly perfect guide or little better than a coin, with the only difference an unobservable habit. In real accounts ads also end for reasons unrelated to performance (a promotion finishes, a budget is capped, a creative is retired for brand reasons), which blurs the signal further. The defensible use of ad age is as a *hypothesis generator* ("these look durable; they may be good") never as a measure.

## Demand from search data

For search demand, the question is whether a tracker can rank brands by growth. `search.py` estimates each brand's log-linear growth over a 26-week window and compares it with the truth. With only sampling noise in the counts, the ranking is stable: the Spearman correlation between two consecutive windows' growth ranks is 0.93, and between a 26-week estimate and the true growth 0.96.

That is the optimistic case. Real search tools estimate volumes rather than count them. Adding multiplicative reading error to each weekly value (a log-sd, which is an assumption and not a property of any real tool):

| Reading error (log-sd) | Window 1 vs window 2 | 26-week estimate vs truth | 52-week estimate vs truth |
|---|---|---|---|
| 0.00 | 0.93 | 0.96 | 0.99 |
| 0.10 | 0.63 | 0.77 | 0.94 |
| 0.25 | 0.29 | 0.49 | 0.79 |
| 0.50 | 0.14 | 0.27 | 0.53 |
| 1.00 | 0.06 | 0.12 | 0.25 |

Modest reading error (0.10) already drops the between-window agreement from 0.93 to 0.63; at 0.25 the growth ranking of one half-year barely predicts the next (0.29). A longer window helps considerably (0.79 against 0.49 at 0.25) because noise averages out and a trend accumulates. The practical rule: before reporting "Brand X is gaining search share faster than Brand Y", check that two consecutive windows agree, and prefer a longer window to a sharper claim.

## What to take from the three together

None of the three failures is a bug. Each is the ordinary consequence of reading activity and noisy proxies as if they were outcomes. The remedy is also the same each time: attach to every output a statement of how much it would move under reasonable changes (weights, windows, coverage, assumptions about brand behaviour), and write the interpretation that the number alone invites you to skip. A tracker that reports a ranking without its rank ranges, an ad without the assumption behind its age, or a growth rate without a check across windows is reporting more than it knows.

## Check your understanding

1. Using `league.sensitivity`, drop `freshness` from the metrics. How does the ranking's stability and its relationship with quality change? Is removing a metric because it correlates negatively with quality a legitimate step in a real tracker?
2. Explain why a hit rate of 65% from 54 observations should not change a tracker's rule of thumb, and what sample size would be needed to tell 65% from 50% reliably.
3. Draft the two-sentence "perspective" you would attach to a league table so that a reader understands which positions to trust.
