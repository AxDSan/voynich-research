"""B1/S2 - EM decipherment of a homophonic token stream against a fixed letter n-gram model.

Hidden state per token = one plaintext letter (alphabet of the candidate language, spaces
removed); transitions are FIXED to the language's letter bigram model; emissions
P(token | letter, role) are learned by EM with deterministic annealing and random restarts.
A token is a (role, string) pair: role in {U, P, S} (unigram word / prefix / suffix) comes from
the stage-1 segmentation, and emissions are normalised within each role.

score = log-likelihood per token (bits).  The scale of 'success' is calibrated by running the
identical procedure on (a) genuine Naibbe ciphertexts with known plaintext, (b) the same token
stream with the tokens shuffled inside every line.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np


def bigram_lm(text_lines: list[str], alphabet: str, add=0.5):
    """Letter bigram model over lines of space-free text. Returns (pi, A)."""
    K = len(alphabet)
    ix = {c: i for i, c in enumerate(alphabet)}
    A = np.full((K, K), add)
    pi = np.full(K, add)
    for ln in text_lines:
        s = [ix[c] for c in ln if c in ix]
        if not s:
            continue
        pi[s[0]] += 1
        for a, b in zip(s, s[1:]):
            A[a, b] += 1
    uni = A.sum(1) + pi
    return uni / uni.sum(), A / A.sum(1, keepdims=True)


class EMDecipher:
    def __init__(self, seqs: list[list[tuple[str, str]]], pi: np.ndarray, A: np.ndarray, seed=0, allowed=None):
        """seqs: list of lines, each a list of (role, string) tokens.
        allowed: optional callable (state_index, token) -> bool restricting emissions."""
        self.rng = np.random.default_rng(seed)
        self.K = len(pi)
        self.pi, self.A = pi, A
        self._allowed_fn = allowed
        self.vocab = sorted({t for s in seqs for t in s})
        self.tix = {t: i for i, t in enumerate(self.vocab)}
        self.roles = sorted({r for r, _ in self.vocab})
        self.role_cols = {r: np.array([i for i, t in enumerate(self.vocab) if t[0] == r]) for r in self.roles}
        N, T = len(seqs), max(len(s) for s in seqs)
        self.obs = np.zeros((N, T), dtype=np.int64)
        self.mask = np.zeros((N, T), dtype=bool)
        for i, s in enumerate(seqs):
            self.obs[i, :len(s)] = [self.tix[t] for t in s]
            self.mask[i, :len(s)] = True
        self.ntok = int(self.mask.sum())
        cnt = np.bincount(self.obs[self.mask], minlength=len(self.vocab)).astype(float)
        self.tok_freq = cnt
        self.allow = None
        if allowed is not None:
            self.allow = np.array([[1.0 if allowed(k, t) else 0.0 for t in self.vocab] for k in range(self.K)])

    def init_B(self, noise=1.0):
        V = len(self.vocab)
        B = np.zeros((self.K, V))
        for r, cols in self.role_cols.items():
            f = self.tok_freq[cols] + 1.0
            M = self.rng.gamma(noise, size=(self.K, len(cols))) * f[None, :]
            if self.allow is not None:
                M = M * self.allow[:, cols] + 1e-300
            B[:, cols] = M / M.sum(1, keepdims=True)
        return B

    def normalise(self, C, floor=1e-3):
        B = np.zeros_like(C)
        for r, cols in self.role_cols.items():
            M = C[:, cols] + floor
            if self.allow is not None:
                M = M * self.allow[:, cols] + 1e-300
            B[:, cols] = M / M.sum(1, keepdims=True)
        return B

    def estep(self, B, beta=1.0):
        """Returns (loglik_bits_per_token, expected counts [K,V], gamma [N,T,K])."""
        N, T = self.obs.shape
        K = self.K
        A = self.A if beta == 1.0 else self._temper(self.A, beta)
        Bo = B.T[self.obs]                       # [N,T,K]
        alpha = np.zeros((N, T, K))
        scale = np.ones((N, T))
        a = self.pi[None, :] * Bo[:, 0]
        s = a.sum(1)
        alpha[:, 0] = a / s[:, None]
        scale[:, 0] = s
        for t in range(1, T):
            a = (alpha[:, t - 1] @ A) * Bo[:, t]
            s = a.sum(1)
            m = self.mask[:, t]
            s = np.where(m, s, 1.0)
            a = np.where(m[:, None], a / s[:, None], alpha[:, t - 1])
            alpha[:, t] = a
            scale[:, t] = s
        beta_ = np.ones((N, K))
        gamma = np.zeros((N, T, K))
        for t in range(T - 1, -1, -1):
            g = alpha[:, t] * beta_
            g /= g.sum(1, keepdims=True)
            gamma[:, t] = g
            if t > 0:
                m = self.mask[:, t]
                nb = (A @ (Bo[:, t] * beta_).T).T / scale[:, t][:, None]
                beta_ = np.where(m[:, None], nb, beta_)
        ll = float(np.log2(scale[self.mask]).sum()) / self.ntok
        C = np.zeros((len(self.vocab), K))
        np.add.at(C, self.obs[self.mask], gamma[self.mask])
        return ll, C.T, gamma

    @staticmethod
    def _temper(A, beta):
        M = A ** beta
        return M / M.sum(1, keepdims=True)

    def fit(self, iters=120, anneal=40, noise=1.0, B0=None, verbose=False):
        B = self.init_B(noise) if B0 is None else B0
        ll = -1e9
        for it in range(iters):
            beta = 1.0 if it >= anneal else 0.3 + 0.7 * it / anneal
            ll_new, C, _ = self.estep(B, beta)
            B = self.normalise(C)
            if verbose and it % 20 == 0:
                print(f"     it {it:3d} beta={beta:.2f} ll={ll_new:.4f}")
            if it > anneal + 5 and abs(ll_new - ll) < 1e-5:
                break
            ll = ll_new
        ll, C, gamma = self.estep(B)
        return ll, B, gamma

    def decode(self, gamma):
        """argmax letter per token, as list of lists of state indices."""
        return [list(gamma[i, self.mask[i]].argmax(1)) for i in range(self.obs.shape[0])]

    def hard_map(self, B):
        """token -> most probable letter index using posterior P(letter | token)."""
        post = B * self.pi[:, None]
        return {t: int(post[:, i].argmax()) for t, i in self.tix.items()}


def restarts(seqs, pi, A, n=10, iters=120, verbose=False, seed0=0, allowed=None):
    best = None
    lls = []
    for r in range(n):
        em = EMDecipher(seqs, pi, A, seed=seed0 + r, allowed=allowed)
        ll, B, gamma = em.fit(iters=iters)
        lls.append(ll)
        if verbose:
            print(f"   restart {r}: ll={ll:.4f} bits/token")
        if best is None or ll > best[0]:
            best = (ll, B, gamma, em)
    return best, lls
