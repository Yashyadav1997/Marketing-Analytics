"""Mining purchase situations from customer text: a lexicon tagger and unsupervised clustering,
both scored against a simulated review corpus whose true situations are known.

Reviews are simulated: each has at most one true situation (or none), expressed with words from that
situation's vocabulary, plus product and filler words, with occasional cross-talk from another
situation. The tagger knows only half of each vocabulary, which is what a hand-built lexicon is like.

    python reviews.py
"""

from __future__ import annotations

import math
import random
from collections import Counter

SEED = 9_2026
N_REVIEWS = 2400

# situation -> (prevalence, vocabulary). The lexicon the analyst writes is the FIRST HALF of each list.
SITUATIONS = {
    "gifting":      (0.20, ["birthday", "gift", "anniversary", "present", "wrapped", "surprise", "sister", "wife"]),
    "pre_event":    (0.17, ["wedding", "party", "function", "festival", "event", "photoshoot", "reception", "engagement"]),
    "post_baby":    (0.09, ["pregnancy", "postpartum", "baby", "delivery", "nursing", "newborn", "hormonal", "stretch"]),
    "seasonal":     (0.22, ["winter", "dry", "monsoon", "humid", "summer", "chapped", "sweaty", "season"]),
    "travel":       (0.11, ["flight", "travel", "trip", "hotel", "airport", "luggage", "journey", "vacation"]),
    "work_stress":  (0.11, ["office", "deadline", "stress", "shifts", "overtime", "commute", "meetings", "burnout"]),
}
NO_SITUATION = 0.10   # share of reviews with no situation at all
PRODUCT = ["serum", "cream", "skin", "texture", "bottle", "smell", "absorbs", "glow", "packaging", "price", "delivery_time", "recommend"]
FILLER = ["really", "very", "good", "nice", "love", "using", "since", "bought", "works", "great", "quality", "ordered", "daily", "feel", "week"]
CROSSTALK = 0.12


