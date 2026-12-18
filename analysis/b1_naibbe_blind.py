"""B1 - blind attack on Naibbe-family ciphers, calibrated, then applied to Voynichese.

Pipeline (no knowledge of the tables):
  1. b1_segment.Segmenter: word types -> UNIGRAM | PREFIX+SUFFIX
  2. b1_em.EMDecipher: token stream -> letters, transitions fixed to a language bigram model
  3. report: token accuracy against ground truth (synthetic only), log-likelihood per token,
     and the same for a within-line token-shuffled control (order destroyed)
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

import voynich as v
from b1_em import bigram_lm, restarts
from b1_segment import Segmenter
from naibbe_tools import LETTERS, ROOT, Naibbe, clean


def lm_lines(path: Path, limit=400000) -> list[str]:
    txt = path.read_text(encoding="utf-8")[:limit]
    return [clean(ln) for ln in txt.split("\n") if clean(ln)]


def tokens_from_words(lines: list[list[str]], seg: Segmenter):
    out = []
    for ln in lines:
        seq = []
        for w in ln:
            a = seg.analysis(w)
            if a is None:
                seq.append(("U", w))
            else:
                seq.append(("P", a[0]))
                seq.append(("S", a[1]))
        if seq:
            out.append(seq)
    return out


def shuffle_words_in_lines(lines, rng):
    out = []
    for ln in lines:
        ln = ln[:]
        rng.shuffle(ln)
        out.append(ln)
    return out


def attack(name, lines, pi, A, truth=None, n_restarts=8, out=None, seed=0):
    """lines: list of list of cipher words. truth: optional parallel list of plaintext chunks."""
    counts = Counter(w for ln in lines for w in ln)
    seg = Segmenter(counts, seed=seed).run()
    U, P, S = seg.inventories()
    seqs = tokens_from_words(lines, seg)
    (ll, B, gamma, em), lls = restarts(seqs, pi, A, n=n_restarts)
    rng = random.Random(1)
    sh = tokens_from_words(shuffle_words_in_lines(lines, rng), seg)
    (ll_sh, _, _, _), _ = restarts(sh, pi, A, n=n_restarts)   # same restart budget as the real arm
    res = dict(n_words=sum(counts.values()), n_tokens=em.ntok, U=len(U), P=len(P), S=len(S),
               ll=ll, ll_shuffled=ll_sh, gain=ll - ll_sh, restarts=lls)
    msg = (f"{name:38s} words={res['n_words']:6d} |U|={len(U):4d} |P|={len(P):4d} |S|={len(S):4d} "
           f"LL={ll:.4f} shuffled={ll_sh:.4f} gain={ll - ll_sh:+.4f} bits/token")
    dec = em.decode(gamma)
    if truth is not None:
        ok = n = 0
        for ln_w, ln_t, d in zip(lines, truth, dec):
            j = 0
            for w, chunk in zip(ln_w, ln_t):
                k = 1 if seg.analysis(w) is None else 2
                got = "".join(LETTERS[x] for x in d[j:j + k])
                j += k
                for a, b in zip(got, chunk):
                    ok += a == b
                n += max(len(got), len(chunk))
        res["letter_accuracy"] = ok / n
        msg += f"  LETTER ACCURACY={ok / n:.3f}"
    print(msg, flush=True)
    sample = " ".join("".join(LETTERS[x] for x in d) for d in dec[:3])
    print("      decode sample:", sample[:230])
    res["sample"] = sample[:500]
    if out is not None:
        out[name] = res
    return res


def main():
    out = {}
    ex = ROOT / "external/naibbe/input/examples"
    caesar = [clean(ln) for ln in _caesar_lines()]
    pi_la, A_la = bigram_lm(caesar, LETTERS)
    dante = lm_lines(ex / "divina_commedia.txt")
    half = len(dante) // 2
    pi_it, A_it = bigram_lm(dante[:half], LETTERS)
    pliny = (ex / "nathist_book16.txt").read_text(encoding="utf-8").split("\n")

    # --- calibration on synthetic ciphers with known answers
    for relabel in (None, 11, 12):
        nb = Naibbe(seed=3, relabel_seed=relabel)
        enc = nb.encrypt(pliny)
        lines = [[w for w, _, _ in ln] for ln in enc]
        truth = [[c for _, c, _ in ln] for ln in enc]
        tag = "published tables" if relabel is None else f"relabelled tables #{relabel}"
        attack(f"Naibbe(Latin Pliny) {tag} vs Latin LM", lines, pi_la, A_la, truth, out=out)
        if relabel is None:
            attack("Naibbe(Latin Pliny) vs ITALIAN LM (wrong)", lines, pi_it, A_it, truth, out=out)
    nb = Naibbe(seed=5, relabel_seed=21)
    enc = nb.encrypt(_raw_lines(ex / "divina_commedia.txt")[4000:6200])
    lines = [[w for w, _, _ in ln] for ln in enc]
    truth = [[c for _, c, _ in ln] for ln in enc]
    attack("Naibbe(Italian Dante) relabelled vs Italian LM", lines, pi_it, A_it, truth, out=out)
    attack("Naibbe(Italian Dante) relabelled vs LATIN LM (wrong)", lines, pi_la, A_la, truth, out=out)

    # --- self-citation text (no plaintext exists): how much 'gain' does structure-free text give?
    sc = [ln.split() for ln in (ROOT / "data/synthetic/selfcitation_timm.txt").read_text().splitlines() if ln.strip()]
    attack("Self-citation generator vs Latin LM", sc, pi_la, A_la, out=out)

    # --- Voynich
    loci = v.paragraph_loci(v.load())
    for nm, pred in (("Voynich A", lambda l: l.lang == "A"), ("Voynich B", lambda l: l.lang == "B")):
        lines = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and pred(l)]
        lines = [ln for ln in lines if ln]
        attack(f"{nm} vs Latin LM", lines, pi_la, A_la, out=out)
        attack(f"{nm} vs Italian LM", lines, pi_it, A_it, out=out)
    json.dump(out, open(v.OUT / "b1_naibbe_blind.json", "w"), indent=1)


def _raw_lines(p: Path):
    return [ln for ln in p.read_text(encoding="utf-8").split("\n") if ln.strip()]


def _caesar_lines():
    p = ROOT / "data/corpora_quick/latin_caesar_bg.txt"
    ws = p.read_text(encoding="utf-8").split()
    return [" ".join(ws[i:i + 12]) for i in range(0, len(ws), 12)]


if __name__ == "__main__":
    sys.exit(main())
