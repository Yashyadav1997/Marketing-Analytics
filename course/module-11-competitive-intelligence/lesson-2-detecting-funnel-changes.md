# Lesson 2. Detecting funnel changes

## The question

Has this brand changed where its ads send people? Each week a brand's ads are spread over four destinations, so each week gives a vector of counts. A structural change means the underlying mix shifted at some week and stayed shifted. We want to find those weeks without crying wolf on the ordinary week-to-week wobble that comes from counting a few ads.

## The method

For a series of weekly count vectors, take every possible split week and compare two stories: one mix throughout, or one mix before the split and another after. The log-likelihood ratio (a G statistic) measures how much better the two-mix story fits. The best split is the one that maximises it.

A large G on its own proves little, because the best of fifty splits of pure noise will look impressive. Significance therefore comes from a **permutation test**: shuffle the weeks, recompute the best G, repeat 200 times, and see how often shuffled data does as well as the real series. Segments that remain significant are split again (binary segmentation), so that a brand with two changes yields two detections. Detections count as hits if they fall between 3 weeks before and 14 weeks after a true change, matched one-to-one.

The permutation test carries an assumption that is easy to miss and decisive here: **weeks must be exchangeable if nothing has changed.** Shuffling the weeks is only a fair imitation of "no change" if the order of the weeks carries no information.

## Two series, two outcomes

There are two natural series to test: the new ads launched each week (the flow), and the whole active stock each week. Run on the shipped world, scored against the ten injected changes:

| Series | Detections | Caught | Precision | Recall | Mean delay | Quiet brands flagged |
|---|---|---|---|---|---|---|
| New launches each week | 8 | 8 | 100% | 80% | 0.8 weeks | 0% |
| Active stock each week | 45 | 10 | 22% | 100% | 0.9 weeks | 88% |

("Quiet" brands are those with no injected change.) The stock series catches every change and drowns it in false alarms: 45 detections for ten real changes, and nearly nine in ten quiet brands flagged at least once.

The cause is exchangeability. An ad launched in week 10 appears in the stock in weeks 10, 11, 12 and onwards until it is switched off, so the count vector this week is mostly last week's vector plus a few changes. The weeks are strongly dependent: for brands with no change at all, the lag-1 autocorrelation of the weekly product share averages 0.55 in the stock series and -0.02 in the launch series. Shuffling them destroys that dependence, so the shuffled data look far more erratic than a genuinely stable stock does, and the real, smoothly drifting series appears to differ from "noise" in almost every brand. The test is not wrong about the data; it is answering a different question from the one we asked.

The launch series, by contrast, is made of fresh draws each week, so weeks are very nearly exchangeable under "no change", and the permutation test is calibrated: no quiet brand flagged, every detection real.

## Is that one dataset or a pattern?

Repeating over ten simulated worlds (115 true changes):

| Series | Precision | Recall | Mean delay | Quiet brands flagged |
|---|---|---|---|---|
| New launches each week | 92% | 61% | 0.3 weeks | 1% |
| Active stock each week | 23% | 93% | 1.8 weeks | 98% |

The pattern holds. The stock series has high recall and unusable precision. The launch series is precise and almost on time, but misses more than a third of changes. A tracker has to pick which error it can live with: noise that someone must triage, or silence about some real changes.

## Why the launch detector misses changes

Split recall by brand type:

| Brand type | Changes caught by the launch detector |
|---|---|
| Attentive (launch 3 to 10 ads a week) | 51 of 62 |
| Neglectful (launch 1 to 3 ads a week) | 19 of 53 |

A neglectful brand launches about two ads a week. A mix estimated from two ads a week, over perhaps a dozen weeks after a change, simply does not contain enough information to separate the new mix from the old, however good the test. These are not failures of the method. They are the honest limit of what that data can show, and a tracker should say so: "no change detected" is a weaker statement for a low-volume brand than for a high-volume one.

The stock series catches 49 of 53 changes at neglectful brands (and 59 of 62 at attentive ones), because a stock of many ads averages out the small weekly launch counts. The price is the false-alarm problem above, which does not go away. There are statistical repairs (block permutations that respect dependence, or models that explicitly track how long ads live), and Exercise 3 asks for one. The simplest repair is not statistical: use start dates to recover the flow, and test the flow.

## Coverage

What if the tracker sees only part of the library? Rerunning the launch detector with the share of active ads observed at 85%, 50% and 25% (five worlds each):

| Coverage | Precision | Recall |
|---|---|---|
| 85% | 91% | 66% |
| 50% | 96% | 56% |
| 25% | 92% | 33% |

Precision barely moves, since the test's calibration does not depend on how many ads are seen, but recall falls steadily, to a third of changes at quarter coverage. Thinning is just a smaller sample, and a smaller sample has less power. The practical rule is that coverage should be a stated property of every tracker output ("seen 85% of active ads"), and a quiet reading at low coverage should not be reported as stability.

## What to report

A detection is a *hypothesis worth a look*: "Brand X's launches moved from product pages toward the quiz around week 27, with the mix shifting from A to B." It is not a conclusion about strategy. Whether the change reflects a test, a seasonal switch, a new agency or a failed landing page needs other evidence, and the module on strategy (Module 10) shows how to hold such readings as assumptions rather than facts.

## Check your understanding

1. Explain in your own words why shuffling the weeks of the stock series produces false alarms but shuffling the weeks of the launch series does not.
2. A brand launches 1.5 ads a week. Roughly how long after a true change would you expect any detector to need before it can see it? What would you tell a stakeholder who asks "has it changed?" after three weeks of silence?
3. Choose precision or recall as the metric that matters more for a tracker that sends a weekly alert to a busy strategist. Defend the choice.
