"""B4 - the blind Naibbe-family attack across many candidate languages.

Part 1 (known answers): texts in several languages are enciphered with Naibbe-XL (Voynich-B
affix strings, T homophones per letter and role, alphabet of the language) and attacked with
EVERY language model.  This yields, per cipher, the gain under the true language and the
distribution of gains under wrong languages.
Part 2: Voynich A and B attacked with every language model.

gain = log-likelihood per token (bits) of the best EM solution on the real token order minus the
same on the within-line shuffled text; language transitions fixed, emissions free.
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter

import numpy as np

import langs
import voynich as v
from b1_em import bigram_lm, restarts
from b1_naibbe_blind import shuffle_words_in_lines, tokens_from_words
from b1_segment import Segmenter

ATTACK_LANGS = ["latin_vulgate", "latin_pliny", "italian", "french", "german_luther", "german", "flemish",
                "english", "greek", "russian_ocs", "arabic", "hebrew", "turkish", "sanskrit", "pinyin",
                "swahili", "tagalog", "maori", "esperanto", "mayan"]
CIPHER_LANGS = ["italian", "german_luther", "hebrew", "arabic", "turkish", "greek", "latin_pliny"]
CAL_ATTACK_LANGS = ["latin_pliny", "italian", "german_luther", "english", "greek", "hebrew", "arabic", "turkish"]


class NaibbeXLAny:
    """Naibbe construction for an arbitrary alphabet with T homophones per letter and role."""

    def __init__(self, U, P, S, letters: str, T: int, seed=0, respacing=17 / 36):
        rng = random.Random(seed)
        self.rng, self.letters, self.respacing = rng, letters, respacing
        K = len(letters)

        def tables(inv, n):
            tabs = []
            for t in range(n):
                chunk = inv[t * K:(t + 1) * K]
                if len(chunk) < K:
                    break
                chunk = chunk[:]
                rng.shuffle(chunk)
                tabs.append(dict(zip(letters, chunk)))
            if not tabs:
                raise ValueError("inventory too small")
            return tabs
        self.tU, self.tP, self.tS = tables(U, T), tables(P, T), tables(S, T)
        self.unis = {s for t in self.tU for s in t.values()}

    def _pick(self, tabs):
        return self.rng.choices(tabs, weights=[1.0 / (i + 1.5) for i in range(len(tabs))])[0]

    def encrypt(self, lines, max_words):
        out, n = [], 0
        ok = set(self.letters)
        for ln in lines:
            text = "".join(c for c in ln if c in ok)
            if len(text) < 2:
                continue
            row, i = [], 0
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
            if n >= max_words:
                break
        return out


def lm_for(name, part="first"):
    lines = langs.load(name)
    h = len(lines) // 2
    lines = lines[:h] if part == "first" else lines
    alpha = langs.alphabet(name)
    return alpha, bigram_lm([ln.replace(" ", "") for ln in lines], alpha)


def run_attack(lines, lms, n_restarts=5, truth=None, truth_lang=None, seed=0):
    counts = Counter(w for ln in lines for w in ln)
    seg = Segmenter(counts, seed=seed).run()
    seqs = tokens_from_words(lines, seg)
    sh = tokens_from_words(shuffle_words_in_lines(lines, random.Random(1)), seg)
    res = {}
    for name, (alpha, (pi, A)) in lms.items():
        (ll, B, gamma, em), _ = restarts(seqs, pi, A, n=n_restarts)
        (ll_sh, _, _, _), _ = restarts(sh, pi, A, n=n_restarts)   # same restart budget as the real arm
        r = dict(ll=ll, ll_shuffled=ll_sh, gain=ll - ll_sh, K=len(alpha))
        if truth is not None and name == truth_lang:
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
            r["letter_accuracy"] = ok / n
            r["sample"] = " ".join("".join(alpha[x] for x in d) for d in dec[:2])[:160]
        res[name] = r
        print(f"      vs {name:14s} K={len(alpha):2d} LL={ll:.4f} shuf={ll_sh:.4f} gain={ll - ll_sh:+.4f}"
              + (f"  ACC={r['letter_accuracy']:.3f}  {r['sample'][:70]}" if "letter_accuracy" in r else ""), flush=True)
    return res


def main():
    out = {}
    lms = {name: lm_for(name) for name in ATTACK_LANGS}
    from b2_power import voynich_inventories
    U, P, S = voynich_inventories("B")
    part = sys.argv[1] if len(sys.argv) > 1 else "all"
    if part in ("all", "cal"):
        for cl in CIPHER_LANGS:
            lines = langs.load(cl)
            plain = lines[len(lines) // 2:]            # second half = plaintext; LM uses first half
            alpha = langs.alphabet(cl)
            for T, n_words in ((6, 22500), (12, 22500)):
                xl = NaibbeXLAny(U, P, S, alpha, T, seed=T)
                enc = xl.encrypt(plain, n_words)
                cl_lines = [[w for w, _ in ln] for ln in enc]
                truth = [[c for _, c in ln] for ln in enc]
                print(f"== CIPHER of {cl} (T={T}, {sum(len(l) for l in cl_lines)} words)", flush=True)
                sub = {k: lms[k] for k in CAL_ATTACK_LANGS} if T == 6 else {cl: lms[cl]}
                out[f"cipher_{cl}_T{T}"] = run_attack(cl_lines, sub, truth=truth, truth_lang=cl)
                json.dump(out, open(v.OUT / "b4_multilang.json", "w"), indent=1)
    if part in ("all", "vms"):
        loci = v.paragraph_loci(v.load())
        for nm, pred in (("Voynich_B", lambda l: l.lang == "B"), ("Voynich_A", lambda l: l.lang == "A")):
            lines = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and pred(l)]
            lines = [ln for ln in lines if ln]
            print(f"== {nm} ({sum(len(l) for l in lines)} words)", flush=True)
            out[nm] = run_attack(lines, lms)
            json.dump(out, open(v.OUT / f"b4_multilang_{part}.json", "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
