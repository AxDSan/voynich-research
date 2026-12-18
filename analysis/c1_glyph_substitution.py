"""C1 - glyph-level (homophonic) substitution attack with a 'language-shaped' acceptance test.

Model: every glyph unit (CUVA: benches, i-runs and e-runs merged) is one plaintext letter; many
glyphs may map to the same letter (homophones); spaces are plaintext spaces.  EM with the
language's letter bigram model (space included) learns P(glyph | letter).

A solver always finds *some* mapping, so acceptance is not the likelihood but whether the
decode is language: share of decoded word tokens (>= 3 letters) found in the language's own
vocabulary (taken from the half of the corpus not used as plaintext), and how many distinct
letters the decode actually uses.  Calibration: the same language enciphered by simple
substitution and by a 2-3 variant homophonic substitution at Voynich length; negative control:
an order-2 glyph Markov surrogate of the Voynich text (same word shapes, no content).
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter, defaultdict

import numpy as np

import langs
import voynich as v
from b1_em import bigram_lm, restarts

LANGS = ["latin_pliny", "latin_vulgate", "italian", "french", "german_luther", "english", "hebrew", "arabic", "turkish", "greek"]
SP = ("g", "<sp>")


def to_seqs(lines):
    out = []
    for ln in lines:
        seq = []
        for i, w in enumerate(ln):
            if i:
                seq.append(SP)
            seq += [("g", c) for c in w]
        if seq:
            out.append(seq)
    return out


def lm_with_space(name):
    lines = langs.load(name)
    half = lines[:len(lines) // 2]
    alpha = langs.alphabet(name) + " "
    pi, A = bigram_lm(half, alpha)
    vocab = Counter(w for ln in half for w in ln.split())
    return alpha, pi, A, vocab


def attack(lines, alpha, pi, A, vocab, n_restarts=4):
    sp = alpha.index(" ")
    allowed = lambda k, t: (k == sp) == (t == SP)
    seqs = to_seqs(lines)
    (ll, B, gamma, em), _ = restarts(seqs, pi, A, n=n_restarts, iters=100, allowed=allowed)
    dec = em.decode(gamma)
    hit = n = 0
    used = Counter()
    sample = []
    for d in dec:
        s = "".join(alpha[x] for x in d)
        if len(sample) < 3:
            sample.append(s)
        for w in s.split():
            used.update(w)
            if len(w) >= 3:
                n += 1
                hit += w in vocab
    tot = sum(used.values())
    top3 = sum(c for _, c in used.most_common(3)) / tot
    return dict(ll=ll, dict_hit=hit / max(1, n), letters_used=sum(1 for c in used.values() if c / tot > 0.002),
                top3_share=top3, sample=" | ".join(sample)[:200])


def markov_surrogate(lines, order=2, seed=0):
    """order-k glyph Markov chain over word strings (with boundaries), words drawn independently;
    line lengths preserved."""
    rng = random.Random(seed)
    trans = defaultdict(Counter)
    for ln in lines:
        for w in ln:
            s = "^" * order + w + "$"
            for i in range(order, len(s)):
                trans[s[i - order:i]][s[i]] += 1

    def gen():
        ctx, out = "^" * order, ""
        while True:
            c = rng.choices(list(trans[ctx]), weights=list(trans[ctx].values()))[0]
            if c == "$":
                return out
            out += c
            ctx = (ctx + c)[-order:]
    return [[gen() for _ in ln] for ln in lines]


def encipher(lines, alpha, variants, seed=0):
    """homophonic substitution of plaintext lines (words kept): each letter -> one of `variants`
    symbols (uniformly for variants>1 by frequency rank cycling)."""
    rng = random.Random(seed)
    sym = {}
    nxt = 0
    for c in alpha:
        if c == " ":
            continue
        k = variants if isinstance(variants, int) else rng.choice(variants)
        sym[c] = [chr(0x4E00 + nxt + j) for j in range(k)]
        nxt += k
    return [[("".join(rng.choice(sym[c]) for c in w if c in sym)) for w in ln.split()] for ln in lines]


def show(name, r):
    print(f"   {name:46s} LL={r['ll']:.3f} bits/sym  dict-hit={100*r['dict_hit']:5.1f}%  letters used={r['letters_used']:2d} "
          f"top3={100*r['top3_share']:.0f}%  {r['sample'][:90]}", flush=True)


def main():
    out = {}
    loci = v.paragraph_loci(v.load())
    vms = {}
    for nm, pred in (("A", lambda l: l.lang == "A"), ("B", lambda l: l.lang == "B")):
        lines = [[v.recode(w, "cuva") for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and pred(l)]
        vms[nm] = [ln for ln in lines if ln]
    sur = {nm: markov_surrogate(ls) for nm, ls in vms.items()}
    n_words = {nm: sum(len(l) for l in ls) for nm, ls in vms.items()}
    for lang in LANGS:
        alpha, pi, A, vocab = lm_with_space(lang)
        print(f"== {lang} (K={len(alpha)-1})", flush=True)
        lines = langs.load(lang)
        plain, acc = [], 0
        for ln in lines[len(lines) // 2:]:
            plain.append(ln)
            acc += len(ln.split())
            if acc >= n_words["B"]:
                break
        res = {}
        res["cipher_simple"] = attack(encipher(plain, alpha, 1), alpha, pi, A, vocab)
        show("known answer: simple substitution", res["cipher_simple"])
        res["cipher_homophonic"] = attack(encipher(plain, alpha, [1, 2, 3]), alpha, pi, A, vocab)
        show("known answer: homophonic (1-3 variants)", res["cipher_homophonic"])
        for nm in ("A", "B"):
            res[f"voynich_{nm}"] = attack(vms[nm], alpha, pi, A, vocab)
            show(f"Voynich {nm}", res[f"voynich_{nm}"])
            res[f"surrogate_{nm}"] = attack(sur[nm], alpha, pi, A, vocab)
            show(f"order-2 Markov surrogate of Voynich {nm}", res[f"surrogate_{nm}"])
        out[lang] = res
        json.dump(out, open(v.OUT / "c1_glyph_substitution.json", "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
