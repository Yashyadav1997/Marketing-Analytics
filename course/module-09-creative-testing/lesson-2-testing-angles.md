# Lesson 2. Testing angles without fooling yourself

Suppose Lesson 1 has produced twelve candidate angles, each a message pitched at a situation, and you want to know which to scale. The obvious plan is to run each against a control, pick the one with the best result, and run with it. It is the plan most teams follow, and it is biased by construction.

## The setup

`creative_tests.py` simulates twelve angles against a shared control on a 2% conversion rate. The true effects, as relative lifts, are +12%, +8%, +5%, seven angles at exactly zero, then −5% and −10%. A programme is one round of tests; the code replays it 2,000 times with fresh noise at several sample sizes.

For scale: detecting an 8% lift on a 2% base reliably needs about 125,000 users per arm (Module 5). Most creative tests run on a fraction of that.

## The winner's curse

Each test has noise. Choosing the maximum of twelve noisy numbers selects, preferentially, the ones where the noise happened to be favourable. The selected angle's observed lift therefore overstates its true effect, and the overstatement is largest when the tests are smallest.

| Users per arm | Observed lift of the pick | True lift of the pick | Picked the best angle | Picked a helpful angle | Picked a null or harmful angle |
|---|---|---|---|---|---|
| 5,000 | 20.9% | 6.2% | 34.4% | 66.2% | 33.8% |
| 20,000 | 14.1% | 9.4% | 59.9% | 90.7% | 9.3% |
| 80,000 | 12.3% | 11.3% | 84.6% | 99.9% | 0.1% |

At 5,000 per arm the winner appears to lift conversion by about 21% and in truth lifts it by about 6%. A third of the time the "winner" does nothing or harms. Forecasting revenue from the observed 21% would miss by a factor of more than three. At 80,000 the curse nearly vanishes: the observed 12.3% is within a point of the true 11.3%, and the pick is helpful in effectively every programme. Sample size does not only reduce noise; it reduces the *selection bias that noise creates*.

## Confirmation: a good idea, partly repaired

A standard defence is to retest the winner on fresh data before shipping. It works, with a catch.

| Users per arm | Programmes that ship | Shipped, yet null or harmful | True lift of what shipped | Lift the confirmation test shows |
|---|---|---|---|---|
| 5,000 | 11.2% | 10.7% | 9.2% | 35.7% |
| 20,000 | 36.4% | 0.7% | 11.0% | 17.9% |
| 80,000 | 89.8% | 0.0% | 11.6% | 12.0% |

Confirmation does cut errors: at 20,000 per arm, shipped duds fall from 9.3% of programmes to 0.7% of shipped ones. But it also throws away most real winners when the test is small (only 11% of programmes ship at 5,000), and the confirmation figure for what *does* ship, 35.7%, is hugely inflated against the true 9.2%. That is the same curse arriving a second time: conditioning on the confirmation being significant is itself a selection on noise. The remedy fixes which angle you ship; it does not fix what you are told it is worth.

## Shrinkage, and why it over-corrects here

A statistician's answer to the winner's curse is to shrink each estimate toward the average of all the estimates, by an amount that depends on how noisy the tests are compared with how much the true effects really differ. The code does this with a normal prior, estimated from the data.

At 5,000 per arm it brings the selected angle's estimated lift down from 20.9% to 2.3%. That is below the true 6.2%. At 80,000 it gives 8.4% against a truth of 11.3%. The shrinkage has over-corrected, and the reason is instructive: it assumes true effects are drawn from a bell curve, whereas here most are exactly zero and a few are large. A sparse mixture is not a normal distribution, and a method that pulls everything toward a common centre treats a real winner as if it were an unusual draw from the same population as the nulls.

So shrinkage is the right idea with a mis-specified prior. Better priors (a mixture with a spike at zero), or a hierarchical model across many programmes, handle it, and a long-running testing programme is exactly the setting where enough data exists to learn the prior. The immediate lesson is simpler: **an adjusted number is not necessarily a correct number**, and the adjustment should itself be validated, as everything in this course should be.

## Practical rules

- **Compute the power before you test,** and if you cannot afford it, test fewer, bolder angles instead of many subtle ones. The winner's curse grows with the number of options and shrinks with sample size.
- **Name the primary comparison in advance.** Twelve angles with unplanned cuts by audience and placement is hundreds of comparisons.
- **Treat the winner's observed lift as an upper bound,** and plan on a fraction of it. At small sample sizes plan on well under half.
- **Confirm on fresh data** and read the confirmed number as inflated too, unless the test is well powered.
- **Keep a history.** Teams that log predicted and realised lifts learn their own typical shrinkage factor, which is the best prior of all (Module 10's decision log).

## Check your understanding

1. At 20,000 users per arm, why is the observed lift of the winner (14.1%) so much closer to the truth (9.4%) than at 5,000 (20.9% vs 6.2%)?
2. A team runs 40 angles instead of 12. Without running code, which way does the gap between observed and true lift of the winner move, and why? Then check with `TRUE_LIFT` extended with more nulls.
3. A creative test reports "+18% lift, p = 0.04" for the best of eight variants. List three questions you would ask before believing it.
