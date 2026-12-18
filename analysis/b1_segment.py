"""B1/S1 - unsupervised analysis of word types as  UNIGRAM  |  PREFIX + SUFFIX.

Generative model (collapsed, type-level sampler):
    token ~ unigram-route with prob pi   ->  u ~ DP(a_U, G0)
            bigram-route  with prob 1-pi ->  p ~ DP(a_P, G0),  s ~ DP(a_S, G0)   (independent)
    G0(string) = geometric length * glyph-unigram base measure.
All tokens of one word type share one analysis (the cipher/grammar is deterministic), so the
sampler moves whole types.  Annealed Gibbs -> approximately the minimum-description-length
factorisation of the lexicon into a small unigram list and two small affix lists.

Used both as stage 1 of the blind Naibbe-family solver and as a descriptive tool for Voynichese.
"""
from __future__ import annotations

import math
import random
from collections import Counter

import numpy as np


class Segmenter:
    def __init__(self, type_counts: dict[str, int], alpha=(1.0, 1.0, 1.0), seed=0, max_affix=None,
                 allow_unigram=True):
        self.rng = random.Random(seed)
        self.types = list(type_counts)
        self.c = type_counts
        self.aU, self.aP, self.aS = alpha
        self.allow_unigram = allow_unigram
        glyphs = Counter(g for w, c in type_counts.items() for g in w)
        tot = sum(glyphs.values())
        self.lg = {g: math.log(n / tot) for g, n in glyphs.items()}
        self.lstop = math.log(0.25)   # geometric length prior: P(len=n) = 0.25 * 0.75^(n-1)
        self.lcont = math.log(0.75)
        self.max_affix = max_affix
        self.nU, self.nP, self.nS = Counter(), Counter(), Counter()
        self.NU = self.NB = 0
        self.an: dict[str, int] = {}   # analysis: 0 = unigram, k>0 = split after k glyphs
        for w in self.types:
            k = 0 if (len(w) == 1 or (allow_unigram and self.rng.random() < 0.5)) else self.rng.randrange(1, len(w))
            self._add(w, k)

    def lg0(self, s: str) -> float:
        return sum(self.lg[g] for g in s) + (len(s) - 1) * self.lcont + self.lstop

    def _add(self, w, k, sign=1):
        c = self.c[w] * sign
        if k == 0:
            self.nU[w] += c
            self.NU += c
        else:
            self.nP[w[:k]] += c
            self.nS[w[k:]] += c
            self.NB += c
        if sign == 1:
            self.an[w] = k

    @staticmethod
    def _lrise(n, alpha_g0, c):
        """log prod_{j<c} (n + j + alpha*G0) via lgamma."""
        return math.lgamma(n + alpha_g0 + c) - math.lgamma(n + alpha_g0)

    def _score(self, w, k):
        c = self.c[w]
        if k == 0:
            lp = self._lrise(self.nU[w], self.aU * math.exp(self.lg0(w)), c) - self._lrise(self.NU, self.aU, c)
            lp += self._lrise(self.NU, 1.0, c)            # route prior (Beta(1,1))
        else:
            p, s = w[:k], w[k:]
            lp = self._lrise(self.nP[p], self.aP * math.exp(self.lg0(p)), c) - self._lrise(self.NB, self.aP, c)
            lp += self._lrise(self.nS[s], self.aS * math.exp(self.lg0(s)), c) - self._lrise(self.NB, self.aS, c)
            lp += self._lrise(self.NB, 1.0, c)
        return lp

    def options(self, w):
        ks = list(range(1, len(w)))
        if self.max_affix:
            ks = [k for k in ks if k <= self.max_affix and len(w) - k <= self.max_affix]
        if self.allow_unigram or not ks:
            ks = [0] + ks
        return ks

    def sweep(self, temp=1.0):
        order = self.types[:]
        self.rng.shuffle(order)
        changed = 0
        for w in order:
            old = self.an[w]
            self._add(w, old, -1)
            ks = self.options(w)
            sc = np.array([self._score(w, k) for k in ks]) / temp
            sc -= sc.max()
            pr = np.exp(sc)
            pr /= pr.sum()
            k = ks[int(np.searchsorted(np.cumsum(pr), self.rng.random()))] if temp > 0.05 else ks[int(sc.argmax())]
            self._add(w, k)
            changed += k != old
        return changed

    def run(self, sweeps=60, t0=3.0, verbose=False):
        for it in range(sweeps):
            temp = max(0.02, t0 * (1 - it / (sweeps - 6)))
            ch = self.sweep(temp)
            if verbose and (it % 10 == 0 or it == sweeps - 1):
                print(f"   sweep {it:3d} T={temp:.2f} changed={ch:5d} |U|={sum(1 for v in self.nU.values() if v)} "
                      f"|P|={sum(1 for v in self.nP.values() if v)} |S|={sum(1 for v in self.nS.values() if v)} "
                      f"logpost={self.logpost():.0f}")
        return self

    def logpost(self) -> float:
        """Joint log-probability of the current analyses (sequential CRP construction)."""
        nU, nP, nS = Counter(), Counter(), Counter()
        NU = NB = 0
        lp = 0.0
        for w in self.types:
            k, c = self.an[w], self.c[w]
            if k == 0:
                lp += self._lrise(nU[w], self.aU * math.exp(self.lg0(w)), c) - self._lrise(NU, self.aU, c) + self._lrise(NU, 1.0, c)
                nU[w] += c
                NU += c
            else:
                p, s = w[:k], w[k:]
                lp += self._lrise(nP[p], self.aP * math.exp(self.lg0(p)), c) - self._lrise(NB, self.aP, c)
                lp += self._lrise(nS[s], self.aS * math.exp(self.lg0(s)), c) - self._lrise(NB, self.aS, c)
                lp += self._lrise(NB, 1.0, c)
                nP[p] += c
                nS[s] += c
                NB += c
            lp -= self._lrise(NU + NB - c, 2.0, c)
        return lp

    def analysis(self, w: str):
        k = self.an[w]
        return None if k == 0 else (w[:k], w[k:])

    def inventories(self):
        return ({u: n for u, n in self.nU.items() if n}, {p: n for p, n in self.nP.items() if n},
                {s: n for s, n in self.nS.items() if n})


