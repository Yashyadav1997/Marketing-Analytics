# References and what was checked

Verified on 30 November 2026. This file records, for every external source the course relies on, what it is used for, what was actually checked, and what was not. "Checked" means compared against a primary or publisher page found online during this session. It does not mean the whole work was read. Readers who rely on a source should read it.

## Sources the code depends on

### Fader, Hardie and Lee (2005), BG/NBD

- **Citation:** Peter S. Fader, Bruce G. S. Hardie and Ka Lok Lee, "'Counting Your Customers' the Easy Way: An Alternative to the Pareto/NBD Model," *Marketing Science* 24(2): 275-284. Author copy at brucehardie.com/papers/018/.
- **Used in:** Module 7 (`bgnbd.py`), Module 8 (`rfm.py`).
- **Checked against the paper's equations:**
  - The likelihood, including both terms and the ratio of beta functions, matches `customer_loglik` (the dead term reduces to a / (b + x - 1) times the alive term's gamma factors, as coded).
  - The expected number of transactions in the next period t matches `expected_purchases` exactly, including the arguments of the Gauss hypergeometric function (r + x, b + x; a + b + x - 1; t / (alpha + T + t)) and the denominator.
  - `p_alive` matches the paper's posterior probability of being active.
  - The paper's own Excel formulae for the log-likelihood terms are consistent with the code.
- **Note on the first purchase.** The paper's assumption (iii) says a customer may become inactive "after any transaction", with a pmf indexed j = 1, 2, 3, and X(t) counts repeat transactions. The individual likelihood, which defines the model, has (1 - p)^x for x repeat transactions and no dropout term at x = 0, so the initial purchase is not a dropout opportunity and a customer with no repeats has probability one of being active. The simulator and the lessons follow the likelihood. The prose of the assumption is looser than the equations.
- **Not checked:** the paper's simulation study and empirical results (the paper reports r = 0.243, alpha = 4.414, a = 0.793, b = 2.426 on its own CDNOW data, which was not used here).

### Fader, Hardie and Lee (2005), RFM and CLV

- **Citation:** "RFM and CLV: Using Iso-Value Curves for Customer Base Analysis," *Journal of Marketing Research* 42(4): 415-430.
- **Used in:** Module 8, Lesson 3 (the order-value shrinkage is described as a simplified stand-in for the Gamma-Gamma spend model that this paper pairs with BG/NBD).
- **Checked:** existence, journal, volume and pages, and that the abstract describes a submodel for spend per transaction. The Gamma-Gamma specification itself was not compared with the code, and `estimate_shrinkage_k` is not an implementation of it.

### Gordon, Zettelmeyer, Bhargava and Chapsky (2019)

- **Citation:** "A Comparison of Approaches to Advertising Measurement: Evidence from Big Field Experiments at Facebook," *Marketing Science* 38(2): 193-225, DOI 10.1287/mksc.2018.1135.
- **Used in:** Module 4 (motivation for experiments over observational credit).
- **Checked:** bibliographic details and abstract. The paper reports 15 advertising experiments at Facebook and finds that observational methods often fail to reproduce the experimental effects even with extensive conditioning. That is the claim the module leans on. The module's own simulation is not a replication of it.

### Kohavi, Tang and Xu (2020)

- **Citation:** *Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing*, Cambridge University Press, 2020.
- **Used in:** Module 5 (peeking, multiple comparisons, trustworthiness checks).
- **Checked:** publisher listing and table of contents. Chapter 3 is "Twyman's Law and Experimentation Trustworthiness" (pp. 39-57). Secondary reading notes describe it as covering peeking at p-values, multiple hypothesis tests and sample-ratio checks. The book was not read and its numerical claims (for example about the size of peeking bias) were not compared with this module's simulation.

### Rumelt (2011)

- **Citation:** Richard Rumelt, *Good Strategy / Bad Strategy*, Crown Business, 2011.
- **Used in:** Module 10.
- **Checked:** several independent summaries and a review agree that Rumelt's "kernel" of a good strategy has three parts, a diagnosis, a guiding policy and coherent action, and that "bad strategy" includes long lists of goals mislabelled as strategy. The book itself was not consulted.
- **Correction made:** the syllabus previously credited Rumelt with "the strategy-versus-plan distinction". That framing comes from the creator's public post of 17 November 2026 that seeded this course (research/01-source-extraction.md). Rumelt supports the diagnosis / policy / action structure and the criticism of goal lists; the course's plan-versus-strategy framing is related but not his.

## Sources named but not implemented

### Text-to-SQL evaluation

- **Yu et al. (2018):** "Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL Task," EMNLP 2018 (ACL Anthology D18-1425).
- **Pourreza and Rafiei (2023):** "Evaluating Cross-Domain Text-to-SQL Models and Benchmarks," EMNLP 2023 (arXiv 2310.18538).
- **Used in:** Module 12.
- **Checked:** both exist and the abstracts say what is claimed below. Pourreza and Rafiei report that matching a generated query to a reference query fails for several reasons (underspecified questions, assumptions in both queries, non-deterministic output), that true model performance is underestimated by such matching, and that a GPT-4-based model surpassed the gold reference queries in their human evaluation on Spider. This supports two points in Module 12: grade by result, and treat gold queries as fallible. The metric called execution accuracy in this literature was confirmed to exist and to be reported on Spider; its precise definition in each benchmark was not checked.

### Open-source media mix modelling libraries

- **Named in Module 6:** PyMC-Marketing (PyMC Labs), Meridian (Google) and Robyn (Meta).
- **Checked:** all three exist and are documented as open source. Robyn is described by its comparison pages as ridge regression with automated search; Meridian and PyMC-Marketing as Bayesian, with lift-test calibration supported. Google's LightweightMMM is reported to be superseded by Meridian.
- **Caution:** the comparison pages consulted were published by a library vendor or a third party with commercial interests, and their feature tables and benchmarks were not independently verified. Use each library's own documentation.

## Statements in the course that rest on general knowledge, not on a checked source

These are standard techniques or widely stated facts that the course uses without a citation. They were not looked up during verification:

- Bonferroni and group-sequential alpha-spending designs (Pocock, O'Brien-Fleming) in Module 5. A sentence claiming dedicated experimentation platforms implement them was softened.
- Thompson sampling and Beta-Bernoulli updating in Module 9.
- Goodhart's law in Module 10.
- Difference-in-differences and permutation inference in Modules 5 and 6.
- The event-based data model of GA4 in Module 3.
- Wilson score intervals, Brier scores and spherical k-means with TF-IDF in Modules 8 to 12.

## Verification of the creator material

The research notes in `research/01-source-extraction.md` record what was read from the public Instagram profile and HQ Digital pages and what was not (read 27 November 2026). `research/04-second-research-loop.md` records a second reading on 30 November 2026 of the public guides, the glossary index and the titles of 30 YouTube videos, with its own list of what was not reached. In both, quoted sentences from the creator's pages were produced by an extraction tool and should be checked against the pages before being repeated. Benchmarks from it (for example that loaded CAC runs 60 to 90% above platform CAC) are practitioner-reported and are treated in the course as hypotheses to test, not as findings.