def lexicon():
    return {s: set(words[: len(words) // 2]) for s, (_, words) in SITUATIONS.items()}


def simulate(n: int = N_REVIEWS, seed: int = SEED, words_per_review=(1, 1, 2)):
    rng = random.Random(seed)
    names = list(SITUATIONS)
    weights = [SITUATIONS[s][0] for s in names]
    reviews = []
    for _ in range(n):
        if rng.random() < NO_SITUATION:
            truth, words = "none", []
        else:
            truth = rng.choices(names, weights)[0]
            vocab = SITUATIONS[truth][1]
            words = rng.sample(vocab, rng.choice(list(words_per_review)))
            if rng.random() < CROSSTALK:
                other = rng.choice([s for s in names if s != truth])
                words.append(rng.choice(SITUATIONS[other][1]))
        text = words + rng.sample(PRODUCT, rng.randint(2, 4)) + [rng.choice(FILLER) for _ in range(rng.randint(3, 6))]
        rng.shuffle(text)
        reviews.append((truth, text))
    return reviews


def tag(text, lex):
    """Situation with most lexicon hits; ties and no hits give 'untagged'."""
    hits = {s: sum(w in lex[s] for w in text) for s in lex}
    best = max(hits.values())
    if best == 0:
        return "untagged"
    top = [s for s, h in hits.items() if h == best]
    return top[0] if len(top) == 1 else "untagged"


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def evaluate_tagger(reviews):
    lex = lexicon()
    pred = [tag(t, lex) for _, t in reviews]
    out = {}
    for s in SITUATIONS:
        tp = sum(1 for (tr, _), p in zip(reviews, pred) if tr == s and p == s)
        fp = sum(1 for (tr, _), p in zip(reviews, pred) if tr != s and p == s)
        fn = sum(1 for (tr, _), p in zip(reviews, pred) if tr == s and p != s)
        out[s] = dict(precision=tp / (tp + fp) if tp + fp else float("nan"),
                      recall=tp / (tp + fn) if tp + fn else float("nan"),
                      true_share=sum(1 for tr, _ in reviews if tr == s) / len(reviews),
                      tagged_share=sum(1 for p in pred if p == s) / len(reviews),
                      tagged_n=sum(1 for p in pred if p == s))
    return out, pred


# ---------------------------------------------------------------- unsupervised: TF-IDF + k-means

def tfidf(reviews, min_df: int = 8, max_df_frac: float = 1.0):
    """TF-IDF vectors. `max_df_frac` drops words that appear in more than that share of documents
    (filler and product words that every review uses and that carry no situation signal)."""
    docs = [t for _, t in reviews]
    df = Counter(w for d in docs for w in set(d))
    vocab = sorted(w for w, c in df.items() if c >= min_df and c <= max_df_frac * len(docs))
    idf = {w: math.log(len(docs) / df[w]) for w in vocab}
    vecs = []
    for d in docs:
        tf = Counter(w for w in d if w in idf)
        v = {w: c * idf[w] for w, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({w: x / norm for w, x in v.items()})
    return vecs, vocab


def _dot(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(w, 0.0) for w, x in a.items())


def kmeans(vecs, k, seed=0, iters=30):
    """Spherical k-means with k-means++ style seeding. Returns (assignments, centroids, total similarity)."""
    rng = random.Random(seed)
    cent = [vecs[rng.randrange(len(vecs))]]
    while len(cent) < k:
        d = [min(1 - _dot(v, c) for c in cent) ** 2 for v in vecs]
        cent.append(vecs[rng.choices(range(len(vecs)), d)[0]])
    assign = [0] * len(vecs)
    for _ in range(iters):
        assign = [max(range(k), key=lambda j: _dot(v, cent[j])) for v in vecs]
        new = []
        for j in range(k):
            acc = Counter()
            members = [vecs[i] for i, a in enumerate(assign) if a == j]
            for m in members:
                for w, x in m.items():
                    acc[w] += x
            norm = math.sqrt(sum(x * x for x in acc.values())) or 1.0
            new.append({w: x / norm for w, x in acc.items()} if members else cent[j])
        cent = new
    total = sum(_dot(v, cent[a]) for v, a in zip(vecs, assign))
    return assign, cent, total


def cluster_reviews(reviews, k=6, restarts=8, max_df_frac: float = 1.0):
    vecs, _ = tfidf(reviews, max_df_frac=max_df_frac)
    best = max((kmeans(vecs, k, seed=s) for s in range(restarts)), key=lambda r: r[2])
    return best


def purity(reviews, assign):
    """Share of situated reviews that sit in the cluster dominated by their own situation."""
    by = {}
    for (tr, _), a in zip(reviews, assign):
        if tr != "none":
            by.setdefault(a, Counter())[tr] += 1
    return sum(c.most_common(1)[0][1] for c in by.values()) / sum(sum(c.values()) for c in by.values())


def top_terms(cent, n=6):
    return [[w for w, _ in sorted(c.items(), key=lambda kv: -kv[1])[:n]] for c in cent]


def stability(reviews, k=6, seeds=range(20), max_df_frac: float = 1.0):
    """Purity and number of situations recovered for each random start (not just the best one)."""
    vecs, _ = tfidf(reviews, max_df_frac=max_df_frac)
    out = []
    for sd in seeds:
        assign, _, _ = kmeans(vecs, k, seed=sd)
        groups = [Counter(tr for (tr, _), a in zip(reviews, assign) if a == j) for j in range(k)]
        dom = {g.most_common(1)[0][0] for g in groups if g}      # empty clusters contribute nothing
        out.append((purity(reviews, assign), sum(1 for s in SITUATIONS if s in dom)))
    return out


def main():
    import statistics as st
    reviews = simulate()
    res, pred = evaluate_tagger(reviews)
    print(f"{len(reviews)} simulated reviews; {sum(1 for p in pred if p == 'untagged') / len(reviews):.0%} left untagged\n")
    print(f"{'situation':12s} {'true share':>10s} {'tagged share':>13s} {'95% interval':>16s} {'precision':>10s} {'recall':>8s}")
    for s, r in res.items():
        lo, hi = wilson(r["tagged_n"], len(reviews))
        print(f"{s:12s} {r['true_share']:10.1%} {r['tagged_share']:13.1%} {lo:7.1%} to {hi:5.1%} {r['precision']:10.1%} {r['recall']:8.1%}")

    print("\nUnsupervised clustering, k=6, 20 random starts each (words appearing in over 20% of reviews dropped)")
    print(f"{'situation words per review':28s} {'purity median (min-max)':>26s} {'situations recovered (median)':>32s}")
    for label, w in (("1 to 2 (default)", (1, 1, 2)), ("3 to 4", (3, 4))):
        rv = simulate(words_per_review=w)
        out = stability(rv, k=6, max_df_frac=0.2)
        p = [x[0] for x in out]
        q = [x[1] for x in out]
        print(f"{label:28s} {st.median(p):12.2f} ({min(p):.2f}-{max(p):.2f}) {st.median(q):24.1f} of 6")
    assign, cent, _ = cluster_reviews(reviews, max_df_frac=0.2)
    print("\nTop terms in one run's clusters (default corpus); several are words the hand-built lexicon lacked:")
    for j, terms in enumerate(top_terms(cent)):
        members = Counter(tr for (tr, _), a in zip(reviews, assign) if a == j)
        if members:
            print(f"  cluster {j}: size {sum(members.values()):4d}, dominant {members.most_common(1)[0][0]:12s} {', '.join(terms)}")


if __name__ == "__main__":
    main()

