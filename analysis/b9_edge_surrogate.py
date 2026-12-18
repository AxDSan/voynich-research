"""B9 - how much of the attack's small gain on Voynichese is just the edge-glyph coupling?

Surrogate text: same line lengths; every word drawn from the dialect's own word frequencies,
re-weighted only by the observed/expected ratio R[last glyph of previous word, first glyph of
this word] (line-initial words drawn from the line-initial distribution).  The surrogate has the
Voynich vocabulary and edge coupling and, by construction, nothing else: no hidden letter stream.
If the blind attack scores the surrogate like the real text, the real text's score needs no
further explanation.
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter, defaultdict

import numpy as np

import voynich as v
from a08_boundary import mi_corrected
from b4_multilang import lm_for, run_attack

LMS = ["latin_pliny", "italian", "german_luther", "english", "hebrew", "arabic", "esperanto", "pinyin"]


def surrogate(lines, seed=0):
    rng = random.Random(seed)
    words = Counter(w for ln in lines for w in ln)
    init = Counter(ln[0] for ln in lines)
    cu = lambda w: v.recode(w, "cuva")
    pair = Counter((cu(a)[-1], cu(b)[0]) for ln in lines for a, b in zip(ln, ln[1:]))
    fa, fb = Counter(), Counter()
    for (a, b), c in pair.items():
        fa[a] += c
        fb[b] += c
    n = sum(pair.values())
    R = {(a, b): (pair[(a, b)] + 0.5) * n / (fa[a] * fb[b] + 0.5) for a in fa for b in fb}
    by_first = defaultdict(list)
    for w, c in words.items():
        by_first[cu(w)[0]].append((w, c))
    firsts = list(by_first)
    mass = {g: sum(c for _, c in by_first[g]) for g in firsts}
    iw, ic = list(init), list(init.values())
    out = []
    for ln in lines:
        row = [rng.choices(iw, weights=ic)[0]]
        for _ in ln[1:]:
            last = cu(row[-1])[-1]
            wts = [mass[g] * R.get((last, g), 1.0) for g in firsts]
            g = rng.choices(firsts, weights=wts)[0]
            ws, cs = zip(*by_first[g])
            row.append(rng.choices(ws, weights=cs)[0])
        out.append(row)
    return out


def edge_mi(lines):
    cu = lambda w: v.recode(w, "cuva")
    return mi_corrected([(cu(a)[-1], cu(b)[0]) for ln in lines for a, b in zip(ln[1:-1], ln[2:-1])])[0]


def main():
    lms = {n: lm_for(n) for n in LMS}
    loci = v.paragraph_loci(v.load())
    out = {}
    for nm in "BA":
        lines = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and l.lang == nm]
        lines = [ln for ln in lines if ln]
        sur = surrogate(lines, seed=1)
        print(f"== Voynich {nm}: edge MI real {edge_mi(lines):.3f}, surrogate {edge_mi(sur):.3f}", flush=True)
        print("   surrogate:", flush=True)
        out[f"surrogate_{nm}"] = run_attack(sur, lms, n_restarts=4)
        print("   real (same restart budget in both arms):", flush=True)
        out[f"real_{nm}"] = run_attack(lines, lms, n_restarts=4)
        json.dump(out, open(v.OUT / "b9_edge_surrogate.json", "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
