# Product plan: the Marketing Analytics Workbench

A single HTML file that takes an order export, optionally a cost file, a ledger and an analytics export, and returns unit economics, cohort payback, segment profiles, a reconciliation waterfall and consulting calculators. Opens in any browser, runs offline, uploads nothing.

File: `app/index.html`. The three CLI products (d2c, agency, consultant) stay as the engine-of-record; the workbench is the front door that lets a student, an interviewer or a client try the same logic without installing Python.

## 1. Why this exists

The CLI tools are credible but invisible. A panel or a class cannot be asked to open a terminal, and a screenshot of text output persuades nobody. What persuades is dropping in a file and watching the analysis appear, then watching a single assumption flip the verdict. The workbench exists to make that moment possible in under two minutes, on any laptop.

Three audiences, three uses:

| Audience | What they do with it | What it must show |
|---|---|---|
| Class | Load the sample, then a real Kaggle file | Concepts made visible; plain-words panels; the assumed-vs-observed tags |
| Interview panel | 5-minute live demo on a file they supply | Speed, honesty about limits, a defensible method |
| Research paper | Run a dataset, export the log and definitions | Reproducible definitions and a data log that records every exclusion and assumption |

## 2. What was reviewed before building

Ready-made marketing-analytics dashboards (the usual SaaS category: attribution, cohort and LTV tools) tend to share a layout: a data-source step, a column or event mapping step, a KPI strip, then tabbed views for cohorts, segments and funnels. I borrowed that skeleton because users already know how to read it. I did not copy any vendor's code, branding or text, and I could not inspect the source of the commercial ones in any case. What I deliberately did differently:

- **Assumptions are first-class.** Every figure carries an *observed* or *assumed* tag. Most dashboards show a CAC with no hint of what went into it.
- **Findings come with a question to ask.** Each finding has evidence, why it matters, and an ask, borrowed from the consultant tool. It turns a chart into a conversation.
- **It refuses to over-claim.** A customer column with 3 distinct values switches cohorts off. A suspiciously flat segment table is flagged. No costs means no CAC, not a CAC of zero.
- **Plain-words panels** on every tab for audiences without a marketing background.

## 3. Scope

**In (v1, built):**
- CSV ingestion by drop or picker, delimiter sniffing, quoted fields, Indian and ISO date and money formats, item-level rows rolled up to orders.
- Column guessing with manual override; status mapping (delivered, cancelled, returned, ignore).
- Assumptions panel: cost of goods %, monthly media and other spend, matching window, warm-up months, currency, payback horizon.
- Tabs: Summary and findings, Unit economics, Cohorts and payback with spend sensitivity, Segments (any column), Reconciliation, Calculators (fee viability, test size, break-even ROAS, fee scenarios), Data and method.
- Exports: standalone HTML report, Markdown summary, print to PDF.
- Built-in invented sample, including defective ledger and analytics files.

**Out (deliberately):**
- Attribution and incrementality. Descriptive numbers cannot say what caused a sale; the workbench says so on every report.
- Forecasting, LTV prediction, anything that needs a fitted model.
- Accounts, storage, sharing. Data never leaves the browser, which is the privacy story.
- Files beyond a few hundred thousand rows. The page loads a file whole; a max-rows box is the workaround.

## 4. Verification

The engine logic was ported from `analytics-core`, so the first test is agreement. On the engine's own seeded demo files, the workbench and the Python code give the same weighted loaded CAC (1,252.82), the same cohort curve, the same first-month figures, and the same reconciliation waterfall to the rupee (ledger 10,258,875; analytics 8,298,999.73; untracked 2,628,482; duplicates 402,242). That checks the arithmetic, not the real-world usefulness. An independent adversarial pass on messy inputs is logged in section 7.

## 5. Known limits, stated plainly

- Only tested on the invented demo files and the two synthetic Kaggle datasets from earlier sessions. Never run on a real company's export.
- Gross profit excludes delivery, payment fees, support and returns handling.
- With an assumed spend, CAC and payback are illustrations. The sensitivity table exists so nobody forgets that.
- The default 70% cost of goods is a placeholder, not a finding.
- Statistical tests (test size) assume two arms, 5% significance, 80% power, an even split.

## 6. Rollout

1. **Now:** `app/index.html` in this repo; open it locally. Optionally publish it as a private page for phone access.
2. **Class use:** run the sample first (concept), then a Kaggle file with the matching columns (realism), then ask students to change the spend assumption and defend the verdict.
3. **Interview use:** keep the sample and one real file ready; lead with the sensitivity table, not the dashboard.
4. **Paper use:** export the HTML report and the data log; cite the definitions in the Data and method tab; state the assumptions as assumptions.
5. **Later, if wanted:** a Python-backed mode for million-row files; shared definitions file so the CLI and workbench cannot drift; a channel-level view once a dataset with spend by channel exists.

## 7. QA log

Recorded below after the independent test pass.
