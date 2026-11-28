# Exercises

## Exercise 1. Rebuild the tracker's view (45 min)

Using `simulate.simulate()` and only the fields a real tracker could see (`n_active`, `stock_counts`, `new_counts`, `longest_age`, `search`), without reading the `Ad` objects or the brands' true attributes:

a. Plot or tabulate one brand's weekly destination mix for the stock and for new launches. For a brand that has a change, can you see it by eye? In which series first?
b. Estimate, for each brand, how many weeks it takes to turn over half its active stock. How does that relate to the brand's change-detection delay in the stock series?
c. State what a tracker could never recover that the simulation knows.

## Exercise 2. Calibrate the detector yourself (75 min)

a. Vary `ALPHA` (0.05, 0.01, 0.001) and `N_PERM` (50, 200, 1000) in `detect.py` for the launch series. Report precision, recall and run time for each setting on one world, then on five worlds.
b. Choose an operating point for a tracker that emails a weekly alert, and justify it with your numbers.
c. A permutation test with 50 permutations cannot return a p-value below 1/51. What does that imply for the choice of `ALPHA`?

## Exercise 3. Repair the stock series (90 min)

The stock series has high recall and poor precision because its weeks are dependent.

a. Implement one repair: a block-permutation test (shuffle blocks of weeks of length about the typical ad lifetime), or testing differences between consecutive weeks, or reconstructing the launch flow from start dates and testing that. State what you gain and lose.
b. Score it against the injected truth on ten worlds, as `robustness.py` does. Does it get precision above 80% without losing recall below 60%?
c. Why might a repair that works in simulation fail on real data?

## Exercise 4. How much does the league table depend on you? (60 min)

a. Run `league.sensitivity` with concentration 5, 20 and 100. Report the median Kendall tau and the 95th percentile of brands moving three or more places for each. What does the concentration parameter mean in terms of an analyst's disagreement with equal weights?
b. Remove each metric in turn and rerun the baseline ranking. Which metric's removal changes the top three most?
c. Build a version of the composite that reports a rank *range* (5th to 95th percentile under re-weighting) next to every position. Write the one sentence of guidance a reader needs to interpret it.

## Exercise 5. Break the survivorship rule (75 min)

a. Add a third behaviour to the simulation: a brand that ends ads on a *schedule* (every ad ends after a fixed number of weeks, regardless of performance) and a fourth that ends ads when a *campaign* ends (a share of all ads at once). Measure how informative ad age is for each.
b. Compute how many brand-worlds you need before a hit rate of 60% can be distinguished from 50% at roughly 95% confidence.
c. Write the caveat a tracker should print beside any "longest-running ads" list.

## Exercise 6. The category memo (75 min, 500 words)

You are given the shipped world's output only (the tracker's view, no true quality). A founder asks whether to copy the creative of the three highest-ranked brands and whether the brand that changed its funnel at week 31 is "winning". Write the memo. State what the tracker shows, what it cannot show, which of the earlier results (rank ranges, age informativeness, coverage, small-number limits) change your confidence, and what you would do to learn more before spending money.

---

## Hints and reference points

**Exercise 1b.** Stock turnover is fast for attentive brands (an average ad survives only a few weeks) and very slow for neglectful ones (survival 0.985 a week, so a typical ad runs for dozens of weeks). The stock series in a neglectful brand therefore lags the launch series by months, even though it has more ads to count.

**Exercise 2c.** With 50 permutations the smallest attainable p-value is about 0.02, so a threshold of 0.01 can never be met; every detection would be suppressed. Check this rather than taking it on trust.

**Exercise 3.** The shipped results to beat are, over ten worlds: launch series precision 92%, recall 61%; stock series precision 23%, recall 93%. A repair that reconstructs the flow from start dates should approach the first row, because it *is* the first row.

**Exercise 4a.** With a concentration of 20 each weight typically varies by about 0.09 around 0.2. Smaller concentrations represent analysts who disagree more.

**Exercise 5b.** The standard error of a proportion near 0.5 over n observations is about 0.5/sqrt(n). To separate 60% from 50% at about 95% confidence you need the difference to exceed roughly two standard errors, so n on the order of a hundred or more, and more if the true rate is closer to 50%. Compute it properly.

**Exercise 6.** Strong memos refuse the two easy readings: the top-ranked brands are not established as the best creative, and a changed funnel is not evidence of winning. They say how much the ranking moves under re-weighting, what the brand's age signal rests on, and which cheap observation (for instance a held test of the copied approach, in the spirit of Module 5) would be informative.