def best_of(type_counts, restarts=4, **kw):
    best = None
    for r in range(restarts):
        seg = Segmenter(type_counts, seed=r, **kw).run()
        lp = seg.logpost()
        if best is None or lp > best[0]:
            best = (lp, seg)
    return best[1]


if __name__ == "__main__":
    import sys
    from pathlib import Path
    from naibbe_tools import ROOT, Naibbe

    relabel = int(sys.argv[1]) if len(sys.argv) > 1 else None
    text = (ROOT / "external/naibbe/input/examples/nathist_book16.txt").read_text(encoding="utf-8").split("\n")
    enc = Naibbe(seed=1, relabel_seed=relabel).encrypt(text)
    truth = {}
    for ln in enc:
        for w, _, ps in ln:
            truth[w] = ps
    counts = Counter(w for ln in enc for w, _, _ in ln)
    seg = Segmenter(counts, seed=0).run(verbose=True)
    ok = sum(counts[w] for w in counts if seg.analysis(w) == truth[w])
    okt = sum(1 for w in counts if seg.analysis(w) == truth[w])
    print(f"token accuracy {ok / sum(counts.values()):.4f}; type accuracy {okt / len(counts):.4f}")
    U, P, S = seg.inventories()
    print(len(U), len(P), len(S))
    bad = [(counts[w], w, seg.analysis(w), truth[w]) for w in counts if seg.analysis(w) != truth[w]]
    print(sorted(bad, reverse=True)[:25])
