# Syllabus: Marketing, Customer and Strategic Analytics

A twelve-module course that moves from the money behind a metric, through measurement and customer behaviour, to the organisational question of what analytics is for. It is written for working marketers and early-career analysts who can use a spreadsheet and are willing to read a little Python.

The modules are not the same size. Some are a week of work, others an afternoon, and that unevenness reflects how much each topic really needs.

**Status:** All twelve modules are complete (lessons, code, tests, exercises).

## Arc

The course makes one argument in three movements. Metrics only mean something once tied to the economics of the business (Part I). Whether an effect is *caused* by marketing, and what customers do over time, are separate questions that need their own methods (Parts II and III). And none of it matters unless the organisation changes a decision because of it, which is a strategy and governance problem rather than a technical one (Part IV).

## Part I: The economics under the metrics

**Module 1. Unit economics and the marketing financial model** *(built)*
Margin, break-even ROAS, loaded CAC, payback, LTV:CAC, spend ratio; why each simple formula fails and what replaces it. Pricing a consulting fee from the client's P&L.
*Source basis:* HQ Digital financial-model guide and 17/27 Nov posts, extended with cohort analysis.

**Module 2. Reading a P&L as a marketer** *(built)*
Contribution margin, fixed versus variable cost, operating leverage, working capital and why fast-growing brands run out of cash while profitable on paper.

## Part II: Measurement and causation

**Module 3. Measurement design and tracking foundations** *(built)*
Deriving a tracking spec from a strategy, auditing an event export against it, reconciling analytics revenue to the ledger, identity stitching, and consent as a design constraint, on a simulated store with labelled defects.

**Module 4. Attribution and its disagreements** *(built)*
Why platform, analytics and finance numbers differ, what each credit rule assumes, scoring rules against a simulated world with known causal truth, reconciliation and calibration.

**Module 5. Experimentation and incrementality** *(built)*
Power and sample size, the peeking problem, user-level holdouts versus naive comparison, geo-lift with permutation inference, reporting uncertainty honestly.

**Module 6. Media mix modelling in practice** *(built)*
Adstock, saturation and controls fitted from scratch on three simulated years with known channel contributions; why a model that predicts well can still misallocate credit; profile analysis; calibration with lift tests; average versus marginal returns. Bayesian priors are named as the standard next step but not implemented.

## Part III: Customers over time

**Module 7. Cohorts, retention and repeat purchase** *(built)*
Cohort tables and their noise, censoring and exposure, the BG/NBD model fitted from scratch and tested on a holdout, and what breaks when a promotion violates its assumptions.

**Module 8. Segmentation and customer value** *(built)*
RFM and its tie and tenure traps, holdout validation with more than one metric, value concentration, probabilistic customer value with shrinkage. Clustering is deferred to a later revision.

**Module 9. Situations, messages and creative testing** *(built)*
Turning "who is the audience" into "what are they going through now": review mining, angle design, test planning.

## Part IV: Strategy and the AI-era toolkit

**Module 10. Analytics strategy** *(built)*
Strategy versus plan; falsifiable assumptions with priors and tests; KPI trees with arithmetic sensitivity and dashboard reconciliation; an assumption ledger checked against the tracking spec; decision logs scored for calibration.

**Module 11. Competitive and category intelligence** *(built)*
Ad-library and search-demand tracking, funnel-destination changes, composite scores and their sensitivity to weights.

**Module 12. Analytics with AI, and checking it** *(built)*
LLM-assisted querying with ground-truth gates, AI-search visibility audits with confidence intervals, agentic reporting and where it should not be trusted.

## Anchor reading

Each module that leans on published work names it in its own README, and [docs/references.md](../docs/references.md) records what was checked and what was not. In brief:

- Customer-base models (Modules 7 and 8): Fader, Hardie and Lee (2005), BG/NBD, formulas compared against the paper; and Fader, Hardie and Lee (2005), RFM and CLV, existence and abstract only.
- Experimentation (Module 5): Kohavi, Tang and Xu (2020), publisher contents checked, not read in full.
- Causal measurement (Module 4): Gordon, Zettelmeyer, Bhargava and Chapsky (2019), abstract and bibliographic details checked.
- Media mix modelling (Module 6): documentation of PyMC-Marketing, Meridian and Robyn, existence and general approach confirmed.
- Strategy (Module 10): Rumelt (2011) for the diagnosis / guiding policy / coherent action kernel, confirmed via summaries. The plan-versus-strategy distinction used in the module comes from the creator's public post, not from Rumelt.
- Text-to-SQL evaluation (Module 12): Spider (Yu et al., 2018) and Pourreza and Rafiei (2023), abstracts checked.

## Build order and reasoning

All twelve modules are done (4 and 5 share a simulated marketing world; 7 and 8 share a simulated customer base; 10 reuses Module 3's tracking spec). Module 12 was built last because the tooling changes fastest and the verification habits it teaches depend on everything before it.

## Candidate extensions (not built)

The second research loop (`research/04-second-research-loop.md`) suggested five additions that scored well enough to record: value-aware conversion signals, creative fatigue detection, funnel analysis and conversion-rate optimisation, retention-channel economics with holdouts, and the CM1/CM2 split of contribution margin. They are listed in `research/03-idea-backlog.md` under F1 to F5.

## Assessment

Each module ends with a short applied task and a written decision memo of no more than 500 words that states what the numbers support, what they do not, and what the reader should do. The memo is the real assessment. A correct calculation with no decision attached earns little.
