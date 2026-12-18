"""E6 - how strong is the link between words in each physical context, with composition held out.

Why this script exists.  The mutual information between the last glyph of a word (x) and the
first glyph of the next (y) falls steeply with the gap.  But mutual information depends on two
things: how strongly x and y are associated, and which glyphs are present.  The mix of last
and first glyphs changes with the gap (wide gaps precede o-, ch- and sh-words), so a fall of
the mutual information does not by itself show that the *association* weakens.

Model.  Step 1: one association table phi[x, y] for the dialect, fitted on all within-line
pairs with a certain space, each gap fifth having its own first-glyph distribution:

        P(y | x, c) = softmax_y( b_c[y] + phi[x, y] )

Step 2: phi is held fixed and every context c gets its own first-glyph distribution b_c[y] and
one number lambda_c, the strength of the association there:

        P(y | x, c) = softmax_y( b_c[y] + lambda_c * phi[x, y] )

lambda_c = 1: the average within-line association; 0: no link at all.  Odds ratios do not
depend on the glyph mix, so lambda_c is a composition-free measure of the link.

Contexts: the five gap fifths of pairs with a certain space; uncertain spaces; pairs across a
drawing; pairs across a line break; and (taken out of their gap fifth) pairs that straddle a
pen dip or a downward ink step (E2).  95% intervals: page bootstrap of both steps.

Also printed per context: the measured mutual information, and the mutual information that
the step-1 model (the same association everywhere, only the glyph mix differing) implies.
"""
import json
import sys
from collections import defaultdict

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

import e2b_pen_dips as e2
import e3_decay_law as e3
import voynich as v
from a08_boundary import mi_corrected

rng = np.random.default_rng(66)
RIDGE = 2.0
CTX = ["gap fifth 1 (closest)", "gap fifth 2", "gap fifth 3", "gap fifth 4", "gap fifth 5 (widest)", "uncertain space", "across a drawing",
       "across a line break", "at a pen dip", "at a downward ink step"]


def fit_phi(x, y, c, nx, ny, init=None):
    """step 1 on the within-line pairs (contexts 0..4)."""
    Y = np.zeros((len(y), ny))
    Y[np.arange(len(y)), y] = 1.0

    def nll(p):
        b, phi = p[:5 * ny].reshape(5, ny), p[5 * ny:].reshape(nx, ny)
        z = b[c] + phi[x]
        lse = logsumexp(z, axis=1)
        R = Y - np.exp(z - lse[:, None])
        gb = np.zeros((5, ny))
        np.add.at(gb, c, -R)
        gphi = np.zeros((nx, ny))
        np.add.at(gphi, x, -R)
        return -(z[np.arange(len(y)), y] - lse).sum() + RIDGE * (phi ** 2).sum(), np.r_[gb.ravel(), (gphi + 2 * RIDGE * phi).ravel()]

    if init is None:
        init = np.r_[np.tile(np.log(np.bincount(y, minlength=ny) + 1.0), 5), np.zeros(nx * ny)]
    r = minimize(nll, init, jac=True, method="L-BFGS-B", options=dict(maxiter=500))
    return r.x[5 * ny:].reshape(nx, ny), r.x


def fit_lambda(x, y, phi, ny, lam_fixed=None):
    """step 2 for one context: b (ny) and lambda, phi fixed.  Concave problem."""
    Y = np.zeros((len(y), ny))
    Y[np.arange(len(y)), y] = 1.0
    F = phi[x]

    def nll(p):
        lam = p[ny] if lam_fixed is None else lam_fixed
        z = p[:ny][None, :] + lam * F
        lse = logsumexp(z, axis=1)
        R = Y - np.exp(z - lse[:, None])
        g = np.r_[-R.sum(axis=0), -(F * R).sum()]
        if lam_fixed is not None:
            g[ny] = 0.0
        return -(z[np.arange(len(y)), y] - lse).sum(), g

    r = minimize(nll, np.r_[np.log(np.bincount(y, minlength=ny) + 1.0), 1.0], jac=True, method="L-BFGS-B", options=dict(maxiter=300))
    return (float(r.x[ny]) if lam_fixed is None else lam_fixed), r.x[:ny]


def implied_mi(x, b, lam, phi, nx):
    """mutual information of x and y under softmax(b + lam phi[x]) with the context's own x mix."""
    px = np.bincount(x, minlength=nx) / len(x)
    z = b[None, :] + lam * phi
    P = np.exp(z - logsumexp(z, axis=1, keepdims=True))
    marg = px @ P
    return float((px[:, None] * P * (np.log(P + 1e-300) - np.log(marg + 1e-300)[None, :])).sum() / np.log(2))


