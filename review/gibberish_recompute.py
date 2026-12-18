import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Independent re-computation of a15 gibberish edge MI (copied estimators; no import of a15 main).
Part 1: exact replay of the script's RNG sequence -> must reproduce analysis/out/a15_gibberish_edge.json.
Part 2: per-writer MI and pooled-vs-per-writer decomposition.
Part 3: position-preserving null (first/last word of each line fixed, interior shuffled).
"""
import json, math, random, sys, unicodedata
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(_ROOT + "")
GDIR = ROOT / "data/controls/gibberish_gb2022"
VOW = set("aeiouy")


def norm_word(w):
    w = unicodedata.normalize("NFD", w.lower())
    return "".join(c for c in w if c.isalpha() and unicodedata.category(c) != "Mn")


def read_lines(text):
    out = []
    for ln in text.splitlines():
        ws = [norm_word(w) for w in ln.split()]
        ws = [w for w in ws if w]
        if len(ws) >= 3:
            out.append(ws)
    return out


def lev1(a, b):
    if a == b:
        return False
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(x != y for x, y in zip(a, b)) == 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = 0
    while i < la and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def H(c):
    n = sum(c.values())
    return -sum(x / n * math.log2(x / n) for x in c.values() if x)


def mi_counts(ab):
    n = sum(ab.values())
    a, b = Counter(), Counter()
    for (x, y), c in ab.items():
        a[x] += c
        b[y] += c
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def doc_counts(lines, vowel):
    pairs = Counter(); cv = Counter(); near = rep = n = 0
    for ln in lines:
        for a, b in zip(ln, ln[1:]):
            pairs[(a[-1], b[0])] += 1
            cv[(vowel(a[-1]), vowel(b[0]))] += 1
            rep += a == b
            near += lev1(a, b)
            n += 1
    return pairs, cv, near, rep, n


def measure_from(per_doc):
    pairs = Counter(); cv = Counter(); near = rep = n = 0
    for p, c, nr, rp, k in per_doc:
        pairs.update(p); cv.update(c); near += nr; rep += rp; n += k
    f = lambda x: cv[(x, True)] / max(1, cv[(x, True)] + cv[(x, False)])
    return mi_counts(pairs), f(False) - f(True), near / n, rep / n, n


def stats(docs, nshuf=200, vowel=lambda c: c in VOW):
    """Replica of a15.stats with identical RNG consumption order."""
    m, d, nr, rp, n = measure_from([doc_counts(l, vowel) for l in docs])
    sh = []
    for _ in range(nshuf):
        dd = [[random.sample(ln, len(ln)) for ln in lines] for lines in docs]
        sh.append(measure_from([doc_counts(l, vowel) for l in dd])[:4])
    sh = np.array(sh)
    return dict(n_pairs=n, edge_mi=m, edge_mi_shuf=float(sh[:, 0].mean()), edge_mi_excess=m - float(sh[:, 0].mean()),
                edge_mi_z=(m - sh[:, 0].mean()) / sh[:, 0].std(), cv_diff=d, cv_diff_shuf=float(sh[:, 1].mean()))


def load_docs():
    docs = {p.stem: read_lines(p.read_text(encoding="utf-8")) for p in sorted(GDIR.glob("*.txt"))}
    return {k: d for k, d in docs.items() if sum(len(l) for l in d) >= 60}


if __name__ == "__main__":
    random.seed(21)
    docs = load_docs()
    print(f"docs kept: {len(docs)}  words: {sum(len(l) for d in docs.values() for l in d)}  lines: {sum(len(d) for d in docs.values())}")
    print("per-doc words:", {k: sum(len(l) for l in d) for k, d in docs.items()})
    pooled = stats(list(docs.values()))
    print("REPLAY pooled:", json.dumps(pooled))
    signs_cv = signs_mi = used = 0
    per60 = {}
    for k, d in docs.items():
        if sum(len(l) - 1 for l in d) < 80:
            continue
        r = stats([d], nshuf=60)
        used += 1; signs_cv += r["cv_diff"] > r["cv_diff_shuf"]; signs_mi += r["edge_mi_excess"] > 0
        per60[k] = round(r["edge_mi_excess"], 4)
    print(f"REPLAY per-writer n={used} cv_pos={signs_cv} mi_pos={signs_mi}")
    print("REPLAY per-writer excess (nshuf=60):", per60)
