"""A08 - anatomy of the cross-word-boundary dependency in Voynichese.

1. MI(last glyph of word i ; first glyph of word i+d) for d = 1,2,3 (same line), with
   within-line shuffle baseline -> is the effect truly about adjacency?
2. the pair table: observed/expected ratios for the frequent (final, initial) pairs
3. is it a word-level or a glyph-level effect?  Predict P(next word starts with q | features of
   current word): compare 'last glyph' against 'whole word identity'
4. generalised: MI between coarse word classes (prefix class x suffix class) of adjacent words
5. same in Currier A and B, and per scribe
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict

import numpy as np

import voynich as v

random.seed(2)


def mi_counts(ab: Counter) -> float:
    n = sum(ab.values())
    a, b = Counter(), Counter()
    for (x, y), c in ab.items():
        a[x] += c
        b[y] += c
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def mi_corrected(pairs):
    """MI minus the mean MI of 20 independent shuffles of the second member (finite-sample bias)."""
    ab = Counter(pairs)
    raw = mi_counts(ab)
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    bias = []
    for _ in range(20):
        random.shuffle(ys)
        bias.append(mi_counts(Counter(zip(xs, ys))))
    return raw - float(np.mean(bias)), raw


def lines_of(loci, pred=lambda l: True, scheme="cuva"):
    out = []
    for l in loci:
        if l.ltype in ("P0", "P1") and pred(l):
            ws = [v.recode(w, scheme) for w in l.words if v.is_clean(w)]
            if len(ws) >= 3:
                out.append(ws)
    return out


def prefix_class(w: str) -> str:
    w = v.decode(w)
    for p in ("qo", "ch", "sh", "ok", "ot", "ol", "da", "o", "d", "y", "s", "l", "k", "t", "a", "c", "p", "r"):
        if w.startswith(p):
            return p
    return "?"


def suffix_class(w: str) -> str:
    w = v.decode(w)
    for s in ("aiin", "ain", "edy", "eedy", "dy", "ey", "y", "ol", "al", "or", "ar", "am", "l", "r", "s", "o", "d", "m", "n"):
        if w.endswith(s):
            return s
    return "?"


def main():
    loci = v.paragraph_loci(v.load())
    out = {}
    subsets = {
        "all": lambda l: True, "A": lambda l: l.lang == "A", "B": lambda l: l.lang == "B",
        "herbalA-s1": lambda l: l.section == "herbal" and l.hand == "1",
        "herbalB-s2": lambda l: l.section == "herbal" and l.hand == "2",
        "bio-s2": lambda l: l.section == "bio", "stars-s3": lambda l: l.section == "stars" and l.hand == "3",
        "pharma-s1": lambda l: l.section == "pharma",
    }
    for name, pred in subsets.items():
        L = lines_of(loci, pred)
        res = {}
        for d in (1, 2, 3):
            # exclude line-initial and line-final words to remove positional confounds
            pairs = [(ln[i][-1], ln[i + d][0]) for ln in L for i in range(1, len(ln) - d - 1)]
            res[f"mi_d{d}"] = mi_corrected(pairs)[0] if len(pairs) > 500 else None
        pc = [(suffix_class(ln[i]), prefix_class(ln[i + 1])) for ln in L for i in range(1, len(ln) - 2)]
        res["mi_class_d1"] = mi_corrected(pc)[0]
        pc2 = [(suffix_class(ln[i]), prefix_class(ln[i + 2])) for ln in L for i in range(1, len(ln) - 3)]
        res["mi_class_d2"] = mi_corrected(pc2)[0]
        # reverse direction of information: first glyph of word i vs last glyph of word i+1
        pr = [(ln[i][0], ln[i + 1][-1]) for ln in L for i in range(1, len(ln) - 2)]
        res["mi_first_to_nextlast"] = mi_corrected(pr)[0]
        res["n_pairs"] = len(pc)
        out[name] = res
        print(name, json.dumps({k: (round(x, 4) if isinstance(x, float) else x) for k, x in res.items()}))

    # pair table for all / B
    for name in ("A", "B"):
        L = lines_of(loci, subsets[name])
        pairs = Counter((ln[i][-1], ln[i + 1][0]) for ln in L for i in range(1, len(ln) - 2))
        n = sum(pairs.values())
        a, b = Counter(), Counter()
        for (x, y), c in pairs.items():
            a[x] += c
            b[y] += c
        fins = [g for g, _ in a.most_common(8)]
        inis = [g for g, _ in b.most_common(11)]
        print(f"\n[{name}] observed/expected for (word-final glyph -> next word-initial glyph), n={n}")
        print("        " + "".join(f"{v.decode(g):>7s}" for g in inis))
        for f in fins:
            print(f"  {v.decode(f):5s} " + "".join(f"{pairs[(f, i)] * n / (a[f] * b[i]):7.2f}" for i in inis) + f"   (n={a[f]})")
        # contributions to MI
        contrib = sorted(((c / n * math.log2(c * n / (a[x] * b[y])), x, y, c) for (x, y), c in pairs.items()), reverse=True)
        print("  top MI contributions:", " ".join(f"{v.decode(x)}|{v.decode(y)}:{m:+.4f}(n={c})" for m, x, y, c in contrib[:10]))
        print("  most negative:", " ".join(f"{v.decode(x)}|{v.decode(y)}:{m:+.4f}(n={c})" for m, x, y, c in contrib[-8:]))

    # 3. word-level vs glyph-level: P(next starts with q) by current word, among words ending in y (B)
    L = lines_of(loci, subsets["B"], scheme="eva")
    nxt = defaultdict(lambda: [0, 0])
    for ln in L:
        for i in range(1, len(ln) - 2):
            nxt[ln[i]][0] += ln[i + 1].startswith("q")
            nxt[ln[i]][1] += 1
    tot_q = sum(x[0] for x in nxt.values()) / sum(x[1] for x in nxt.values())
    print(f"\n[B] baseline P(next word starts with q) = {tot_q:.3f}")
    rows = sorted(((n, w, q / n) for w, (q, n) in nxt.items() if n >= 60), reverse=True)
    print("  by current word (n>=60):", " ".join(f"{w}:{p:.2f}" for n, w, p in rows))
    by_end = defaultdict(lambda: [0, 0])
    for w, (q, n) in nxt.items():
        by_end[suffix_class(w)][0] += q
        by_end[suffix_class(w)][1] += n
    print("  by suffix class:", " ".join(f"{s}:{q/n:.2f}(n={n})" for s, (q, n) in sorted(by_end.items(), key=lambda kv: -kv[1][1]) if n >= 80))
    (v.OUT / "a08_boundary.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
