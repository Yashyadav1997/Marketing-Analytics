# Module 9. Situations, messages and creative testing

## The idea behind it

A useful way to think about advertising copy comes from the creator whose public material seeded this course: most brands build ads for a *target audience*, but better ads speak to what that audience is going through *right now*. The audience profile tells you who to reach; the situation tells you what to say. Call it Who × Now. The ad is the message where the two overlap.

It is a sound idea and an awkward object for analytics, because situations are not columns in any database. They have to be found in language (reviews, searches, support tickets, comments), counted, turned into candidate angles, and tested. Each of those steps has its own way of producing a confident wrong answer, and this module is organised around them.

## Outcomes

1. Mine purchase situations from customer text with a lexicon and with clustering, and say what each can and cannot recover.
2. Recognise how recall differences distort prevalence and rankings.
3. Design an angle-testing programme that accounts for noise, multiplicity and the winner's curse.
4. Explain what a confirmation test does and does not repair.
5. Compare equal and adaptive allocation of a test budget, with its costs.

## Contents

| Part | File | Time |
|---|---|---|
| Lesson 1 | [Finding situations in text](lesson-1-finding-situations.md) | 75 min |
| Lesson 2 | [Testing angles without fooling yourself](lesson-2-testing-angles.md) | 75 min |
| Lesson 3 | [Allocation, stopping and what to ship](lesson-3-allocation-and-shipping.md) | 60 min |
| Exercises | [exercises.md](exercises.md) | 4 hours |
| Code | [code/](code/) | reference |

## Running it

Standard library only. It reuses Module 5's sample-size function, so the modules must sit side by side as in this repository.

```bash
cd course/module-09-creative-testing/code
python3 -m unittest -v      # 16 tests, a few seconds
python3 reviews.py          # situation mining: lexicon tagger and clustering (about 20 seconds)
python3 creative_tests.py   # angle-testing programme and allocation (about 45 seconds)
```

## About the data

Everything is simulated. The review corpus has 2,400 reviews drawn from six invented purchase situations with known prevalence, so every method can be scored against the truth. The testing programme has twelve invented creative angles on a 2% conversion rate; two help a lot, one a little, seven do nothing and two hurt. Effects and vocabularies are chosen to make mechanisms visible, not to resemble any real brand or category.

Real review text is messier, more varied and carries sentiment, sarcasm and spelling variation that this corpus has none of. The point of the module is to establish what goes wrong even in this clean setting.
