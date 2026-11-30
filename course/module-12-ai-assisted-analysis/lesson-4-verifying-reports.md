# Lesson 4. Verifying a report

## From answers to documents

Analysts rarely hand over a single number. They hand over a report: paragraphs, tables, claims. A language model can draft one in seconds, with each figure presented in confident prose. The natural safeguard is verification: check the numbers. This lesson asks how far that goes, using a simulated claim-writing agent whose error behaviour is stated.

## Six ways a claim can fail

`claims.py` generates 600 claims from monthly figures (net revenue, cancellation share), each citing a SQL query. The agent writes them with these error modes:

| Mode | What goes wrong |
|---|---|
| Rounding drift | The figure is a few percent off the query result (3 to 8%) |
| Magnitude | The figure is ten times too large or small (a misplaced unit) |
| Stale period | The figure is the previous month's, but the text says the current month |
| Fabricated | The figure has no query attached at all |
| Wrong query, consistent | The cited query is the wrong one (missing status filter; wrong denominator), and the figure matches it exactly |
| Causal claim | "Revenue rose because of the email campaign": no figure to recompute |

Fifty-five per cent of claims are correct; 44% (267 of 600) are wrong or unverifiable.

## Three levels of checking

**L1: recompute the cited query** and compare it with the number written in the report (tolerance 0.6%, enough to allow rounding to three significant figures). **L2:** L1, plus compare revenue claims with finance's independent monthly ledger. **L3:** L2, plus route claims that cannot be recomputed to a person.

| Error mode | Claims | Caught by L1 | By L2 | By L3 |
|---|---|---|---|---|
| Rounding drift | 49 | 100% | 100% | 100% |
| Magnitude | 37 | 100% | 100% | 100% |
| Stale period | 45 | 93% | 93% | 93% |
| Fabricated (no query cited) | 26 | 100% | 100% | 100% |
| Wrong query, consistent | 67 | 0% | 49% | 49% |
| Causal claim | 43 | 0% | 0% | 100% |

And the overall consequence:

| Level | Wrong claims that pass | Correct claims flagged | Claims flagged for review |
|---|---|---|---|
| L1 | 42% | 0% | 26% |
| L2 | 30% | 0% | 31% |
| L3 | 14% | 0% | 38% |

## What the table shows

**Mechanical errors are easy.** A figure that disagrees with its own query (a slipped unit, a drift, a wrong month), or that cites no query, is caught almost every time. If automated verification is only used for this class, it works.

**Traceability is not correctness.** The row that matters is *wrong query, consistent*. The agent cited a query, ran it, and wrote down its result accurately. L1 recomputes the query, finds agreement, and passes the claim, every time. Verification by re-running the cited source cannot catch a claim whose source is itself wrong; it can only confirm that the report is a faithful transcript of a flawed analysis. This is the same blind spot as a dashboard that matches the ledger because errors cancel: agreement between two things that share an origin is not independent evidence.

**An independent anchor catches some of them, where one exists.** L2 compares revenue claims with a ledger that was built separately, and catches every wrong-query revenue claim (33 of 33). It catches none of the cancellation-share claims (0 of 34), because there is no independent source for that quantity. Overall L2 catches 49% of wrong-query claims, which is simply the proportion that happened to be revenue. Again, the control is only as broad as what the business independently measures.

**Causal and interpretive claims are outside recomputation entirely.** "Because of the email campaign" has no number to recheck and can be wrong while every figure around it is exact. The honest options are to route such statements to a person (L3, which flags every one of them) or to restrict machine-written reports to descriptive statements. Calling the claim verified because its numbers match would be a category error, and it is the likeliest way for a confident, correct-looking report to mislead.

**Some stale values slip through.** Stale-period claims are caught 93% of the time, not 100%. The three that escaped are all February revenue claims: the figure written is January's (747,578), and February's true revenue is 748,845, only 0.17% higher and inside the 0.6% tolerance. Where consecutive months happen to be close, a stale number is indistinguishable from a current one. A tolerance wide enough to allow sensible rounding is wide enough to admit such a coincidence, and narrowing it starts flagging correct, rounded figures.

**Fourteen per cent of wrong claims survive everything.** With all three levels, the remaining wrong claims are the wrong-query claims about cancellation share (34 of them, which no ledger covers) and the three coincident stale revenue figures. That is the residue to report, since it is the true risk of the process.

## A policy that follows from this

1. **Every number carries its query and a result snapshot,** so any claim can be recomputed (L1). This is cheap and removes the mechanical failures.
2. **Every query is reviewed once, not every report.** A query library with owners and tests (for example, the golden set of Lesson 2) turns the "wrong query" risk into a one-time review cost. A report assembled from approved queries cannot cite a wrong one.
3. **Reconcile to independent totals wherever they exist (L2),** and list the claims that have no independent anchor so that readers know which numbers are only internally consistent.
4. **Separate description from explanation.** Let a machine draft descriptive sentences from approved queries. Require a human to write or approve any sentence that says *why*.
5. **Publish the residual.** A report that states "of its 40 claims, 33 reconcile to an independent source, 5 are internally consistent only, and 2 are explanations reviewed by a named analyst" is more trustworthy than one that says "all figures verified".
6. **Audit by sampling the passes.** Draw a few claims that passed every check and verify them by hand. If any fail, the checks have a hole.

## Limits

The agent's error modes, the mix of claims and the tolerances are invented to illustrate the pattern. The real distribution of errors in machine-written reports is unknown and will include modes absent from this list (a correct number with a misleading comparison, a chart whose axis hides the change, a claim true of the sample and written as if of the population). What generalises is the structure: verification covers errors it can recompute, independent anchors cover errors where they exist, and the rest needs judgement.

## Check your understanding

1. Add a seventh error mode to `claims.py` (for example, a correct number attached to the wrong month label) and decide which level, if any, would catch it.
2. Why does tightening the tolerance flag correct claims? Find the tolerance at which the correct-claim false-flag rate leaves zero.
3. Write the verification policy for a monthly marketing report at a business you know. What fraction of its claims could be independently anchored?
