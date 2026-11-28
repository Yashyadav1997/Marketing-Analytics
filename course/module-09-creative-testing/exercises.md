# Exercises

## Exercise 1. Build a better lexicon (75 min)

a. Run `reviews.py` and read the top terms of the clusters. Add to each situation's lexicon the words that the clusters surface but the lexicon lacks. (Edit `lexicon()` or build your own and pass it to `tag`.)
b. Measure precision, recall and untagged share again. How much of the recall gap closes, and what happens to precision?
c. Now deliberately give two situations much better coverage than the rest. Compare true and tagged rankings. State, in two sentences, the rule you would adopt to keep rankings trustworthy.

## Exercise 2. Validation sample (60 min)

Draw a random sample of 200 reviews from `simulate()`. Treat the true labels as what a human labeller would produce.

a. Estimate the tagger's precision and recall per situation from the sample, with Wilson intervals (`wilson`).
b. Compare with the full-corpus values. For which situations is the sample too small to say anything useful?
c. Use your estimated recalls to correct each situation's tagged share into an estimate of true prevalence. How close do you get, and what assumption are you making about the reviews the tagger misses?

## Exercise 3. When does clustering work? (90 min)

a. Vary `words_per_review` from 1 to 6 and plot median purity over 10 random starts. Where is the knee?
b. Vary the number of situations and their prevalence (make one situation 3% of reviews). When does it disappear from the clusters?
c. Replace bag-of-words with a crude similarity that treats words in a hand-written synonym list as the same token. Does purity improve at the default corpus? What does that say about why modern text methods use embeddings?

## Exercise 4. The curse, quantified (75 min)

Using `creative_tests.summarise`:

a. Plot observed versus true lift of the winner as the number of angles grows from 2 to 40 (extend `TRUE_LIFT` with extra nulls), at 20,000 users per arm.
b. Find the sample size at which the winner's overstatement falls below 2 percentage points for 12 angles.
c. Replace the normal-prior shrinkage with a simple spike-and-slab prior (a fixed share of angles with true effect exactly zero, the rest normal). Does it over-correct less? Report your numbers.

## Exercise 5. Adaptive versus fixed, under drift (90 min)

a. Modify `thompson_vs_equal` so that each angle's true rate drifts upward or downward by up to 20% over the test. How do the two methods compare now on finding the best angle and on conversions earned?
b. Add a 5-day conversion delay (updates arrive late). What happens to Thompson sampling's advantage?
c. Write a policy of three sentences for when your team should use each design.

## Exercise 6. The testing memo (75 min, 500 words)

A brand has twelve candidate angles and enough traffic for 10,000 users per arm. The head of creative wants to run all twelve and ship the winner. Write the memo that states what the tests can and cannot tell them, what you would run instead, and how you would report the result so that nobody forecasts revenue from the winner's observed lift. Use the numbers in Lesson 2.

---

## Hints and reference points

**Exercise 1b.** Expect precision to stay high and recall to rise materially, since the corpus uses only eight words per situation. The ceiling is set by reviews with no situation words and by cross-talk.

**Exercise 2c.** If recall is r for a situation, the true prevalence is estimated by tagged share divided by r. The assumption is that the reviews the tagger misses are no different in kind from those it catches, which fails when the missed words describe a different sub-situation.

**Exercise 3a.** In the shipped runs, median purity was 0.42 with 1 to 2 words and 0.87 with 3 to 4. Look for how the curve behaves beyond that.

**Exercise 4a.** Expect the gap to widen with the number of null angles, since more draws from noise make a larger maximum available. **4b.** At 12 angles, the shipped runs show 14.1% observed against 9.4% true at 20,000 per arm and 12.3% against 11.3% at 80,000, so the answer lies between.

**Exercise 5.** No reference result is provided. If the two methods are close under drift, say why; if one collapses, identify the mechanism.
