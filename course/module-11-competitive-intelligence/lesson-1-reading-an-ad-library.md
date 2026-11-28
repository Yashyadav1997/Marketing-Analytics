# Lesson 1. Reading an ad library

## What the instrument is

An ad library lists the ads a brand currently has running, usually with the creative, a start date, the platforms it runs on and a landing destination. Combine weekly snapshots of it with organic posts and a search-demand series, add a short written interpretation per module, and you have the outline of a category tracker of the kind practitioners publish. The method is attractive for good reasons: it is repeatable, comparable across brands, and it observes what competitors *do* rather than what they say.

The same property that makes it comparable makes it shallow. What the library records is **activity**: how many ads, how fresh, how long they have run, where they point. It does not record spend, reach, conversion or profit. Every inference from activity to performance is an additional assumption, and the last two lessons test two of the commonest.

## The category we simulate

`simulate.py` generates fifteen fictional brands over 52 tracked weeks (5,758 ads in all). Each week every active ad of a brand survives with some probability, a Poisson number of new ads launch, and each new ad is assigned a landing destination from the brand's current mix:

| Destination | Meaning |
|---|---|
| product | a product detail page |
| homepage | the brand's front page |
| marketplace | a listing on a third-party marketplace |
| quiz | a guided questionnaire that recommends a product |

Seven brands change that mix at some point, ten changes in total, each moving at least 35% of the probability mass. That is the structural "funnel change" a tracker wants to notice, of the kind a public post can describe as a brand's funnel altering several times in two months. We reproduce the pattern, not any real brand's data.

Seven brands are **neglectful**: they launch about two ads a week (1.9 on average) and never switch an ad off because of how it performs. Eight are **attentive**: they launch 3 to 10 a week and switch off weaker ads. This gives the tracker two very different kinds of brand to read, and the next lessons show that the difference matters.

## Four limits to keep in front of you

**Stock and flow.** The snapshot shows the *stock* of active ads. An ad launched under last quarter's funnel is still there. The mix of the stock therefore trails the mix of what the brand is launching *now*, by an amount that depends on how fast the brand turns ads over. New launches (the flow, recoverable from start dates) respond immediately. Lesson 2 measures the difference.

**Coverage.** A tracker sees only part of what exists: some ads are missed, some regions or placements are not exposed. The simulation lets the tracker see 85% of active ads. Lesson 2 shows what happens to detection as that falls.

**Small numbers.** A neglectful brand launches roughly two ads a week. A weekly destination mix estimated from two ads is a very noisy thing.

**Survivorship.** The ads you can see are the ones still running. They are a selected sample, and whether their survival signals success depends on what the brand does with losing ads, which you cannot observe.

## What a written "perspective" is for

The tracker practice of attaching an interpretation to every number is more than decoration. A bare chart invites the reader to supply their own story, and the story is usually that more activity means more success. A written read can name the trap ("this brand's long-running ads may mean nothing more than that nobody turned them off") and say what action follows. In the rest of this module, each result ends with such a read, because the numbers alone would mislead.

## Check your understanding

1. List three things a brand could do in its ad account that would change what a library shows without changing performance.
2. Why does the stock of ads respond to a funnel change more slowly than the stream of new ads? Which brands lag most?
3. Write the one-paragraph "perspective" you would attach to a chart of weekly active-ad counts by brand.
