# Exercises

## Exercise 1. Extend the question bank (90 min)

Add four questions to `questions.py`, each with a gold query, at least two wrong queries and, where natural, an equivalent. Include one question whose correct answer depends on a definition that is *not* in the schema (for example, what counts as an active customer), and one where a wrong query returns the right answer by coincidence on this data.

a. Run `evaluate.collect` and report accuracy per question.
b. For each wrong query, state which gates (`executes`, `plausible`, `control_total`) could catch it. Add a control total for at least one new question and measure the change in coverage.
c. What does the coincidence case tell you about grading by result? How would you detect such cases in a real question set?

## Exercise 2. A smarter gate, and its trap (75 min)

Write a gate that inspects the SQL text: reject any query that computes revenue (`gross_value`) without referencing `status`.

a. Measure its catches and false rejections with `gate_table`. How much of the missing-status family does it catch?
b. Now add an equivalent query that is correct but filters through a view or subquery without the word `status` in the main statement. What happens to your false-reject rate?
c. Explain why gates written after seeing the errors tend to overfit those errors, and how you would evaluate a gate on errors it was not designed for.

## Exercise 3. When does voting hurt? (90 min)

Using `SimulatedAnalyst` and `evaluate.self_consistency_by_question`:

a. Lower `base_accuracy` to 0.4 and rerun. At what single-attempt accuracy does a majority of five become *worse* than one attempt, and how does the `attractor` setting change that point?
b. Plot majority accuracy against single-attempt accuracy for attractor values 0, 0.7 and 1.0 using a single made-up question with one right and two wrong variants.
c. A colleague proposes accepting any answer where three of five attempts agree. Using your results, state the question types for which that is and is not safe.

## Exercise 4. Size the golden set (60 min)

a. You believe a model is 75% accurate and want to know whether a prompt change moves it to 85%. Using the Wilson interval (`evaluate.wilson`) and a simple simulation, find how many questions you need so that the two intervals rarely overlap.
b. Real questions differ in difficulty. Rerun the golden-set simulation sampling *questions* (each question's accuracy as in `by_question`) rather than resampling attempts. Does the interval widen? By how much?
c. Write the maintenance plan for a golden set: owner, update triggers, how stale gold answers are detected.

## Exercise 5. Design a visibility study (90 min)

You have a budget of 1,000 runs.

a. Using `visibility.coverage` and `design_effect`, choose the number of prompts and repeats that minimise the honest interval width for a mid-ranked brand. How does the answer change if each *prompt* costs three times a repeat (because writing and validating prompts is expensive)?
b. Compute how many prompts at one run each would give an interval of about ±3 points for a brand near 25% visibility.
c. Add a second engine with different brand effects to `make_world`. How would you combine two engines into one number, and what would you report instead?
d. Write the paragraph you would add to a client deck to describe what the visibility figure does and does not mean.

## Exercise 6. Extend the claims verifier (75 min)

a. Add an error mode: a correct number attached to a wrong month label ("March" for April's value). Which level, if any, catches it? Add a check that would.
b. Tighten the tolerance until correct claims start being flagged. Plot false-flag rate against missed-stale rate.
c. Add a claim family with no independent ledger and measure how many wrong-query claims survive L2 as the share of such claims grows.

## Exercise 7. The AI-assisted reporting policy (90 min, 700 words)

Write the policy your analytics team would adopt for using AI to produce a monthly marketing report. Cover: what machines may draft; which numbers must come from approved queries; which independent control totals exist and which numbers have none; what a human must approve; how the golden set is used and refreshed; how you will sample claims that passed; what the report states about its own verification; and the single check you would add first. Use figures from the four lessons, and state which of them would have to be re-measured on your real model before the policy could be trusted.

---

## Hints and reference points

**Exercise 1c.** Q9 in the shipped bank. Results match, queries do not. Detect it by running each query against *other* data (a different month, or the same schema on a synthetic variation) and comparing results again, so that coincidence on one dataset is unlikely to persist.

**Exercise 2.** In the shipped runs the missing-status family is the commonest single error. A text rule for it will look excellent on the questions you wrote it from; test it on queries from questions it has not seen.

**Exercise 3a.** With errors spread over several variants, majority voting can still beat a poor single attempt, because the right answer need only be the *most common*, not a majority. With a single dominant wrong answer (attractor 1.0) it loses that advantage. Expect the crossover to fall where the dominant wrong answer is more probable than the right one.

**Exercise 4a.** To separate 75% from 85% at conventional confidence takes on the order of a couple of hundred questions per arm, more for a stricter standard. Check with your own simulation.

**Exercise 5b.** The shipped runs give an interval width of about 13 points at 200 prompts with one run each, and width falls with the square root of the number of prompts, so you should land near 1,000.

**Exercise 6a.** A wrong month label with the right value-for-that-month attached to the cited query is caught if the verifier also checks that the query's month parameter matches the label in the text, which is a parsing task rather than a recomputation task.

**Exercise 7.** The strongest answers decline to claim that the checks make the report correct and instead state, for each claim type, the evidence that supports it and the residual risk.
