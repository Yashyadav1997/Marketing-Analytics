# What we built, and how to use it

This document is the map. If you only read one file before a class, an interview or a conversation about the work, read this one. It says what exists, what each piece is for, where the evidence is thin, and which file to open next.

## In one paragraph

Over a series of sessions we built a small body of work around one question that every online business has to answer: *what does it cost to win a customer, and how long until that customer pays the money back?* It exists in four forms. There is a twelve-module course that teaches the surrounding ideas. There are three command-line products that answer the question for three different kinds of user, all sharing one engine. There is a single-file browser workbench that lets anyone drop in a spreadsheet and see the answer without installing anything. And there is a set of teaching and planning documents, plus test data, so the work can be shown to a class, an interview panel or a reader of a paper.

The most useful thing the work turned up is not a metric but a habit. Payback depends on the ad spend, and the order data does not contain the ad spend. So the same customers can look brilliant or loss-making depending on one number somebody typed in. Everything here is built to keep that visible: figures are tagged *observed* or *assumed*, and the sensitivity table exists so nobody forgets it.

## The pieces

### 1. The course (`course/`, in the Marketing-Analytics repo)
Twelve modules in four parts, each with lessons, exercises, a case study, tested code and synthetic data: unit economics, P&L for marketers, measurement, attribution, experimentation, marketing-mix modelling, cohorts and retention, segmentation and value, creative testing, analytics strategy, competitive intelligence, and AI-assisted analysis. It began from a research pass over public material by one marketing educator and was widened and gap-checked against what a serious analytics curriculum needs. Everything is written from scratch.

### 2. The shared engine (`analytics-core` repo)
Pure-Python, no dependencies. It holds the definitions that every product uses, so a fix lands in all of them:

- revenue is order value minus discount, on delivered orders only; gross profit subtracts cost of goods;
- a *new customer* is a customer in the month of their first delivered order;
- *loaded CAC* is all acquisition cost (media, agency, creative, tools) over new customers, while *platform CAC* counts media only;
- *break-even ROAS* is one over gross margin;
- *payback* is read from observed cumulative gross profit per customer, cohorts pooled, not from a formula that assumes a steady repeat rate;
- a *reconciliation waterfall* sorts the gap between a finance ledger and an analytics export into untracked orders, duplicates, phantom ids, missing ids and value differences, and warns when large errors cancel.

### 3. Three products on that engine

| Repo | For | Main commands |
|---|---|---|
| `d2c-analytics` | One brand's own team | `unit-economics`, `reconcile`, `demo` |
| `agency-analytics` | An agency with many clients | a portfolio command that reads one folder per client, flags trouble, and checks whether the fee is viable; one client's broken file never stops the others |
| `consultant-analytics` | A freelancer on a first call | `diagnose`, `scope`, `test-size`, `demo` |

`d2c-analytics` also carries converters for real public data (UCI Online Retail, Olist, the Indian quick-commerce and orders-and-returns Kaggle sets). Each converter prints its assumptions every run and refuses obviously wrong mappings, for example a "customer" column with three distinct values.

### 4. The workbench (`app/index.html`)
One HTML file. Open it in a browser, drop in an order export, optionally a costs file, a ledger and an analytics export. It guesses your columns (you can correct them), asks for the assumptions it needs, and returns:

- **Summary and findings**, each with evidence, why it matters, and a question to ask the client;
- **Unit economics** by month, with CAC, margin and break-even ROAS;
- **Cohorts and payback**, with a curve against CAC and a table that scales the spend;
- **Segments** by any column in the file;
- **Reconciliation** of an analytics export against a ledger;
- **Calculators** for fee viability, A/B test size, break-even ROAS and fee scenarios;
- **Data and method**, a log of every exclusion and every assumption, with the definitions.

Reports export as standalone HTML or Markdown. Nothing is uploaded; the page works offline. Its arithmetic was checked against the Python engine on the engine's own demo files and agrees exactly (CAC 1,252.82; the whole reconciliation waterfall to the rupee). An independent adversarial test pass then found sixteen problems on messy inputs, and the serious ones were fixed.

### 5. The documents
- `class-script.md`: a fifty-minute spoken script with plain-language explanations of every term and number, a question bank, and five-minute and thirty-second versions.
- `product-plan.md`: audiences, scope, what was left out and why, rollout, QA log.
- `getting-started.md`: how to run the three products on sample and public data.
- `what-we-built.md`: this file.

### 6. The test data (`downloads/test-data/`)
Four small sets, built so each one shows something different. Details are in the test-data guide; in short: a clean set with a ledger and analytics export that disagree on purpose; an Indian-formatted order file; a quick-commerce file with no customer id; and a deliberately broken file that triggers every guard.

## How to use it in three settings

**A class.** Open the workbench, press *Load sample data*, and walk the tabs. Stop at the sensitivity table on the Cohorts tab and ask the room to predict what happens to payback if spend doubles. Then load the Indian-format file and have students change the cost-of-goods assumption and defend the new verdict. The class script has the wording.

**An interview.** Keep the workbench and one real-looking file ready. Lead with the sensitivity table, not the dashboard: it shows that you know the difference between what data says and what you assumed. Say plainly that the data is synthetic and the tool has never run on a real company's export.

**A paper or report.** Run a dataset, export the HTML report, and cite the definitions from the Data and method tab. Report assumptions as assumptions. Treat the figures as descriptive; none of it shows that advertising *caused* a sale.

## What this is not, and where the evidence is thin

- **Never run on real company data.** Everything was checked on invented data and on two synthetic public datasets. The first real export will test the tools as much as the business.
- **Cost of goods and ad spend are typed in.** Unless a file supplies them, they are assumptions, and margins and payback inherit them.
- **Descriptive, not causal.** Attribution, incrementality and forecasting are outside the workbench and the products.
- **Gross profit only.** Delivery, payment fees, support and returns handling are not subtracted.
- **Size.** The workbench reads a file whole into memory. About 300,000 rows takes a second or two; beyond that, use the max-rows box or the Python tools.
- **One unreconciled figure.** In the Indian orders-and-returns dataset, about 20% of orders came out as returned in our run, against 13.3% of items on the dataset's own page. They are different bases and we have not reconciled them, so do not quote the 20% as a fact about the data.

## Where things live

- GitHub (account `Yashyadav1997`): `marketing-analytics` (course, docs, workbench), `analytics-core`, `d2c-analytics`, `agency-analytics`, `consultant-analytics`.
- Google Drive, Colab folder: the "India Marketing Analytics Demo v2" notebook and the class script as a Google Doc.
- The download bundle: `marketing-analytics-bundle.zip` contains the workbench, every document as a standalone HTML page, the Markdown sources, and the test data.
