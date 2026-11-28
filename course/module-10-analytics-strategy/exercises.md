# Exercises

## Exercise 1. Write a strategy that can fail (75 min)

Choose a business you know well (a real brand, an employer, or a small business you can describe). Write:

a. A diagnosis in two sentences, citing at least one number you could check.
b. A guiding policy.
c. Four choices, at least two of them refusals.
d. Five assumptions, each with a threshold, a prior, a test and a review date.
e. A short note on which assumption, if false, would change the most spend.

## Exercise 2. Build and stress a KPI tree (90 min)

Using public figures for a listed consumer company (annual report or investor presentation), build a profit tree in the format of `data/lumen_strategy.json`.

a. Compute its elasticities with `kpi_tree.elasticities`. Which driver matters most per percentage point?
b. For the three biggest elasticities, explain how the leaf is *not* independent of the others in practice, and name the evidence (an experiment or a model from Modules 4 to 6) that would measure the link.
c. Plant a reporting error as Lumen's dashboard has, and check that `reconcile` finds it.

## Exercise 3. Extend the ledger (60 min)

Add three checks to `ledger.review` and tests for each. Suggestions: a KPI with no named owner; an assumption with a prior above 90% or below 10% (what does each say about how it should be tested?); a decision referenced by no KPI; an identity-dependent KPI whose events carry no persistent customer identifier in the tracking spec. Run the extended review on the Lumen file and on a file of your own.

## Exercise 4. Keep a real decision log (two weeks, 45 min setup)

Log at least ten forecasts of your own, on anything with a known outcome inside two weeks: whether an ad test will beat control, whether a colleague will reply, whether a metric will exceed a threshold. State a probability each time. At the end:

a. Score them with `decisions.brier` and tabulate calibration with `calibration_table` (bins will be sparse; say so).
b. State whether you were over- or under-confident and by roughly how much, and what you cannot conclude from ten entries.

## Exercise 5. The measurement roadmap memo (75 min, 500 words)

Using the ledger findings for Lumen (five high severity, five medium), write the memo that decides what the analytics team does in the next quarter. Rank the work by the size of the decision each finding protects, not by ease. State what you would *stop* measuring and why, which test you would run first and with what sample, which tracking change must precede it, and what result would change the strategy.

---

## Hints and reference points

**Exercise 1e.** The usual answer is the assumption on which a refusal rests: a refusal that costs revenue today is justified only by a belief about tomorrow.

**Exercise 2b.** In Lumen's tree the multiplicative drivers share an elasticity of 1.97, and media is −0.83. Sessions and conversion are linked through audience breadth; the experiment is a media-level holdout (Module 5), and the model is Module 6's marginal-return analysis.

**Exercise 3.** An assumption with a prior near 50% is where a test is most informative; near 95% or 5% the test mostly confirms what the team already thinks, so it should be justified by stakes, not by doubt.

**Exercise 4.** With ten entries the calibration table is too sparse to read bin by bin. Use the Brier score against the 0.25 baseline and report the average stated probability against the proportion of events that happened. In `decisions.py`'s simulated team, the scores differ by hundredths while the miscalibration is large; expect your own result to be noisy.

**Exercise 5.** A strong memo notices that the untracked `marketplace_order` event blocks the KPI that tests A4, which in turn sits under one of the strategy's refusals. Fixing the tracking comes before any analysis of marketplace customers, however attractive the analysis.
