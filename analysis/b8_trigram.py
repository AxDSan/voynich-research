"""B8 - the blind Naibbe-family attack with a letter TRIGRAM language model.

The bigram attack (b1/b4) has little power against consonantal (abjad) plaintexts: a true
Hebrew cipher gains only ~0.11 bits/token under the Hebrew bigram model.  Here the hidden state
is the pair (previous letter, letter) and transitions follow an interpolated trigram model of the
candidate language; emissions P(token | letter, role) as before.  Forward-backward over
K x K states, batched over lines.

Usage: python b8_trigram.py cal|vms
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter

import numpy as np

import langs
import voynich as v
from b1_naibbe_blind import shuffle_words_in_lines, tokens_from_words
from b1_segment import Segmenter


def trigram_lm(lines, alpha, lam=(0.65, 0.25, 0.10), add=0.1):
    K = len(alpha)
    ix = {c: i for i, c in enumerate(alpha)}
    c1 = np.full(K, add)
    c2 = np.full((K, K), add)
    c3 = np.full((K, K, K), add / K)
    first = np.full(K, add)
    for ln in lines:
        s = [ix[c] for c in ln if c in ix]
        if not s:
            continue
        first[s[0]] += 1
        for i, a in enumerate(s):
            c1[a] += 1
            if i >= 1:
                c2[s[i - 1], a] += 1
            if i >= 2:
                c3[s[i - 2], s[i - 1], a] += 1
    p1 = c1 / c1.sum()
    p2 = c2 / c2.sum(1, keepdims=True)
    p3 = c3 / c3.sum(2, keepdims=True)
    T = lam[0] * p3 + lam[1] * p2[None, :, :] + lam[2] * p1[None, None, :]
    A2 = 0.9 * p2 + 0.1 * p1[None, :]
    return first / first.sum(), A2, T / T.sum(2, keepdims=True)


class TrigramEM:
    def __init__(self, seqs, pi, A2, T, seed=0, batch=400):
        self.rng = np.random.default_rng(seed)
        self.K = len(pi)
        self.pi, self.A2, self.T = pi, A2, T
        self.vocab = sorted({t for s in seqs for t in s})
        self.tix = {t: i for i, t in enumerate(self.vocab)}
        self.role_cols = {}
        for i, t in enumerate(self.vocab):
            self.role_cols.setdefault(t[0], []).append(i)
        self.role_cols = {r: np.array(c) for r, c in self.role_cols.items()}
        order = sorted(range(len(seqs)), key=lambda i: len(seqs[i]))
        self.batches = []
        for b in range(0, len(order), batch):
            idx = order[b:b + batch]
            L = max(len(seqs[i]) for i in idx)
            obs = np.zeros((len(idx), L), dtype=np.int64)
            mask = np.zeros((len(idx), L), dtype=bool)
            for r, i in enumerate(idx):
                obs[r, :len(seqs[i])] = [self.tix[t] for t in seqs[i]]
                mask[r, :len(seqs[i])] = True
            self.batches.append((idx, obs, mask))
        self.ntok = sum(len(s) for s in seqs)
        self.freq = np.zeros(len(self.vocab))
        for s in seqs:
            for t in s:
                self.freq[self.tix[t]] += 1

    def init_B(self):
        B = np.zeros((self.K, len(self.vocab)))
        for r, cols in self.role_cols.items():
            M = self.rng.gamma(1.0, size=(self.K, len(cols))) * (self.freq[cols] + 1.0)[None, :]
            B[:, cols] = M / M.sum(1, keepdims=True)
        return B

    def normalise(self, C, floor=1e-3):
        B = np.zeros_like(C)
        for r, cols in self.role_cols.items():
            M = C[:, cols] + floor
            B[:, cols] = M / M.sum(1, keepdims=True)
        return B

    def estep(self, B, beta=1.0, want_gamma=False):
        K = self.K
        T = self.T if beta == 1.0 else self._temper(self.T, beta)
        A2 = self.A2 if beta == 1.0 else self._temper(self.A2, beta)
        Tb = np.ascontiguousarray(T.transpose(1, 0, 2))          # [b, a, c]
        Tbc = np.ascontiguousarray(T.transpose(1, 2, 0))         # [b, c, a]
        C = np.zeros((len(self.vocab), K))
        ll = 0.0
        gammas = {}
        for idx, obs, mask in self.batches:
            n, L = obs.shape
            Bo = B.T[obs]                                        # [n, L, K]
            alphas = [None] * L
            a1 = self.pi[None, :] * Bo[:, 0]
            s = a1.sum(1)
            ll += np.log2(s).sum()
            a1 /= s[:, None]
            alphas[0] = a1
            scales = np.ones((n, L))
            if L > 1:
                a2 = a1[:, :, None] * A2[None] * Bo[:, 1][:, None, :]      # [n, a, b]
                s = a2.sum((1, 2))
                m = mask[:, 1]
                s = np.where(m, s, 1.0)
                a2 = a2 / s[:, None, None]
                ll += np.log2(s[m]).sum()
                scales[:, 1] = s
                alphas[1] = a2
                prev = a2
                for t in range(2, L):
                    # new[n,b,c] = sum_a prev[n,a,b] T[a,b,c] * Bo[n,t,c]
                    pb = prev.transpose(2, 0, 1)                           # [b, n, a]
                    new = np.matmul(pb, Tb).transpose(1, 0, 2) * Bo[:, t][:, None, :]
                    s = new.sum((1, 2))
                    m = mask[:, t]
                    s = np.where(m, s, 1.0)
                    new = np.where(m[:, None, None], new / s[:, None, None], prev)
                    ll += np.log2(s[m]).sum()
                    scales[:, t] = s
                    alphas[t] = new
                    prev = new
            # backward
            g = np.zeros((n, L, K))
            if L == 1:
                g[:, 0] = alphas[0]
            else:
                beta_ = np.ones((n, K, K))                                 # over (b, c) at time t
                for t in range(L - 1, 1, -1):
                    m = mask[:, t]
                    post = alphas[t] * beta_
                    gt = post.sum(1)
                    gt /= np.maximum(gt.sum(1, keepdims=True), 1e-300)
                    g[:, t] = np.where(m[:, None], gt, 0.0)
                    # beta_{t-1}[a,b] = sum_c T[a,b,c] Bo[t,c] beta_t[b,c] / scale_t
                    w = (Bo[:, t][:, None, :] * beta_)                     # [n, b, c]
                    nb = np.matmul(w.transpose(1, 0, 2), Tbc).transpose(1, 2, 0)   # [b,n,a] -> [n,a,b]
                    nb = nb / scales[:, t][:, None, None]
                    beta_ = np.where(m[:, None, None], nb, beta_)
                # t = 1: states (a, b)
                m = mask[:, 1]
                post = alphas[1] * beta_
                gt = post.sum(1)
                gt /= np.maximum(gt.sum(1, keepdims=True), 1e-300)
                g[:, 1] = np.where(m[:, None], gt, 0.0)
                # t = 0
                w = (A2[None] * Bo[:, 1][:, None, :] * beta_).sum(2) / scales[:, 1][:, None]   # [n, a]
                b0 = np.where(m[:, None], w, 1.0)
                g0 = alphas[0] * b0
                g0 /= np.maximum(g0.sum(1, keepdims=True), 1e-300)
                g[:, 0] = g0
            np.add.at(C, obs[mask], g[mask])
            if want_gamma:
                for r, i in enumerate(idx):
                    gammas[i] = g[r, mask[r]].argmax(1)
        return ll / self.ntok, C.T, gammas

    @staticmethod
    def _temper(M, beta):
        X = M ** beta
        return X / X.sum(-1, keepdims=True)

    def fit(self, iters=80, anneal=30):
        B = self.init_B()
        last = -1e9
        for it in range(iters):
            beta = 1.0 if it >= anneal else 0.3 + 0.7 * it / anneal
            ll, C, _ = self.estep(B, beta)
            B = self.normalise(C)
            if it > anneal + 5 and abs(ll - last) < 2e-5:
                break
            last = ll
        ll, C, gam = self.estep(B, want_gamma=True)
        return ll, B, gam


def best(seqs, lm, n=4, seed0=0):
    out = None
    for r in range(n):
        em = TrigramEM(seqs, *lm, seed=seed0 + r)
        ll, B, gam = em.fit()
        if out is None or ll > out[0]:
            out = (ll, gam)
    return out


def attack(name, lines, lm, alpha, truth=None, n=4, out=None):
    seg = Segmenter(Counter(w for ln in lines for w in ln), seed=0).run()
    seqs = tokens_from_words(lines, seg)
    ll, gam = best(seqs, lm, n)
    sh = tokens_from_words(shuffle_words_in_lines(lines, random.Random(1)), seg)
    ll_sh, _ = best(sh, lm, n)
    res = dict(ll=ll, ll_shuffled=ll_sh, gain=ll - ll_sh)
    msg = f"{name:44s} LL={ll:.4f} shuf={ll_sh:.4f} gain={ll - ll_sh:+.4f}"
    if truth is not None:
        ok = tot = 0
        # seqs keep only non-empty lines in order; align with lines
        k = 0
        for ln_w, ln_t in zip(lines, truth):
            if not ln_w:
                continue
            d = gam[k]
            k += 1
            j = 0
            for w, chunk in zip(ln_w, ln_t):
                m = 1 if seg.analysis(w) is None else 2
                got = "".join(alpha[x] for x in d[j:j + m])
                j += m
                ok += sum(a == b for a, b in zip(got, chunk))
                tot += max(len(got), len(chunk))
        res["letter_accuracy"] = ok / tot
        msg += f"  ACC={ok / tot:.3f}"
    print(msg, flush=True)
    if out is not None:
        out[name] = res
    return res


def lm_tri(name):
    lines = langs.load(name)
    alpha = langs.alphabet(name)
    return alpha, trigram_lm([ln.replace(" ", "") for ln in lines[:len(lines) // 2]], alpha)


def main():
    part = sys.argv[1] if len(sys.argv) > 1 else "cal"
    out = {}
    names = ["hebrew", "arabic", "latin_pliny", "italian", "german_luther"]
    lms = {n: lm_tri(n) for n in names}
    if part == "cal":
        from b2_power import voynich_inventories
        from b4_multilang import NaibbeXLAny
        U, P, S = voynich_inventories("B")
        for cl in ("hebrew", "arabic", "latin_pliny"):
            lines = langs.load(cl)
            plain = lines[len(lines) // 2:]
            alpha = langs.alphabet(cl)
            for T_, nw in ((6, 22500), (12, 22500), (20, 22500), (6, 11000)):
                if cl != "hebrew" and (T_, nw) not in ((6, 22500), (12, 22500)):
                    continue
                enc = NaibbeXLAny(U, P, S, alpha, T_, seed=T_).encrypt(plain, nw)
                cl_lines = [[w for w, _ in ln] for ln in enc]
                truth = [[c for _, c in ln] for ln in enc]
                attack(f"CIPHER {cl} T={T_} n={nw} vs {cl}", cl_lines, lms[cl][1], alpha, truth, out=out)
                if (T_, nw) == (6, 22500):
                    for wl in names:
                        if wl != cl:
                            attack(f"CIPHER {cl} T={T_} n={nw} vs {wl} (wrong)", cl_lines, lms[wl][1], lms[wl][0], out=out, n=3)
                json.dump(out, open(v.OUT / "b8_trigram_cal.json", "w"), indent=1)
    else:
        loci = v.paragraph_loci(v.load())
        for nm in "BA":
            vl = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and l.lang == nm]
            vl = [ln for ln in vl if ln]
            for wl in names:
                attack(f"Voynich {nm} vs {wl}", vl, lms[wl][1], lms[wl][0], out=out)
                json.dump(out, open(v.OUT / "b8_trigram_vms.json", "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
