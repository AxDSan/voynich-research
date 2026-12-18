import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""edge review (iii): spatial gap quintiles (real data) and collider null simulation. Read-only w.r.t. analysis/."""
import sys, random
from collections import Counter
import numpy as np
sys.path.insert(0, _ROOT + "/review")
sys.path.insert(0, _ROOT + "/analysis")
import voynich as v
import edge_common as e

loci = v.load()
d = e.spatial_data()
rows = e.gap_pairs(d, loci, lo=-0.5, hi=2.5)
print("trimmed (-0.5,2.5) pairs total:", len(rows), Counter((r["lang"], r["sep"]) for r in rows))
rowsU = e.gap_pairs(d, loci, lo=None, hi=None)
print("untrimmed pairs total:", len(rowsU), Counter((r["lang"], r["sep"]) for r in rowsU))


def quint_report(rs, label):
    cert = [r for r in rs if r["sep"] == "certain"]
    gaps = [r["gap"] for r in cert]
    edges = e.quint_edges(gaps, 5)
    bins = e.bins_by(cert, lambda r: r["gap"], edges)
    print(f"[{label}] certain n={len(cert)} edges={np.round(edges,3).tolist()}")
    for i, sub in enumerate(bins):
        pairs = [(r["a"][-1], r["b"][0]) for r in sub]
        c = e.mi_corrected(*zip(*pairs), nperm=200, seed=2)
        print(f"   Q{i+1} n={len(sub)} MI_corr={c['corr']:.3f} (null sd {c['null_sd']:.4f}) cond={ {k: round(x,3) for k,x in e.cond_stats(pairs).items()} }")
    return cert

B = [r for r in rows if r["lang"] == "B"]
A = [r for r in rows if r["lang"] == "A"]
quint_report(B, "B trimmed")
quint_report(A, "A trimmed")

# Collider null simulation for B: fit additive model gap ~ alpha[final] + beta[initial] + noise on real certain B pairs
Bc = [r for r in B if r["sep"] == "certain"]
finals = sorted({r["a"][-1] for r in Bc}); inits = sorted({r["b"][0] for r in Bc})
fi = {f: i for i, f in enumerate(finals)}; ii = {g: i for i, g in enumerate(inits)}
X = np.zeros((len(Bc), len(finals) + len(inits)))
y = np.array([r["gap"] for r in Bc])
for k, r in enumerate(Bc):
    X[k, fi[r["a"][-1]]] = 1
    X[k, len(finals) + ii[r["b"][0]]] = 1
coef, *_ = np.linalg.lstsq(X, y, rcond=None)
fit = X @ coef
resid = y - fit
r2 = 1 - resid.var() / y.var()
print(f"additive fit on real certain B pairs: R2={r2:.3f}, n={len(Bc)}")
alpha = dict(zip(finals, coef[:len(finals)])); beta = dict(zip(inits, coef[len(finals):]))

# marginals of real pairs
rng = random.Random(7)
fin_pool = [r["a"][-1] for r in Bc]
ini_pool = [r["b"][0] for r in Bc]
res_pool = resid.tolist()

real_pairs = [(r["a"][-1], r["b"][0]) for r in Bc]


def simulate(n, seed, noise_scale=1.0):
    rg = random.Random(seed)
    out = []
    for _ in range(n):
        x = rg.choice(fin_pool); z = rg.choice(ini_pool)  # independent glyph draws
        g = alpha[x] + beta[z] + noise_scale * rg.choice(res_pool)
        out.append((x, z, g))
    return out


# Simulate with same N as real B certain (scaled to match count), and check pipeline output
sim = simulate(len(Bc), seed=11)
sim_gaps = [s[2] for s in sim]
edges_s = e.quint_edges(sim_gaps, 5)
print("SIM independent glyphs, gap=alpha[final]+beta[init]+resid; quintile MI (real pipeline style):")
for i in range(5):
    lo, hi = edges_s[i], edges_s[i + 1]
    sub = [(s[0], s[1]) for s in sim if (lo <= s[2] < hi or (i == 4 and s[2] == hi))]
    c = e.mi_corrected(*zip(*sub), nperm=200, seed=2)
    print(f"   sim Q{i+1} n={len(sub)} MI_corr={c['corr']:.3f} (null sd {c['null_sd']:.4f})")

# Real pipeline for comparison on same real pairs
print("Real-data quintile MI (certain B, trimmed) printed above; compare.")

# Repeat sim 5x to get spread
for s in range(3):
    sim = simulate(len(Bc), seed=100 + s)
    edges_s = e.quint_edges([t[2] for t in sim], 5)
    vals = []
    for i in range(5):
        lo, hi = edges_s[i], edges_s[i + 1]
        sub = [(t[0], t[1]) for t in sim if (lo <= t[2] < hi or (i == 4 and t[2] == hi))]
        vals.append(round(e.mi_corrected(*zip(*sub), nperm=100, seed=2)["corr"], 3))
    print(f"   sim replicate {s}: quintile MI = {vals}")
