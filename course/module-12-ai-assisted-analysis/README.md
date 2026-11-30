# Module 12. Analytics with AI, and checking it

## Why this module comes last

Language models now write queries, summarise dashboards, draft reports and answer questions about brands. Used well, they make a competent analyst faster. Used carelessly, they produce numbers that look exactly like correct numbers: a query runs, a figure appears, a paragraph explains it. The earlier modules each described a way a number can be wrong while looking fine (a dashboard that matches the ledger by cancelling errors, a model that predicts well but misallocates credit, a winner that was only the luckiest of twelve). A language model adds one more source of such errors and generates them at scale.

This module does not teach prompting. Tools and models change quickly and advice about them dates in months. It teaches something that does not: how to *measure* whether an AI-assisted analysis can be trusted, using the same habit as the rest of the course, which is to build a world where the right answer is known and score the method against it.

## What the module covers

1. **Text-to-SQL, graded.** A real SQLite database, eleven business questions with a gold query, equivalent queries, and plausibly wrong queries. Which checks catch which errors, and how often?
2. **Asking more than once.** When does agreement across repeated attempts indicate correctness, and when does it only indicate a consistent mistake? How large a golden set do you need to measure accuracy at all?
3. **AI-search visibility.** How many prompts and repeats before "the engine mentions us 27% of the time" means anything, and why naive intervals mislead.
4. **Machine-written reports.** What verification of the numbers in a report can and cannot establish.

## No model is called

There is no live language model in this repository and none was used to generate the results. The "analyst" and the "claim-writing agent" are simulations with stated, adjustable error behaviour. This is deliberate: the aim is to evaluate *checks*, and that needs known truth and controllable errors. The harness is model-agnostic. To test a real model, implement `ask(question) -> Answer` (a SQL string, run through `analyst.execute`) and pass it to the same gates and evaluations. What the results below say about a real model is nothing; what they say about the checks is a good deal, and the real model's own accuracy and error correlation are exactly the two numbers you must measure for yourself.

## Outcomes

1. Build a graded question set with gold, equivalent and wrong queries, and compare answers by result rather than by text.
2. Measure how much each type of automated check catches, and what each cannot see.
3. Explain when majority voting helps and where it helps least.
4. Size a golden set, and state the uncertainty in an accuracy estimate.
5. Design an AI-visibility study that accounts for clustering, and read its intervals correctly.
6. Define a verification policy for machine-written reports, with an explicit statement of what it does not cover.

## Contents

| Part | File | Time |
|---|---|---|
| Lesson 1 | [Grading a model's SQL](lesson-1-grading-sql.md) | 75 min |
| Lesson 2 | [Asking again, and knowing your accuracy](lesson-2-asking-again.md) | 75 min |
| Lesson 3 | [Measuring AI-search visibility](lesson-3-ai-visibility.md) | 75 min |
| Lesson 4 | [Verifying a report](lesson-4-verifying-reports.md) | 60 min |
| Exercises | [exercises.md](exercises.md) | 5 hours |
| Code | [code/](code/) | reference |

## Running it

Standard library only (SQLite is included with Python). The scripts are slower than most in this course; the tests are quick.

```bash
cd course/module-12-ai-assisted-analysis/code
python3 -m unittest -v     # 25 tests, about 5 seconds
python3 shop_db.py         # the database
python3 evaluate.py        # gates, self-consistency, golden-set sizing (about 35 seconds)
python3 visibility.py      # AI-search visibility audit (about 25 seconds)
python3 claims.py          # report verification (about 2 seconds)
```

## Reading

See [docs/references.md](../../docs/references.md) for what was checked. Two papers are relevant to grading text-to-SQL. Yu et al., "Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL Task" (EMNLP 2018), is the benchmark in which this evaluation literature is rooted. Pourreza and Rafiei, "Evaluating Cross-Domain Text-to-SQL Models and Benchmarks" (EMNLP 2023), reports that matching a generated query to a reference query fails for several reasons (underspecified questions, assumptions in both queries, non-deterministic output), that models' true performance is underestimated by such matching, and that in their human evaluation a GPT-4-based model surpassed the reference queries on Spider. Two consequences for this module: grade by result and not by text, and treat the gold query as fallible too. Neither paper was read in full, and the harness here is not an implementation of either benchmark.

Everything in the module is simulated, including the database, which is invented and small. Error rates, attractor settings and engine behaviour are chosen to make mechanisms visible and are not estimates for any real model.
