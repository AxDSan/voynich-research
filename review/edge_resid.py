import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""edge review: recompute a16b residualised-gap sextiles (additive final+initial+page model, OLS).
Read-only w.r.t. analysis/. Uses edge_common helpers."""
import sys
import numpy as np
sys.path.insert(0, _ROOT + "/review")
sys.path.insert(0, _ROOT + "/analysis")
import voynich as v
import edge_common as e

loci_list = v.load()
d = e.spatial_data()
P = e.gap_pairs(d, loci_list)  # trimmed (-0.5, 2.5), same filters as gapdata.pairs()
B = [r for r in P if r["lang"] == "B" and r["sep"] == "certain"]
print("B certain pairs:", len(B))

def design(rows):
    fins = sorted({r["a"][-1] for r in rows}); inis = sorted({r["b"][0] for r in rows})
    pages = sorted({r["page"] for r in rows})
    fi = {g: i for i, g in enumerate(fins)}; ii = {g: i for i, g in enumerate(inis)}; pi = {p: i for i, p in enumerate(pages)}
    X = np.zeros((len(rows), len(fins) + len(inis) + len(pages)))
    for k, r in enumerate(rows):
        X[k, fi[r["a"][-1]]] = 1
        X[k, len(fins) + ii[r["b"][0]]] = 1
        X[k, len(fins) + len(inis) + pi[r["page"]]] = 1
    return X

def run(fit_rows, label):
    X = design(fit_rows)
    y = np.array([r["gap"] for r in fit_rows])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res_fit = y - X @ beta
    r2 = 1 - res_fit.var() / y.var()
    print(f"\n[{label}] fit n={len(fit_rows)} additive R2={r2:.3f}")
    # residual bins on words >= 3 glyphs (a16b spec), and all
    for minlen in (1, 3):
        R = [r for r in fit_rows if len(r["a"]) >= minlen and len(r["b"]) >= minlen]
        Xr = design(R) if False else None
        yr = np.array([r["gap"] for r in R])
        # predict residual from the fitted coefficients (same dictionary indexing)
        fins = sorted({r["a"][-1] for r in fit_rows}); inis = sorted({r["b"][0] for r in fit_rows})
        pages = sorted({r["page"] for r in fit_rows})
        fi = {g: i for i, g in enumerate(fins)}; ii = {g: i for i, g in enumerate(inis)}; pi = {p: i for i, p in enumerate(pages)}
        pred = np.array([beta[fi[r["a"][-1]]] + beta[len(fins) + ii[r["b"][0]]] + beta[len(fins) + len(inis) + pi[r["page"]]] for r in R])
        resid = yr - pred
        qs = np.quantile(resid, np.linspace(0, 1, 7))
        out = []
        for i in range(6):
            sub = [r for r, z in zip(R, resid) if qs[i] <= z < qs[i + 1] or (i == 5 and z == qs[6])]
            c = e.mic([(r["a"][-1], r["b"][0]) for r in sub])
            out.append(c["corr"])
        print(f"   words>={minlen}: n={len(R)} residual sextile MI_corr = " + " ".join(f"{x:.3f}" for x in out))

run(B, "B certain, all words")
run([r for r in B if len(r["a"]) >= 3 and len(r["b"]) >= 3], "B certain, words>=3 fit")
