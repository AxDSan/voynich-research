"""A03 - line/paragraph positional effects ("line as a functional unit").

For running paragraph text (P0/P1 loci) measure how glyph statistics depend on where in the
line / paragraph a word sits, and calibrate against (a) the same Voynich words shuffled within
page (destroys position, keeps vocabulary) and (b) natural-language prose re-wrapped into lines
with the same words-per-line distribution.

Metrics
  first-glyph distribution of line-initial words vs. all other words  (Jensen-Shannon, bits)
  last-glyph distribution of line-final words vs. others              (JSD)
  first-glyph distribution of paragraph-initial words vs. others      (JSD)
  mean word length by position in line (1st, 2nd, middle, last)
  cross-boundary MI: last glyph of word i vs first glyph of word i+1 (same line), bias-corrected
     by subtracting the MI of a within-line shuffled control
"""
import json
import math
import random
import sys
from collections import Counter

import numpy as np

import voynich as v

random.seed(7)


def jsd(c1: Counter, c2: Counter) -> float:
    keys = set(c1) | set(c2)
    n1, n2 = sum(c1.values()), sum(c2.values())
    d = 0.0
    for k in keys:
        p, q = c1[k] / n1, c2[k] / n2
        m = (p + q) / 2
        if p:
            d += 0.5 * p * math.log2(p / m)
        if q:
            d += 0.5 * q * math.log2(q / m)
    return d


def mi(pairs: list[tuple[str, str]]) -> float:
    n = len(pairs)
    ab = Counter(pairs)
    a = Counter(x for x, _ in pairs)
    b = Counter(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def line_metrics(paras: list[list[list[str]]]) -> dict:
    """paras: list of paragraphs, each a list of lines, each a list of words."""
    li_first, other_first = Counter(), Counter()
    lf_last, other_last = Counter(), Counter()
    pi_first = Counter()
    top_gallows = [0, 0]
    rest_gallows = [0, 0]
    len_by = {"first": [], "second": [], "mid": [], "last": []}
    pairs = []
    shuf_pairs = []
    for para in paras:
        for li, line in enumerate(para):
            if len(line) < 4:
                continue
            for wi, w in enumerate(line):
                if wi == 0:
                    (pi_first if li == 0 else li_first)[w[0]] += 1
                    len_by["first"].append(len(w))
                else:
                    other_first[w[0]] += 1
                if wi == len(line) - 1:
                    lf_last[w[-1]] += 1
                    len_by["last"].append(len(w))
                else:
                    other_last[w[-1]] += 1
                if wi == 1:
                    len_by["second"].append(len(w))
                elif 1 < wi < len(line) - 1:
                    len_by["mid"].append(len(w))
            pairs += [(a[-1], b[0]) for a, b in zip(line, line[1:])]
            sh = line[:]
            random.shuffle(sh)
            shuf_pairs += [(a[-1], b[0]) for a, b in zip(sh, sh[1:])]
    res = dict(
        jsd_lineinit_first=jsd(li_first, other_first),
        jsd_linefinal_last=jsd(lf_last, other_last),
        jsd_parinit_first=jsd(pi_first, other_first) if pi_first else float("nan"),
        boundary_mi=mi(pairs), boundary_mi_shuffled=mi(shuf_pairs),
        **{f"len_{k}": float(np.mean(x)) for k, x in len_by.items()},
        n_lines=sum(len(p) for p in paras),
    )
    res["boundary_mi_excess"] = res["boundary_mi"] - res["boundary_mi_shuffled"]
    return res, (li_first, other_first, lf_last, other_last, pi_first)


def voynich_paras(loci, lang=None, scheme="eva"):
    paras = []
    for para in v.paragraphs(loci):
        if lang and para[0].lang != lang:
            continue
        lines = [[v.recode(w, scheme) for w in l.words if v.is_clean(w)] for l in para
                 if l.ltype in ("P0", "P1")]
        lines = [ln for ln in lines if ln]
        if lines:
            paras.append(lines)
    return paras


def rewrap(words: list[str], template: list[list[list[str]]]) -> list[list[list[str]]]:
    """Lay `words` out with the same paragraph/line word-counts as `template`."""
    it = iter(words)
    out = []
    try:
        for para in template:
            out.append([[next(it) for _ in line] for line in para])
    except StopIteration:
        pass
    return [p for p in out if p]


def enrich(c_pos: Counter, c_other: Counter, top=12):
    n1, n2 = sum(c_pos.values()), sum(c_other.values())
    rows = []
    for g in set(c_pos) | set(c_other):
        p, q = c_pos[g] / n1, c_other[g] / n2
        if c_pos[g] + c_other[g] >= 30:
            rows.append((g, p, q, (p + 1e-4) / (q + 1e-4)))
    rows.sort(key=lambda r: -r[3])
    return rows[:top], rows[-top:]


def main():
    loci = v.paragraph_loci(v.load())
    out = {}
    for scheme in ("eva", "cuva"):
        for lang in (None, "A", "B"):
            paras = voynich_paras(loci, lang, scheme)
            res, dists = line_metrics(paras)
            key = f"VMS-{scheme}-{lang or 'all'}"
            out[key] = res
            print(key, json.dumps({k: round(x, 4) for k, x in res.items()}))
            if scheme == "cuva" and lang is None:
                li, of, lf, ol, pi = dists
                for title, a, b in (("line-initial first glyph", li, of),
                                    ("paragraph-initial first glyph", pi, of),
                                    ("line-final last glyph", lf, ol)):
                    hi, lo = enrich(a, b)
                    print(f"  {title}: enriched ", " ".join(f"{v.decode(g)}:{p:.3f}/{q:.3f}(x{r:.1f})" for g, p, q, r in hi))
                    print(f"  {title}: depleted ", " ".join(f"{v.decode(g)}:{p:.3f}/{q:.3f}(x{r:.2f})" for g, p, q, r in lo))
    # controls
    template = voynich_paras(loci, None, "eva")
    allw = [w for p in template for ln in p for w in ln]
    sh = allw[:]
    random.shuffle(sh)
    res, _ = line_metrics(rewrap(sh, template))
    out["VMS-eva-shuffled"] = res
    print("VMS-eva-shuffled", json.dumps({k: round(x, 4) for k, x in res.items()}))
    for name, ws in v.reference_corpora(min_words=30000):
        res, _ = line_metrics(rewrap(ws, template))
        out[name] = res
        print(name, json.dumps({k: round(x, 4) for k, x in res.items()}))
    (v.OUT / "a03_positional.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
