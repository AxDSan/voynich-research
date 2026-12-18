import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Pooling decomposition + position-preserving null for gibberish edge MI.
Imports only the copied estimator functions from gibberish_recompute.py (no main run there).
Pooled MI - sum_k w_k MI_k = I(X;W)+I(Y;W)-I(XY;W), W = writer label, w_k = n_k/N (exact plug-in identity).
"""
import math, random, sys
from collections import Counter
sys.path.insert(0, _ROOT + "/review")
import numpy as np
from gibberish_recompute import load_docs, doc_counts, measure_from, mi_counts, H, VOW

vowel = lambda c: c in VOW


def mix_terms(per_writer_pairs):
    """Given list of Counter((x,y)->count) per writer, return dict with pooled MI, weighted per-writer MI, mixing term."""
    N = sum(sum(c.values()) for c in per_writer_pairs)
    pooled = Counter()
    for c in per_writer_pairs:
        pooled.update(c)
    pooled_mi = mi_counts(pooled)
    wmi = 0.0
    for c in per_writer_pairs:
        n = sum(c.values())
        if n:
            wmi += n / N * mi_counts(c)
    # mixing identity pieces: joint over (X,Y,W)
    XW, YW, XYW = Counter(), Counter(), Counter()
    X, Y, XY = Counter(), Counter(), Counter()
    for k, c in enumerate(per_writer_pairs):
        for (x, y), v in c.items():
            XW[(x, k)] += v; YW[(y, k)] += v; XYW[((x, y), k)] += v
            X[x] += v; Y[y] += v; XY[(x, y)] += v
    W = Counter()
    for k, c in enumerate(per_writer_pairs):
        W[k] = sum(c.values())
    IXW = H(X) + H(W) - H(XW)
    IYW = H(Y) + H(W) - H(YW)
    IXYW = H(XY) + H(W) - H(XYW)
    mix = IXW + IYW - IXYW
    return dict(pooled=pooled_mi, wmean=wmi, gap=pooled_mi - wmi, mix_identity=mix)


def per_writer_counts(docs, nshuf, rng, mode):
    """Return obs counts per writer and list of shuffled per-writer-count-lists."""
    obs = [doc_counts(d, vowel)[0] for d in docs]
    shufs = []
    for _ in range(nshuf):
        if mode == "within_line":
            sd = [[rng.sample(ln, len(ln)) for ln in d] for d in docs]
        else:  # interior-only: first and last word fixed, interior permuted
            sd = []
            for d in docs:
                nd = []
                for ln in d:
                    if len(ln) <= 3:
                        nd.append(ln); continue
                    inner = ln[1:-1]
                    rng.shuffle(inner)
                    nd.append([ln[0]] + inner + [ln[-1]])
                sd.append(nd)
        shufs.append([doc_counts(d, vowel)[0] for d in sd])
    return obs, shufs


if __name__ == "__main__":
    docs_map = load_docs()
    names = list(docs_map)
    docs = [docs_map[k] for k in names]
    rng = random.Random(12345)
    NSH = 200

    # Per-writer observed MI (raw) and n_pairs
    print("== per-writer observed (raw plug-in MI) ==")
    obs_all, shuf_within = per_writer_counts(docs, NSH, rng, "within_line")
    obs_int_dummy, shuf_int = per_writer_counts(docs, NSH, rng, "interior")

    rows = []
    for i, k in enumerate(names):
        n = sum(obs_all[i].values())
        if n < 80:
            continue
        mw = np.array([mi_counts(s[i]) for s in shuf_within])
        mi_ = np.array([mi_counts(s[i]) for s in shuf_int])
        mo = mi_counts(obs_all[i])
        rows.append((k, n, mo, mw.mean(), mo - mw.mean(), (mo - mw.mean()) / mw.std(), mi_.mean(), mo - mi_.mean()))
    print(f"{'doc':8}{'n':>5}{'MI_obs':>9}{'shuf_w':>9}{'exc_w':>9}{'z_w':>7}{'shuf_int':>10}{'exc_int':>9}")
    for r in rows:
        print(f"{r[0]:8}{r[1]:5d}{r[2]:9.4f}{r[3]:9.4f}{r[4]:9.4f}{r[5]:7.2f}{r[6]:10.4f}{r[7]:9.4f}")
    exc = np.array([r[4] for r in rows]); exc_int = np.array([r[7] for r in rows])
    w = np.array([r[1] for r in rows], float)
    print(f"per-writer n={len(rows)}  MI_obs raw mean={np.mean([r[2] for r in rows]):.4f}  pair-weighted={np.sum(w*[r[2] for r in rows])/w.sum():.4f}")
    print(f"per-writer excess (within-line): unweighted mean={exc.mean():.4f} median={np.median(exc):.4f} pos={int((exc>0).sum())}/{len(exc)}  pair-weighted={np.sum(w*exc)/w.sum():.4f}")
    print(f"per-writer excess (interior-null): unweighted mean={exc_int.mean():.4f} pos={int((exc_int>0).sum())}/{len(exc_int)}  pair-weighted={np.sum(w*exc_int)/w.sum():.4f}")
    from math import comb
    k_pos = int((exc > 0).sum()); nn = len(exc)
    p_two = min(1.0, 2 * sum(comb(nn, j) for j in range(k_pos, nn + 1)) / 2 ** nn)
    print(f"sign test (within-line excess>0): {k_pos}/{nn}, two-sided p={p_two:.2e}")

    # Pooled observed vs shuffled decomposition
    print("== pooled vs per-writer decomposition (within-line null, same draws) ==")
    kept = [i for i, k in enumerate(names) if sum(obs_all[i].values()) >= 80]
    obs_c = [obs_all[i] for i in kept]
    m_obs = mix_terms(obs_c)
    print(f"obs: pooled={m_obs['pooled']:.6f}  wmean={m_obs['wmean']:.6f}  gap={m_obs['gap']:.6f}  mixing I(X;W)+I(Y;W)-I(XY;W)={m_obs['mix_identity']:.6f}")
    gaps, mixes, pools, wmeans = [], [], [], []
    for s in shuf_within:
        m = mix_terms([s[i] for i in kept])
        gaps.append(m['gap']); mixes.append(m['mix_identity']); pools.append(m['pooled']); wmeans.append(m['wmean'])
    print(f"shuf (within-line, n={NSH}): pooled={np.mean(pools):.6f}  wmean={np.mean(wmeans):.6f}  gap={np.mean(gaps):.6f}  mixing={np.mean(mixes):.6f}  (sd gap={np.std(gaps):.6f})")
    gaps_i, mixes_i, pools_i, wmeans_i = [], [], [], []
    for s in shuf_int:
        m = mix_terms([s[i] for i in kept])
        gaps_i.append(m['gap']); mixes_i.append(m['mix_identity']); pools_i.append(m['pooled']); wmeans_i.append(m['wmean'])
    print(f"shuf (interior-null, n={NSH}): pooled={np.mean(pools_i):.6f}  wmean={np.mean(wmeans_i):.6f}  gap={np.mean(gaps_i):.6f}  mixing={np.mean(mixes_i):.6f}")
    print(f"pooled excess (within-line) = {m_obs['pooled'] - np.mean(pools):.6f};  wmean per-writer excess (within-line) = {m_obs['wmean'] - np.mean(wmeans):.6f}")
    print(f"pooled excess (interior-null) = {m_obs['pooled'] - np.mean(pools_i):.6f};  wmean excess (interior-null) = {m_obs['wmean'] - np.mean(wmeans_i):.6f}")
    print(f"identity check obs |gap - mixing| = {abs(m_obs['gap']-m_obs['mix_identity']):.2e}")