def class_log_or(xs, ys):
    """log odds ratio of the two-class rule (last glyph in y,l,d,o  x  first glyph in q,l,d,k,t,r,s,p,f)."""
    fx = np.array([g in "yldo" for g in xs])
    fy = np.array([g in "qldktrspf" for g in ys])
    a, b, c_, d = (fx & fy).sum() + .5, (fx & ~fy).sum() + .5, (~fx & fy).sum() + .5, (~fx & ~fy).sum() + .5
    return float(np.log(a * d / (b * c_)))


def analyse(x, y, ctx, nx, ny, init=None):
    w = ctx < 5
    phi, p = fit_phi(x[w], y[w], ctx[w], nx, ny, init)
    lam = np.full(len(CTX), np.nan)
    for k in range(len(CTX)):
        s = ctx == k
        if s.sum() >= 30:
            lam[k] = fit_lambda(x[s], y[s], phi, ny)[0]
    return lam, phi, p


if __name__ == "__main__":
    rows = e3.all_pairs()
    toks = e2.load_tokens("ink_core")
    res, _ = e2.detrend(toks)
    s_ = e2.steps(toks, res)
    dip, _, _ = e2.events(s_, +1)
    drop, _, _ = e2.events(s_, -1)
    flag = {t["id"]: ("dip" if dip[i] else "drop" if drop[i] else None) for i, t in enumerate(toks)}
    out = {}
    subsets = {"Currier A": lambda r: r["lang"] == "A", "Currier B": lambda r: r["lang"] == "B", "scribe 1": lambda r: r["hand"] == "1",
               "scribe 2": lambda r: r["hand"] == "2", "scribe 3": lambda r: r["hand"] == "3"}
    nboot = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    for name, pred in subsets.items():
        R = [r for r in rows if pred(r)]
        edges = np.quantile([r["gap"] for r in R if r["kind"] == "certain"], [0.2, 0.4, 0.6, 0.8])
        ctx = []
        for r in R:
            if r["kind"] == "certain":
                f = flag.get(r["id"])
                ctx.append(8 if f == "dip" else 9 if f == "drop" else int(np.searchsorted(edges, r["gap"])))
            else:
                ctx.append({"uncertain": 5, "drawing": 6, "line": 7}[r["kind"]])
        ctx = np.array(ctx)
        cd = e3.Coder([r for r in R if r["kind"] == "certain"])
        nx, ny = len(cd.xs), len(cd.ys)
        x, y, _ = cd.code(R)
        xs, ys = np.array([r["x"] for r in R]), np.array([r["y"] for r in R])
        lam, phi, p_full = analyse(x, y, ctx, nx, ny)
        idx = defaultdict(list)
        for i, r in enumerate(R):
            idx[r["page"]].append(i)
        pg = sorted(idx)
        bl, bo = [], []
        for _ in range(nboot):
            ii = np.concatenate([idx[pg[j]] for j in rng.integers(0, len(pg), len(pg))])
            bl.append(analyse(x[ii], y[ii], ctx[ii], nx, ny, init=p_full)[0])
            bo.append([class_log_or(xs[ii][ctx[ii] == k], ys[ii][ctx[ii] == k]) if (ctx[ii] == k).sum() >= 30 else np.nan for k in range(len(CTX))])
        bl, bo = np.array(bl), np.array(bo)
        print(f"\n== {name}: {len(R)} pairs, {nx} x {ny} glyph classes")
        print("   context                       pairs  strength of the link [95%]    two-class rule: log odds ratio [95%]   measured MI   MI implied by one association for all contexts")
        res_ = {}
        for k, lab in enumerate(CTX):
            s = ctx == k
            if s.sum() < 30:
                continue
            lo, hi = np.nanpercentile(bl[:, k], [2.5, 97.5])
            o = class_log_or(xs[s], ys[s])
            olo, ohi = np.nanpercentile(bo[:, k], [2.5, 97.5])
            mi = mi_corrected(list(zip(xs[s], ys[s])))[0]
            b1 = fit_lambda(x[s], y[s], phi, ny, lam_fixed=1.0)[1]
            mi1 = implied_mi(x[s], b1, 1.0, phi, nx)
            res_[lab] = dict(n=int(s.sum()), strength=float(lam[k]), ci=[float(lo), float(hi)], class_log_or=o, class_ci=[float(olo), float(ohi)], mi=float(mi), mi_constant_association=mi1)
            print(f"   {lab:28s} {int(s.sum()):6d}  {lam[k]:+.2f} [{lo:+.2f}, {hi:+.2f}]          {o:+.2f} [{olo:+.2f}, {ohi:+.2f}]                    {mi:+.3f}        {mi1:+.3f}", flush=True)
        out[name] = res_
        json.dump(out, open(v.OUT / "e6_link_strength.json", "w"), indent=1)
