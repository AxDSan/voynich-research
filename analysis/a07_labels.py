"""A07 - labels: are they 'names'?  How do they relate to running text?

1. inventory of labels by type; length, first-glyph profile vs. paragraph words
2. share of label types that occur in paragraph text anywhere / on the same page /
   in the same section, against a frequency-matched random baseline
3. label reuse across pages (same label, different drawing)
4. label-word structure: are labels drawn from the same word 'grammar' (Markov model trained
   on paragraph words; perplexity of labels vs. held-out paragraph words)
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict

import numpy as np

import voynich as v

random.seed(5)

LTYPES = {"Lz": "zodiac nymph/star", "Ls": "star", "Lf": "pharma herb fragment", "Lc": "pharma container",
          "Ln": "bio nymph", "Lt": "bio tube/tub", "La": "astro/cosmo", "L0": "other", "Lp": "herbal plant"}


def markov(words):
    big, uni = Counter(), Counter()
    for w in words:
        s = "^" + w + "$"
        for a, b in zip(s, s[1:]):
            big[a + b] += 1
            uni[a] += 1
    V = len(uni) + 1

    def bits(w):
        s = "^" + w + "$"
        return -sum(math.log2((big[a + b] + 0.05) / (uni[a] + 0.05 * V)) for a, b in zip(s, s[1:])) / (len(s) - 1)
    return bits


def main():
    loci = v.load()
    P = v.paragraph_loci(loci)
    L = v.label_loci(loci)
    par_words = v.words_of(P)
    par_freq = Counter(par_words)
    page_par = defaultdict(Counter)
    sec_par = defaultdict(Counter)
    for l in P:
        for w in l.words:
            if v.is_clean(w):
                page_par[l.page][w] += 1
                sec_par[l.section][w] += 1

    # 1. inventory
    by_type = defaultdict(list)
    for l in L:
        ws = [w for w in l.words if v.is_clean(w)]
        if ws:
            by_type[l.ltype].append((l.page, l.section, ws))
    out = {}
    print("type  n_labels  single-word%  mean_len  types  first-glyph top5")
    all_label_words = []
    for t, items in sorted(by_type.items(), key=lambda kv: -len(kv[1])):
        words = [w for _, _, ws in items for w in ws]
        all_label_words += words
        single = np.mean([len(ws) == 1 for _, _, ws in items])
        fg = Counter(w[0] for w in words)
        print(f"{t} {LTYPES.get(t, ''):22s} {len(items):5d} {100*single:6.1f} {np.mean([len(w) for w in words]):6.2f} "
              f"{len(set(words)):5d}  " + " ".join(f"{g}:{c/len(words):.2f}" for g, c in fg.most_common(5)))
        out[t] = dict(n=len(items), single=float(single), types=len(set(words)))
    pf = Counter(w[0] for w in par_words)
    print("paragraph words first-glyph:", " ".join(f"{g}:{c/len(par_words):.2f}" for g, c in pf.most_common(8)),
          f" mean_len={np.mean([len(w) for w in par_words]):.2f}")
    lw = Counter(all_label_words)
    print(f"label tokens {len(all_label_words)}, types {len(lw)}; most common:",
          " ".join(f"{w}:{c}" for w, c in lw.most_common(40)))

    # 2. overlap with paragraph text (single-word labels of length >= 4, to avoid trivial hits)
    singles = [(pg, sec, ws[0], t) for t, items in by_type.items() for pg, sec, ws in items
               if len(ws) == 1 and len(ws[0]) >= 4]
    ptypes = list(par_freq)
    # baseline pool: paragraph hapax-ish types matched by length
    by_len = defaultdict(list)
    for w in ptypes:
        by_len[len(w)].append(w)
    n_any = sum(par_freq[w] > 0 for _, _, w, _ in singles)
    n_page = sum(page_par[pg][w] > 0 for pg, _, w, _ in singles)
    n_sec = sum(sec_par[sec][w] > 0 for _, sec, w, _ in singles)
    print(f"\nsingle-word labels (len>=4): {len(singles)}")
    print(f"  occur anywhere in paragraph text: {n_any} ({100*n_any/len(singles):.1f}%)")
    print(f"  occur in paragraph text of SAME page: {n_page} ({100*n_page/len(singles):.1f}%)")
    print(f"  occur in paragraph text of same section: {n_sec} ({100*n_sec/len(singles):.1f}%)")
    # null: for each label that occurs somewhere in paragraph text with total frequency f,
    # probability to be on this page if its f tokens were scattered proportionally to page sizes
    page_sizes = {pg: sum(c.values()) for pg, c in page_par.items()}
    tot = sum(page_sizes.values())
    exp_page = 0.0
    for pg, _, w, _ in singles:
        f = par_freq[w]
        if f and pg in page_sizes:
            exp_page += 1 - (1 - page_sizes[pg] / tot) ** f
    print(f"  expected same-page hits if occurrences were scattered uniformly: {exp_page:.1f}")
    # same test restricted to within-section scattering (controls for section vocabulary)
    sec_sizes = defaultdict(int)
    for l in P:
        sec_sizes[l.section] += sum(1 for w in l.words if v.is_clean(w))
    exp_sec = 0.0
    for pg, sec, w, _ in singles:
        f = sec_par[sec][w]
        if f and pg in page_sizes:
            exp_sec += 1 - (1 - page_sizes[pg] / sec_sizes[sec]) ** f
    print(f"  expected same-page hits if scattered uniformly WITHIN own section: {exp_sec:.1f}")
    out["same_page_hits"] = n_page
    out["same_page_expected_global"] = exp_page
    out["same_page_expected_within_section"] = exp_sec
    for t in sorted(by_type):
        s_t = [(pg, sec, w) for pg, sec, w, tt in singles if tt == t]
        if len(s_t) < 15:
            continue
        hit = sum(page_par[pg][w] > 0 for pg, _, w in s_t)
        e = sum(1 - (1 - page_sizes[pg] / sec_sizes[sec]) ** sec_par[sec][w] for pg, sec, w in s_t
                if pg in page_sizes and sec_par[sec][w])
        anyw = sum(par_freq[w] > 0 for _, _, w in s_t)
        print(f"    {t}: n={len(s_t)} in-text-anywhere={anyw} same-page={hit} expected(within-section)={e:.1f}")

    # 3. reuse of labels across pages
    label_pages = defaultdict(set)
    for pg, _, w, t in singles:
        label_pages[w].add((pg, t))
    multi = {w: p for w, p in label_pages.items() if len({x[0] for x in p}) > 1}
    print(f"\nlabels (len>=4) used on more than one page: {len(multi)}")
    for w, p in sorted(multi.items(), key=lambda kv: -len(kv[1]))[:40]:
        print("  ", w, sorted(p), "par_freq=", par_freq[w])

    # 4. word-grammar fit
    train = par_words[::2]
    test = par_words[1::2]
    bits = markov(train)
    tr_types = set(train)
    held = [w for w in set(test) if w not in tr_types]
    lab_new = [w for w in set(all_label_words) if w not in par_freq]
    lab_old = [w for w in set(all_label_words) if w in par_freq]
    print(f"\nMarkov bits/glyph: unseen paragraph types {np.mean([bits(w) for w in held]):.3f} "
          f"(n={len(held)}); label types absent from text {np.mean([bits(w) for w in lab_new]):.3f} (n={len(lab_new)}); "
          f"label types present in text {np.mean([bits(w) for w in lab_old]):.3f} (n={len(lab_old)}); "
          f"seen paragraph types {np.mean([bits(w) for w in tr_types]):.3f}")
    (v.OUT / "a07_labels.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
