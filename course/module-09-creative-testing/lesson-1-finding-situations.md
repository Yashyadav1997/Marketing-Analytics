# Lesson 1. Finding situations in text

## The raw material

Who × Now needs a list of situations that make a product relevant, with a sense of how common each is. The richest free source is what customers already say. Reviews, search queries, support conversations and social comments contain phrases like "bought it for my sister's wedding" or "my skin goes dry every winter". Each phrase carries a situation, and the aggregate tells you which situations are worth writing ads for.

`reviews.py` builds a simulated corpus of 2,400 reviews drawn from six situations (gifting, pre-event, post-baby, seasonal, travel, work stress) plus a tenth of reviews with no situation at all. Each situation has a vocabulary of eight words; a review mentions one or two of them, plus product words and filler. A small share carries a word from a different situation, as real reviews do.

## Method 1: a lexicon

The analyst writes lists of words for each situation and counts hits. It is quick, transparent and easy to explain. The simulated analyst, like a real one, knows only some of the vocabulary: half of each list.

| Situation | True share | Tagged share | Precision | Recall |
|---|---|---|---|---|
| Gifting | 19.4% | 10.7% | 96.1% | 52.8% |
| Pre-event | 18.3% | 10.3% | 98.0% | 55.1% |
| Post-baby | 9.7% | 5.8% | 90.7% | 54.5% |
| Seasonal | 21.7% | 12.9% | 96.5% | 57.5% |
| Travel | 10.5% | 6.5% | 91.1% | 57.0% |
| Work stress | 10.8% | 6.5% | 94.9% | 57.5% |

Nearly half of all reviews (47%) are left untagged. What the tagger does tag, it tags correctly (precision 91 to 98%). It simply misses about 45% of situated reviews, because people say "luggage" or "burnout" or "chapped" and the lexicon never heard of them.

Two consequences:

**Absolute prevalence is understated.** The tagged shares are about 55% of the true ones. A report saying "6% of reviews mention travel" is a statement about what the lexicon recognises, and it is wrong as a statement about customers.

**Rankings are fine only if recall is similar across situations.** Here every lexicon covers four of eight words, so recall is roughly equal and the order survives. Change that. Suppose the analyst, familiar with seasonal skin, writes seven words for it and only two for gifting. The result:

| Situation | True share (rank) | Tagged share (rank) |
|---|---|---|
| Seasonal | 21.7% (1) | 19.8% (1) |
| Gifting | 19.4% (2) | 6.0% (5) |
| Pre-event | 18.3% (3) | 10.2% (2) |
| Work stress | 10.8% (4) | 6.4% (4) |
| Travel | 10.5% (5) | 6.7% (3) |
| Post-baby | 9.7% (6) | 5.9% (6) |

Gifting, the second most common situation, drops to fifth, and travel climbs from fifth to third. A team acting on this ranking would brief creative on the wrong situations, and the error would trace to how thoroughly one analyst happened to know each topic. Lexicon work is a measurement with an instrument whose sensitivity varies by category, and the sensitivity must be measured.

## Method 2: clustering

An alternative lets the data propose the groups. `reviews.py` converts each review to a TF-IDF vector (words weighted by how distinctive they are) and runs spherical k-means with six clusters. One run can look excellent: with the default settings the best of eight restarts reached 79% purity (the share of situated reviews sitting in the cluster dominated by their own situation) and surfaced words the lexicon lacked, such as *wife*, *wrapped*, *luggage*, *burnout*.

That run was lucky. Across 20 random starts the median purity was 0.34, and a median of only three of the six situations was recovered. Dropping words that appear in more than 20% of reviews (the filler and product words that every review uses) helps, but not enough:

| Situation words per review | Purity, median (min to max) | Situations recovered (median) |
|---|---|---|
| 1 to 2 (default) | 0.42 (0.29 to 0.56) | 4.0 of 6 |
| 3 to 4 | 0.87 (0.58 to 0.91) | 5.0 of 6 |

The second row reveals the mechanism. Each situation has eight interchangeable words; a review uses one or two of them. Two reviews about the same situation often share no words at all ("surprise for my wife" and "birthday present"), so a method that links documents through shared words has little to work with. When reviews use three or four situation words, they overlap and the clusters sharpen dramatically. The method is not bad; the *signal per document* is the limiting factor, and short text is exactly where it is scarce.

Clustering also struggled with the smallest situation (post-baby, under 10% of reviews): the best-of-eight solution on unfiltered text missed it at every cluster count I tried (6, 7, 8 and 10), though one run on filtered text did isolate it cleanly. In that same run the largest cluster, 1,503 of 2,400 reviews, was a mixed bag with words from several situations. A single clustering shown on a slide, with tidy labels, hides all of this.

## A workflow that respects both

1. **Cluster to discover**, many times, with different seeds and cluster counts. Keep only structure that reappears.
2. **Read** the top terms of each recurring cluster, and the reviews nearest each centre. A human decides what the situation is and which words belong to it.
3. **Build the lexicon from the discovered vocabulary** (not only from the analyst's prior), so coverage is deliberate.
4. **Measure the tagger** on a hand-labelled sample of a few hundred reviews, per situation, for precision and recall. Without that sample you cannot know what your counts mean.
5. **Report prevalence with the recall correction stated**, or report only rankings and only if recall is comparable across situations.

## What this cannot tell you

Reviews are written by people who bought, and by a self-selecting subset of them. Situations in reviews describe *use* more than *purchase*, and the moment someone decides to buy may differ from the moment they write. Language is evidence of a situation, not a measurement of how many potential customers are in it. Sizing the audience for a situation needs another source (search demand, survey, or first-party data), and testing whether leaning into a situation raises conversion needs an experiment, which is Lesson 2.

## Check your understanding

1. For the unequal-coverage table, what would you do if you had only two hours to make the ranking trustworthy?
2. Why does removing very common words improve clustering, and what might it remove that you would regret?
3. Design the hand-labelled validation sample: how many reviews, drawn how, and what would you report from it?
