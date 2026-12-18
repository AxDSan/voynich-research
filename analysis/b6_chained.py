"""B6 - 'chained' (state-dependent) variant of the blind attack.

Motivation: in Voynichese the first glyph of a word depends on the last glyph of the previous
word.  One cipher mechanism that would do this is chaining: the substitution table used for a
word is selected by how the previous word ended (an autokey-like rule), so the same affix string
can stand for different letters in different contexts.  The plain attack (b1) assumes one
meaning per string and would fail on such a cipher.

Here every token carries the context class of the preceding word's last glyph
(Y = y/o/l/d-final, N = n/r/s/m-final, L = line-initial) and emissions are learned per
(role, context, string).  Known-answer control: a chained Naibbe-XL in which the table set is
chosen by that same context (3 disjoint table sets, T=4 each) - attacked with the plain model
(should degrade) and with the chained model (should recover).
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter

import langs
import voynich as v
from b1_em import bigram_lm, restarts
from b1_naibbe_blind import shuffle_words_in_lines
from b1_segment import Segmenter

LMS = ["latin_pliny", "italian", "german_luther", "hebrew", "arabic"]
NCLASS = set("nrsm")


def ctx_of(prev: str | None) -> str:
    if prev is None:
        return "L"
    return "N" if prev[-1] in NCLASS else "Y"


def tokens(lines, seg, chained: bool):
    out = []
    for ln in lines:
        seq, prev = [], None
        for w in ln:
            c = ctx_of(prev) if chained else ""
            a = seg.analysis(w)
            if a is None:
                seq.append(("U" + c, w))
            else:
                seq += [("P" + c, a[0]), ("S" + c, a[1])]
            prev = w
        if seq:
            out.append(seq)
    return out


def gain(lines, seg, pi, A, chained, n=4):
    (ll, B, gamma, em), _ = restarts(tokens(lines, seg, chained), pi, A, n=n)
    sh = shuffle_words_in_lines(lines, random.Random(1))
    (ll_sh, _, _, _), _ = restarts(tokens(sh, seg, chained), pi, A, n=n)
    return ll - ll_sh, em, gamma


class ChainedXL:
    """Naibbe-XL whose table set depends on the last glyph class of the previous cipher word.
    The three contexts use the SAME strings with DIFFERENT letter assignments (polyalphabetic)."""

    def __init__(self, U, P, S, letters, T=4, seed=0, respacing=17 / 36):
        rng = random.Random(seed)
        self.rng, self.letters, self.respacing = rng, letters, respacing
        K = len(letters)

        def tabs(inv):
            sets = {}
            for c in "YNL":
                ts = []
                for t in range(T):
                    chunk = inv[t * K:(t + 1) * K][:]
                    rng.shuffle(chunk)
                    ts.append(dict(zip(letters, chunk)))
                sets[c] = ts
            return sets
        self.tU, self.tP, self.tS = tabs(U), tabs(P), tabs(S)

    def _pick(self, ts):
        return self.rng.choices(ts, weights=[1 / (i + 1.5) for i in range(len(ts))])[0]

    def encrypt(self, lines, max_words):
        out, n, ok = [], 0, set(self.letters)
        for ln in lines:
            text = "".join(c for c in ln if c in ok)
            if len(text) < 2:
                continue
            row, i, prev = [], 0, None
            while i < len(text):
                c = ctx_of(prev)
                if i == len(text) - 1 or self.rng.random() < self.respacing:
                    w, chunk = self._pick(self.tU[c])[text[i]], text[i]
                    i += 1
                else:
                    w, chunk = self._pick(self.tP[c])[text[i]] + self._pick(self.tS[c])[text[i + 1]], text[i:i + 2]
                    i += 2
                row.append((w, chunk))
                prev = w
            out.append(row)
            n += len(row)
            if n >= max_words:
                break
        return out


def accuracy(lines, truth, seg, em, gamma, alpha):
    dec = em.decode(gamma)
    ok = n = 0
    for ln_w, ln_t, d in zip(lines, truth, dec):
        j = 0
        for w, chunk in zip(ln_w, ln_t):
            k = 1 if seg.analysis(w) is None else 2
            got = "".join(alpha[x] for x in d[j:j + k])
            j += k
            ok += sum(a == b for a, b in zip(got, chunk))
            n += max(len(got), len(chunk))
    return ok / n


def lm(name):
    lines = langs.load(name)
    alpha = langs.alphabet(name)
    return alpha, bigram_lm([ln.replace(" ", "") for ln in lines[:len(lines) // 2]], alpha)


def main():
    out = {}
    from b2_power import voynich_inventories
    U, P, S = voynich_inventories("B")
    alpha, (pi, A) = lm("latin_pliny")
    la = langs.load("latin_pliny")
    enc = ChainedXL(U, P, S, alpha, T=4, seed=2).encrypt(la[len(la) // 2:], 22500)
    lines = [[w for w, _ in ln] for ln in enc]
    truth = [[c for _, c in ln] for ln in enc]
    seg = Segmenter(Counter(w for ln in lines for w in ln), seed=0).run()
    for chained in (False, True):
        g, em, gamma = gain(lines, seg, pi, A, chained)
        acc = accuracy(lines, truth, seg, em, gamma, alpha)
        out[f"control_chainedcipher_model_{'chained' if chained else 'plain'}"] = dict(gain=g, letter_accuracy=acc)
        print(f"CONTROL chained cipher (Latin), {'chained' if chained else 'plain  '} model: gain={g:+.4f} letter accuracy={acc:.3f}", flush=True)
    json.dump(out, open(v.OUT / "b6_chained.json", "w"), indent=1)
    loci = v.paragraph_loci(v.load())
    for nm in "BA":
        vl = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and l.lang == nm]
        vl = [ln for ln in vl if ln]
        seg = Segmenter(Counter(w for ln in vl for w in ln), seed=0).run()
        for name in LMS:
            a2, (pi2, A2) = lm(name)
            g, _, _ = gain(vl, seg, pi2, A2, True, n=3)
            out[f"Voynich_{nm}|chained|{name}"] = g
            print(f"Voynich {nm} chained model vs {name:14s} gain={g:+.4f}", flush=True)
            json.dump(out, open(v.OUT / "b6_chained.json", "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
