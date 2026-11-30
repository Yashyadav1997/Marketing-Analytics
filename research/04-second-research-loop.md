# Second research loop: long-form content and published guides

Run on 30 November 2026 with the same method as the first pass (`02-agentic-loop-method.md`): observe, widen, extract, score, gap-check against the built course. The purpose was to check the twelve-module syllabus against what the creator actually teaches in longer formats, and to find topics worth adding.

## What was read, and what was not

| Source | Access | Used for |
|---|---|---|
| HQ Digital guides index | Public page | Which long-form guides exist |
| Glossary index (24 terms, six categories) | Public page, index only | The vocabulary he teaches |
| GEO guide hub and its sub-guide "How to measure AI visibility without fooling yourself" | Public pages, read through a query extraction | Comparison with Module 12 |
| Meta Ads for D2C guide | Public page, read through a query extraction | Comparison with Modules 3, 4, 5 and 9 |
| YouTube channel | Channel description and the 30 most recent of 142 listed videos, titles and dates only, via a structured provider; the channel page itself refused a direct fetch | Topic mix |
| Newsletter | Not found. The Instagram bio mentions one but no public archive surfaced | None |
| Paid courses, vault, members' feed, podcast | Not accessed | None |

No video was transcribed, so everything below about video content is inferred from titles. The two guides were read through an extraction tool rather than word for word; the quoted sentences come from its output and should be checked against the pages before being repeated elsewhere.

## What the channel is about

The channel describes itself as AI-first marketing: agents, answer-engine optimisation, AI-assisted ad strategy and tools. Classifying the 30 most recent titles by hand (a judgement call, and a title can sit in two groups) gives roughly:

| Theme | Titles |
|---|---|
| Paid media (Meta, Google), platform changes and plans | 8 |
| AI tools, Claude and agents for marketing | 7 |
| Education, career and agency advice | 5 |
| Strategy and economics (value proposition, first budget, why D2C brands fail, audience personas) | 4 |
| Retention and conversion-rate optimisation | 3 |
| AI search and AEO | 2 |
| Competitive traffic look-ups | 1 |

Two readings follow. Most output is practitioner and tooling content, which dates quickly. And the genuinely analytical material (unit economics, retention, strategy, measurement) is a minority of titles but concentrated in the long guides, which is where this course's first pass already looked.

## Agreement with the course

- **Economics before metrics.** The glossary defines gross margin, break-even ROAS, contribution margin (split into CM1 and CM2), loaded CAC, LTV:CAC and payback, and the Marketing Financial Model guide chains them. Modules 1 and 2 cover these and go further on the formulas' failure modes.
- **Platform numbers are not the truth.** The glossary's blurbs say platform ROAS "lies", that most brands "use the default and inflate their numbers" on attribution windows, and that every attribution model "is wrong". Module 4 tests exactly that against known ground truth.
- **Situations, not keywords.** The GEO framework's "I" step says to work backwards from the problem the product solves and map the situations and occasions when someone needs it. That is the same idea as the Who × Now framework behind Module 9.
- **Honesty about AI-visibility measurement.** The GEO measurement guide says there is no clean ranking report for AI answers and that tools which hand you one are "selling half the story". Module 12 Lesson 3 starts from the same scepticism.

## Where the guides stop and the course goes further

The pages read contain no statistical guidance on the questions below. This is a statement about those pages, not about everything he teaches, since paid courses were not read.

- **Meta Ads guide.** It gives a minimum event stack and explains custom conversions and server-side tracking. It gives no guidance on attribution windows, on sample size or duration for creative tests, on incrementality or holdouts, or on power and multiple comparisons. Modules 4, 5 and 9 address those directly.
- **GEO measurement guide.** It recommends three directional signals (appearing as a cited source across an occasion cluster over repeated checks, AI referral traffic in analytics, and conversions from that traffic) and says "Direction over time is the signal. Anything more precise than that is pretending." It gives no number of prompts, no number of repeats, no intervals and no comparison method. Module 12 supplies those, and its result sharpens rather than contradicts the advice: direction is a fair thing to track, but with 200 runs a real 5.7-point drop was flagged only 18 to 28% of the time, so "watching the trend" needs a stated sample size to mean anything.

## Gaps found in the course

Each is scored on the first pass's rubric (relevance, evidence, buildability, each out of 5).

| Candidate | Source cue | Score | Note |
|---|---|---|---|
| **Value-aware conversion signals** | The Meta guide says the platform treats a Rs 399 and a Rs 12,999 purchase as equal conversion events, so optimising on purchase count drifts toward the cheaper product. | 4 / 3 / 4 | A measurement-design topic for Module 3 and a simulation for Module 6: optimise on counts versus on value and compare contribution. Only the guide's claim is cited here; its mechanism was not tested. |
| **Creative fatigue detection** | Glossary: how to detect it "before your ROAS tanks". | 4 / 2 / 4 | A change-point problem. Module 11's `detect.py` is a starting point; the new part is separating fatigue from seasonality and audience mix. |
| **Funnel analysis and CRO** | A CRO video and the minimum event stack. | 4 / 2 / 4 | The course has tests and tracking but no module on diagnosing where in the funnel a business loses people. Natural follow-on from Module 3. |
| **Retention-channel economics** | Glossary entries on WhatsApp versus email and retention rate. | 4 / 2 / 3 | Channel-level incremental value of CRM touches needs holdouts (Module 5) applied to Module 8's customers. |
| **CM1 and CM2** | Glossary: contribution margin in two layers. | 3 / 3 / 5 | A small extension to Modules 1 and 2. |
| **Server-side tracking recovery** | The Meta guide says privacy changes cut pixel accuracy by 30 to 40% in many markets and that server-side tracking restores the signal. | 3 / 2 / 3 | Relates to Module 3's invisible-loss finding. The 30 to 40% figure is the guide's claim and was not verified; the 24% in Module 3 is a simulation parameter, not an estimate of the same thing. |
| Query fan-out as keyword research | GEO hub | 2 / 2 / 3 | Content strategy more than analytics. Out of scope. |
| Platform feature walkthroughs | Many titles | 1 / 1 / 1 | Dated within months, and the course's stance is to teach what does not date. |

## Changes made to the course in response

1. **Module 12, Lesson 3:** a section on personalisation. The guide's point that assistants tailor answers to the user means the sampling frame is prompts crossed with user contexts, not prompts alone, and that the simulation (prompts only) is optimistic about what a visibility figure represents.
2. **Module 3, Lesson 1:** a paragraph on value as part of the optimisation signal, credited to the guide, with the claim marked as the guide's.
3. **Backlog and syllabus:** the five candidates scoring 3 or above on relevance are recorded as possible extensions (not built).

## Limits of this pass

Titles stand in for content, the newsletter and paid material were not seen, view counts were not used (they say nothing about analytical quality), and the guides were summarised by an extraction tool. A third pass would need either transcripts or the members' material, and the second of those is not something this repository should copy from.
