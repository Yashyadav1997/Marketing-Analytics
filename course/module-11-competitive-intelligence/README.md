# Module 11. Competitive and category intelligence

## What this module is for

Most marketing teams can describe their own funnel in detail and their competitors' in anecdotes. Public ad libraries, public organic posts and search-demand tools make it possible to watch a category systematically, weekly, without privileged access. The practitioner sources behind this course describe exactly that kind of surveillance layer: a recurring read on a category's paid activity, organic output and search demand, with a written interpretation attached to each number. The idea is sound. Its hazard is that activity is easy to count and performance is invisible, and a league table built from the first invites readers to infer the second.

So this module is half a method and half a warning. It builds the pieces of a tracker (snapshots, a change detector, a composite score, a demand read) and then tests each against a simulated category in which the truth is known, to see what they can and cannot support.

## Outcomes

1. Explain what an ad library measures, what it cannot, and how coverage and survivorship limit it.
2. Detect structural changes in a competitor's landing-destination mix, and say why the choice of series (new launches versus the active stock) decides whether the test is valid.
3. Build a composite league score and quantify how much its ranking depends on arbitrary weights.
4. Measure how informative ad age is as a signal of quality, and what that rests on.
5. Estimate demand growth from search data and state how measurement noise erodes rankings.

## Contents

| Part | File | Time |
|---|---|---|
| Lesson 1 | [Reading an ad library](lesson-1-reading-an-ad-library.md) | 45 min |
| Lesson 2 | [Detecting funnel changes](lesson-2-detecting-funnel-changes.md) | 90 min |
| Lesson 3 | [Scores, survivorship and demand](lesson-3-scores-survivorship-and-demand.md) | 90 min |
| Exercises | [exercises.md](exercises.md) | 4 hours |
| Code | [code/](code/) | reference |

## Running it

Standard library only.

```bash
cd course/module-11-competitive-intelligence/code
python3 -m unittest -v     # 20 tests, about 3 seconds
python3 simulate.py        # the fictional category and its injected changes
python3 detect.py          # change detection on the shipped world, scored against the truth
python3 robustness.py      # the same over 10 worlds, by brand type and by coverage (about 35 seconds)
python3 league.py          # composite league table and weight sensitivity
python3 survivorship.py    # does a long-running ad mean a winning ad? (about 20 seconds)
python3 search.py          # growth ranking from search counts, with and without tool noise
```

## About the data

Fifteen fictional brands in a fictional category are tracked for 52 weeks, after a 26-week burn-in. Each runs a stock of ads, switches some off each week, launches new ones, and points each new ad at one of four destinations (product page, homepage, marketplace listing, quiz). Seven brands change their destination mix at some point (ten changes in all). Seven of the fifteen are "neglectful": they launch few ads and never switch one off on performance. Every ad has a true performance score, and every brand a true quality, which no real tracker has. The tracker sees each active ad with probability 85%.

All names, rates and effects are invented. The simulation encodes assumptions about how brands behave, notably how much they cull ads by performance, and the survivorship lesson shows that its conclusions depend on one of them. Nothing here describes any real company.

## Ethics and terms of use

Public ad libraries and search tools exist so that advertising can be inspected, and observing them in aggregate is ordinary competitive research. A few habits keep it that way. Read and follow each platform's terms for automated or bulk access before building a collector, and prefer official interfaces where they exist. Collect only what is public and avoid anything that identifies private individuals. Treat what you gather as evidence about advertising activity, never as a basis for claims about a named company's performance, finances or intentions that the data cannot support. This is not legal advice; terms and rules differ by platform and jurisdiction.
