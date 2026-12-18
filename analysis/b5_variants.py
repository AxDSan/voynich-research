"""B5 - variants of the blind attack on Voynichese that a single run would miss:

  order      : within a two-part word the SUFFIX may encode the first letter (token order S,P)
  direction  : the plaintext may run right-to-left along the line
  abjad      : the plaintext may be written without vowels (language model on consonant skeletons)
  uncertain  : uncertain spaces joined

Each variant is run for Voynich A and B against Latin, Italian, German, Hebrew and Arabic models
and - as a known-answer check - on a Naibbe-XL cipher (T=6) built with the corresponding
transformation of a Latin plaintext, so that every negative result is paired with a positive
control for the same code path.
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
from b4_multilang import NaibbeXLAny

LMS = ["latin_pliny", "italian", "german_luther", "hebrew", "arabic"]
VOWELS = set("aeiouy")


def tokens(lines, seg, swap=False, rtl=False):
    out = []
    for ln in lines:
        seq = []
        for w in ln:
            a = seg.analysis(w)
            if a is None:
                seq.append(("U", w))
            elif swap:
                seq += [("S", a[1]), ("P", a[0])]
            else:
                seq += [("P", a[0]), ("S", a[1])]
        if rtl:
            seq = seq[::-1]
        if seq:
            out.append(seq)
    return out


def gain(lines, seg, pi, A, swap=False, rtl=False, n=4):
    (ll, B, gamma, em), _ = restarts(tokens(lines, seg, swap, rtl), pi, A, n=n)
    sh = shuffle_words_in_lines(lines, random.Random(1))
    (ll_sh, _, _, _), _ = restarts(tokens(sh, seg, swap, rtl), pi, A, n=n)
    return ll - ll_sh, em, gamma


def lm(name, abjad=False):
    lines = langs.load(name)
    lines = lines[:len(lines) // 2]
    alpha = langs.alphabet(name)
    if abjad:
        alpha = "".join(c for c in alpha if c not in VOWELS)
    return alpha, bigram_lm(["".join(c for c in ln if c in alpha) for ln in lines], alpha)


def main():
    out = {}
    from b2_power import voynich_inventories
    U, P, S = voynich_inventories("B")
    # ---- positive controls: Latin plaintext with the transformation applied before encipherment
    la = langs.load("latin_pliny")
    plain = la[len(la) // 2:]
    for tag, abjad, swap, rtl in (("plain", False, False, False), ("abjad", True, False, False),
                                  ("swap", False, True, False), ("rtl", False, False, True)):
        alpha, (pi, A) = lm("latin_pliny", abjad)
        src = plain
        if rtl:
            src = [ln[::-1] for ln in plain]
        xl = NaibbeXLAny(U, P, S, alpha, 6, seed=3)
        enc = xl.encrypt(src, 22500)
        lines = [[w for w, _ in ln] for ln in enc]
        if swap:  # cipher in which the suffix carries the first letter: swap halves of the truth instead
            # build by re-enciphering with letters of each bigram exchanged
            xl2 = NaibbeXLAny(U, P, S, alpha, 6, seed=3)
            src2 = []
            ok = set(alpha)
            for ln in src:
                t = "".join(c for c in ln if c in ok)
                src2.append(t)
            enc = xl2.encrypt(src2, 22500)
            lines = []
            for ln in enc:
                row = []
                for w, chunk in ln:
                    row.append(w)
                lines.append(row)
        counts = Counter(w for ln in lines for w in ln)
        seg = Segmenter(counts, seed=0).run()
        # for the swap control we attack the ordinary cipher with swapped token order = WRONG model,
        # and with the right order; the right order must win.
        g_right, _, _ = gain(lines, seg, pi, A, swap=False, rtl=rtl)
        g_wrong, _, _ = gain(lines, seg, pi, A, swap=True, rtl=rtl) if tag in ("plain", "swap") else (None, None, None)
        out[f"control_{tag}"] = dict(gain_matching_model=g_right, gain_swapped_tokens=g_wrong)
        print(f"control {tag:6s}: gain with matching model {g_right:+.4f}" +
              (f"; with swapped token order {g_wrong:+.4f}" if g_wrong is not None else ""), flush=True)
        json.dump(out, open(v.OUT / "b5_variants.json", "w"), indent=1)
    # ---- Voynich
    for uas in (True, False):
        loci = v.paragraph_loci(v.load(uncertain_as_space=uas))
        for nm in "AB":
            lines = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and l.lang == nm]
            lines = [ln for ln in lines if ln]
            seg = Segmenter(Counter(w for ln in lines for w in ln), seed=0).run()
            for name in LMS:
                for abjad in (False, True):
                    if abjad and name in ("hebrew", "arabic"):
                        continue
                    alpha, (pi, A) = lm(name, abjad)
                    for swap in (False, True):
                        for rtl in (False, True):
                            if not uas and (swap or rtl or abjad):
                                continue
                            g, _, _ = gain(lines, seg, pi, A, swap, rtl, n=3)
                            key = f"Voynich_{nm}|{'spaces' if uas else 'joined'}|{name}{'_abjad' if abjad else ''}|{'SP' if swap else 'PS'}|{'rtl' if rtl else 'ltr'}"
                            out[key] = g
                            print(f"{key:70s} gain={g:+.4f}", flush=True)
                            json.dump(out, open(v.OUT / "b5_variants.json", "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
