"""B2 - power of the blind attack as a function of homophony and text size.

'Naibbe-XL(T)': same construction as the Naibbe cipher (unigram | prefix+suffix words, respaced
plaintext, card-weighted table choice) but
   * the affix / unigram STRINGS are the ones the stage-1 segmenter finds in Voynich B itself
     (so word shapes are Voynich's own), and
   * every letter has T homophones per role (T = 6 is the published design; T = 28 uses up the
     whole fitted Voynich-B inventory, 23 x 28 = 644 prefixes).
For each T and for text lengths equal to Currier B (22.5k words) and Currier A (11k words) we
run the full blind pipeline and record letter accuracy and the real-minus-shuffled likelihood
gain.  The Voynich values of the same statistic are then read against this power curve.
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter

import numpy as np

import voynich as v
from b1_em import bigram_lm
from b1_naibbe_blind import _caesar_lines, attack
from b1_segment import Segmenter
from naibbe_tools import LETTERS, ROOT, clean


def voynich_inventories(lang="B", seed=0):
    loci = v.paragraph_loci(v.load())
    counts = Counter(w for l in loci if l.ltype in ("P0", "P1") and l.lang == lang
                     for w in l.words if v.is_clean(w))
    seg = Segmenter(counts, seed=seed).run()
    U, P, S = seg.inventories()
    rank = lambda d: [k for k, _ in sorted(d.items(), key=lambda kv: -kv[1])]
    return rank(U), rank(P), rank(S)


class NaibbeXL:
    def __init__(self, U, P, S, T, seed=0, respacing=17 / 36):
        rng = random.Random(seed)
        self.rng = rng
        self.T = T
        self.respacing = respacing
        K = len(LETTERS)

        def tables(inv, n_tables):
            tabs = []
            for t in range(n_tables):
                chunk = inv[t * K:(t + 1) * K]
                if len(chunk) < K:
                    raise ValueError(f"inventory too small for T={n_tables}: {len(inv)}")
                chunk = chunk[:]
                rng.shuffle(chunk)
                tabs.append(dict(zip(LETTERS, chunk)))
            return tabs
        self.tU = tables(U, min(T, len(U) // K))
        self.tP = tables(P, T)
        self.tS = tables(S, T)
        self.unis = {s for t in self.tU for s in t.values()}

    def _pick(self, tabs):
        # card-like weights: geometric decay across tables (first table most used)
        w = [1.0 / (i + 1.5) for i in range(len(tabs))]
        return self.rng.choices(tabs, weights=w)[0]

    def encrypt(self, lines, max_words=None):
        out, n = [], 0
        for ln in lines:
            text = clean(ln)
            if not text:
                continue
            row = []
            i = 0
            while i < len(text):
                if i == len(text) - 1 or self.rng.random() < self.respacing:
                    row.append((self._pick(self.tU)[text[i]], text[i]))
                    i += 1
                else:
                    for _ in range(50):
                        w = self._pick(self.tP)[text[i]] + self._pick(self.tS)[text[i + 1]]
                        if w not in self.unis:
                            break
                    row.append((w, text[i:i + 2]))
                    i += 2
            out.append(row)
            n += len(row)
            if max_words and n >= max_words:
                break
        return out


def main():
    U, P, S = voynich_inventories("B")
    print(f"Voynich-B fitted inventories: |U|={len(U)} |P|={len(P)} |S|={len(S)}")
    caesar = [clean(ln) for ln in _caesar_lines()]
    pi, A = bigram_lm(caesar, LETTERS)
    # plaintext: Pliny NH books 20-27 if the curated corpus is there, else NH16 (Naibbe repo)
    p = ROOT / "data/corpora/norm/la_pliny_nh_xx-xxvii.txt"
    if p.exists():
        ws = p.read_text(encoding="utf-8").split()
        plain = [" ".join(ws[i:i + 9]) for i in range(0, len(ws), 9)]
    else:
        plain = (ROOT / "external/naibbe/input/examples/nathist_book16.txt").read_text(encoding="utf-8").split("\n")
    out = {}
    for n_words, tag in ((22500, "B-size"), (11000, "A-size")):
        for T in (6, 12, 20, 28):
            if 23 * T > min(len(P), len(S)):
                print(f"T={T}: inventory too small, skipped")
                continue
            xl = NaibbeXL(U, P, S, T, seed=T)
            enc = xl.encrypt(plain, max_words=n_words)
            lines = [[w for w, _ in ln] for ln in enc]
            truth = [[c for _, c in ln] for ln in enc]
            attack(f"Naibbe-XL T={T:2d} {tag} (Latin) vs Latin LM", lines, pi, A, truth, n_restarts=6, out=out)
    json.dump(out, open(v.OUT / "b2_power.json", "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
