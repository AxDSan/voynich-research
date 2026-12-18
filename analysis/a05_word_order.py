"""A05 - how much information is in the ORDER of words?

Held-out (10-fold, by line) cross-entropy of
   unigram model   vs   interpolated absolute-discount bigram model   vs   skip-d models
on (i) the real word sequence, (ii) words shuffled within each line, (iii) within each page,
(iv) globally.  'gain(d)' = bits/word saved by conditioning on the word d positions back
(same line for d within line; sequences run across lines inside a paragraph).

A natural language shows gain(1) >> gain(2) > ... decaying to a topical plateau, and
within-line/sentence shuffling destroys most of gain(1).  The plateau is 'topic', the excess
at d=1 is 'syntax'.

Also: local self-similarity (Timm & Schinner): P(a word has an edit-distance-1 neighbour
among the previous K words) vs page-shuffled control.
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict

import numpy as np

import voynich as v
from a01_basic_stats import lev1

random.seed(11)
D = 0.75  # absolute discount


def _bucket(c: int) -> int:
    return 0 if c == 0 else min(int(math.log2(c)) + 1, 12)


def cv_gain(seqs: list[list[str]], d: int = 1, folds: int = 10) -> tuple[float, float]:
    """Return (unigram bits/word, skip-d bigram bits/word) on held-out sequences.

    Bigram = Jelinek-Mercer interpolation with the unigram; the weight depends on the context
    count bucket and is fitted by EM on a dev split (deleted interpolation), so the bigram model
    can never be systematically worse than the unigram -> gain ~ 0 for order-free text."""
    idx = list(range(len(seqs)))
    random.Random(0).shuffle(idx)
    hu = hb = n = 0.0
    for f in range(folds):
        test = [seqs[i] for i in idx if i % folds == f]
        rest = [seqs[i] for i in idx if i % folds != f]
        dev = rest[::10]
        train = [s for j, s in enumerate(rest) if j % 10]
        uni = Counter(w for s in train for w in s)
        N = sum(uni.values())
        V = len(uni)
        big = defaultdict(Counter)
        ctxn = Counter()
        for s in train:
            for a, b in zip(s, s[d:]):
                big[a][b] += 1
                ctxn[a] += 1
        n_unseen_types = max(1, len({w for s in test + dev for w in s} - set(uni)))

        def pu(w):
            c = uni.get(w, 0)
            if c:
                return (c - D) / N
            return D * V / N / n_unseen_types

        def events(data):
            for s in data:
                for i, w in enumerate(s):
                    p1 = pu(w)
                    if i >= d:
                        a = s[i - d]
                        cn = ctxn.get(a, 0)
                        pml = big[a].get(w, 0) / cn if cn else 0.0
                        yield _bucket(cn), pml, p1
                    else:
                        yield 0, 0.0, p1

        lam = [0.5] * 13
        lam[0] = 0.0
        dev_ev = list(events(dev))
        for _ in range(25):
            num = [0.0] * 13
            den = [0.0] * 13
            for b, pml, p1 in dev_ev:
                if b == 0:
                    continue
                x = lam[b] * pml
                num[b] += x / (x + (1 - lam[b]) * p1)
                den[b] += 1
            lam = [min(0.999, num[b] / den[b]) if den[b] else lam[b] for b in range(13)]
            lam[0] = 0.0
        for b, pml, p1 in events(test):
            hu -= math.log2(p1)
            hb -= math.log2(lam[b] * pml + (1 - lam[b]) * p1)
            n += 1
    return hu / n, hb / n


def shuffle_within(groups: list[list[list[str]]]) -> list[list[str]]:
    """groups: list of units (page or line), each a list of sequences; shuffle words inside unit
    but keep the sequence lengths."""
    out = []
    for g in groups:
        pool = [w for s in g for w in s]
        random.shuffle(pool)
        it = iter(pool)
        out += [[next(it) for _ in s] for s in g]
    return out


def neighbour_rate(seqs: list[list[str]], K: int = 20) -> tuple[float, float]:
    """P(some previous-K word is at edit distance 1), P(some previous-K word identical)."""
    near = same = n = 0
    for s in seqs:
        for i in range(1, len(s)):
            win = s[max(0, i - K):i]
            same += s[i] in win
            near += any(lev1(s[i], x) for x in win)
            n += 1
    return near / n, same / n


def analyse(name: str, pages: dict[str, list[list[str]]], out: dict) -> None:
    """pages: page -> list of paragraphs(sequences of words)."""
    seqs = [s for p in pages.values() for s in p]
    res = {}
    hu, hb = cv_gain(seqs, 1)
    res["H_unigram"] = hu
    res["gain"] = {d: (lambda r: r[0] - r[1])(cv_gain(seqs, d)) for d in (1, 2, 3, 4, 5, 8, 12)}
    # controls
    pg = shuffle_within([p for p in pages.values()])
    res["gain1_page_shuffled"] = (lambda r: r[0] - r[1])(cv_gain(pg, 1))
    pool = [w for s in seqs for w in s]
    random.shuffle(pool)
    it = iter(pool)
    gl = [[next(it) for _ in s] for s in seqs]
    res["gain1_global_shuffled"] = (lambda r: r[0] - r[1])(cv_gain(gl, 1))
    res["near20"], res["same20"] = neighbour_rate(seqs)
    res["near20_page_shuf"], res["same20_page_shuf"] = neighbour_rate(pg)
    res["near20_global_shuf"], res["same20_global_shuf"] = neighbour_rate(gl)
    res["n_tokens"] = len(pool)
    out[name] = res
    g = res["gain"]
    print(f"{name:30s} n={len(pool):6d} Hu={hu:6.2f} gain d1={g[1]:.3f} d2={g[2]:.3f} d3={g[3]:.3f} d5={g[5]:.3f} "
          f"d12={g[12]:.3f} | pageShuf d1={res['gain1_page_shuffled']:.3f} globShuf={res['gain1_global_shuffled']:.3f} "
          f"| near20={res['near20']:.3f} (pg {res['near20_page_shuf']:.3f}, gl {res['near20_global_shuf']:.3f}) "
          f"same20={res['same20']:.3f} (pg {res['same20_page_shuf']:.3f}, gl {res['same20_global_shuf']:.3f})")


def voynich_pages(loci, pred):
    pages = defaultdict(list)
    for para in v.paragraphs(loci):
        if not pred(para[0]):
            continue
        seq = [w for l in para for w in l.words if v.is_clean(w)]
        if len(seq) >= 5:
            pages[para[0].page].append(seq)
    return pages


def text_pages(words: list[str], template: dict[str, list[list[str]]]) -> dict[str, list[list[str]]]:
    it = iter(words)
    out = {}
    try:
        for pg, paras in template.items():
            out[pg] = [[next(it) for _ in s] for s in paras]
    except StopIteration:
        pass
    return out


def main():
    loci = v.paragraph_loci(v.load())
    out = {}
    tmpl = voynich_pages(loci, lambda l: True)
    analyse("VMS-all", tmpl, out)
    analyse("VMS-A (herbal+pharma, scribe1)", voynich_pages(loci, lambda l: l.lang == "A"), out)
    analyse("VMS-B", voynich_pages(loci, lambda l: l.lang == "B"), out)
    analyse("VMS-B-bio", voynich_pages(loci, lambda l: l.section == "bio"), out)
    analyse("VMS-B-stars", voynich_pages(loci, lambda l: l.section == "stars" and l.lang == "B"), out)
    analyse("VMS-A-herbal", voynich_pages(loci, lambda l: l.section == "herbal" and l.lang == "A"), out)
    for name, ws in v.reference_corpora(min_words=30000):
        analyse(name, text_pages(ws, tmpl), out)
    (v.OUT / "a05_word_order.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
