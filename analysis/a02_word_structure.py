"""A02 - word-internal structure of Voynichese.

1. positional profile of each glyph unit (initial / medial / final / alone)
2. data-driven slot grammar: greedy search for a linear order of glyph units such that a word's
   glyphs appear in strictly increasing slot order; report token/type coverage
3. first-order Markov word model: per-word and per-glyph information, generative capacity
4. same analyses on comparison languages (if corpora present) for calibration
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict

import numpy as np

import voynich as v

random.seed(1)


def positional(words, top=30):
    pos = defaultdict(lambda: [0, 0, 0, 0])  # initial, medial, final, alone
    for w in words:
        if len(w) == 1:
            pos[w][3] += 1
            continue
        pos[w[0]][0] += 1
        pos[w[-1]][2] += 1
        for c in w[1:-1]:
            pos[c][1] += 1
    rows = sorted(pos.items(), key=lambda kv: -sum(kv[1]))[:top]
    return rows


def order_violation_rate(words, order):
    """Share of tokens whose glyphs are NOT in strictly increasing rank under `order`."""
    rank = {g: i for i, g in enumerate(order)}
    bad = 0
    for w in words:
        r = [rank[c] for c in w]
        if any(b <= a for a, b in zip(r, r[1:])):
            bad += 1
    return bad / len(words)


def best_linear_order(words, iters=6000):
    """Local search for a glyph ordering minimising violations (each glyph has ONE slot)."""
    freq = Counter(words)
    types = list(freq)
    wts = np.array([freq[t] for t in types], dtype=float)
    alphabet = sorted(set("".join(types)))
    # init: average relative position
    avgpos = defaultdict(list)
    for t in types:
        for i, c in enumerate(t):
            avgpos[c].append((i + 0.5) / len(t))
    order = sorted(alphabet, key=lambda c: np.mean(avgpos[c]))

    def cost(order):
        rank = {g: i for i, g in enumerate(order)}
        bad = 0.0
        for t, wgt in zip(types, wts):
            prev = -1
            for c in t:
                r = rank[c]
                if r <= prev:
                    bad += wgt
                    break
                prev = r
        return bad / wts.sum()

    cur = cost(order)
    for _ in range(iters):
        i, j = random.sample(range(len(order)), 2)
        o2 = order[:]
        g = o2.pop(i)
        o2.insert(j, g)
        c2 = cost(o2)
        if c2 <= cur:
            order, cur = o2, c2
    return order, cur


def markov_word_model(words):
    """First-order glyph Markov chain with ^ and $; returns bits/word (cross-entropy on the
    same data = empirical conditional entropy) and bits/glyph."""
    big, uni = Counter(), Counter()
    n = 0
    for w in words:
        s = "^" + w + "$"
        for a, b in zip(s, s[1:]):
            big[a + b] += 1
            uni[a] += 1
        n += 1
    H = 0.0
    for ab, c in big.items():
        H -= c * math.log2(c / uni[ab[0]])
    nglyph = sum(len(w) for w in words)
    return H / n, H / nglyph


def type_coverage_by_generation(words, k=200000):
    """How 'closed' is the lexicon? Train Markov chain on half the types, test what share of
    held-out types have probability above the median probability of training types
    (productivity of the word grammar)."""
    freq = Counter(words)
    types = list(freq)
    random.shuffle(types)
    half = len(types) // 2
    train, test = types[:half], types[half:]
    big, uni = Counter(), Counter()
    for w in train:
        s = "^" + w + "$"
        for a, b in zip(s, s[1:]):
            big[a + b] += 1
            uni[a] += 1
    V = len(uni) + 1

    def lp(w):
        s = "^" + w + "$"
        return sum(math.log2((big[a + b] + 0.01) / (uni[a] + 0.01 * V)) for a, b in zip(s, s[1:])) / (len(s) - 1)

    tr = np.array([lp(w) for w in train])
    te = np.array([lp(w) for w in test])
    return float(np.mean(te >= np.percentile(tr, 10))), float(tr.mean()), float(te.mean())


def analyse(name, words, verbose=False):
    res = {}
    order, viol = best_linear_order(words)
    res["slot_order"] = "".join(order) if all(len(g) == 1 for g in order) else order
    res["slot_violation_tokens"] = viol
    bw, bg = markov_word_model(words)
    res["markov_bits_per_word"] = bw
    res["markov_bits_per_glyph"] = bg
    cov, trm, tem = type_coverage_by_generation(words)
    res["heldout_types_within_train_p10"] = cov
    res["markov_logp_train"] = trm
    res["markov_logp_test"] = tem
    # share of tokens containing a repeated glyph
    res["tokens_with_repeated_glyph"] = sum(len(set(w)) < len(w) for w in words) / len(words)
    return res


def main():
    loci = v.paragraph_loci(v.load())
    out = {}
    for scheme in ("eva", "cuva"):
        ws = [v.recode(w, scheme) for w in v.words_of(loci)]
        print(f"\n### Voynich [{scheme}] positional profile (initial, medial, final, alone)")
        for g, (a, b, c, d) in positional(ws):
            tot = a + b + c + d
            print(f"  {v.decode(g):5s} n={tot:6d}  init={a/tot:5.2f} med={b/tot:5.2f} fin={c/tot:5.2f} alone={d/tot:5.2f}")
        for lang in ("all", "A", "B"):
            w2 = [v.recode(w, scheme) for l in loci if lang in ("all", l.lang) for w in l.words if v.is_clean(w)]
            r = analyse(f"VMS-{scheme}-{lang}", w2)
            r["slot_order_decoded"] = " ".join(v.decode(c) for c in r["slot_order"])
            out[f"VMS-{scheme}-{lang}"] = r
            print(f"VMS-{scheme}-{lang}", json.dumps(r))
    for name, ws in v.reference_corpora(min_words=20000):
        out[name] = analyse(name, ws[:38000])
        print(name, json.dumps(out[name], ensure_ascii=False))
    (v.OUT / "a02_word_structure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    # top words, prefixes, suffixes for the record
    ws = v.words_of(loci)
    fr = Counter(ws)
    print("\nTop 80 words:", " ".join(f"{w}:{c}" for w, c in fr.most_common(80)))
    for k in (1, 2, 3):
        print(f"word-initial {k}-grams:", " ".join(f"{g}:{c}" for g, c in Counter(w[:k] for w in ws if len(w) >= k).most_common(25)))
        print(f"word-final   {k}-grams:", " ".join(f"{g}:{c}" for g, c in Counter(w[-k:] for w in ws if len(w) >= k).most_common(25)))


if __name__ == "__main__":
    sys.exit(main())
