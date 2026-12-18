"""E3 - one decay curve for the edge coupling, tested out of sample.

Claim to test: the first glyph of a word is drawn with a preference set by the last glyph of
the word before it, and the strength of that preference is a function of the physical gap
alone.  Models of P(first glyph y | last glyph x, gap g), fitted on within-line pairs with a
certain space and scored on held-out pages (5 folds by page).

The first-glyph distribution itself changes with the gap (wide gaps have their own mix of
initials), which has nothing to do with the previous word.  Every model therefore gets its own
first-glyph distribution per gap fifth, b_k[y], so that only the *link* is compared:

  M0  no link                     softmax(b_k[y])
  M1  constant link               softmax(b_k[y] + phi[x,y])      (what a text-level rule gives)
  M2  exponential decay           softmax(b_k[y] + L(g) phi[x,y]),   L(g) = exp(-(g - 0.2) / g0)
  M2s the same with a logistic step for L(g) (two parameters)
  M4  mixture                     pi(g) C(y | x) + (1 - pi(g)) P_k(y),  pi(g) = min(1, p0 exp(-(g - 0.2) / g0))
      ("a share of the spaces are not word boundaries at all")
  M3  one free table per gap fifth (the ceiling for any gap-only model)

Then, with nothing refitted, the fitted models are applied to three kinds of pair they never
saw: pairs across an uncertain space (gap below the range), across a drawing (gap far above
it) and across a line break (no gap at all).  Score there: the bits that the true x adds over
an x drawn at random, log2 P(y | x, g) - log2 sum_x' p(x') P(y | x', g).
"""
import gzip
import json
from collections import Counter, defaultdict

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

import voynich as v
from gapdata import SP

rng = np.random.default_rng(33)
G_REF = 0.2
RIDGE = 2.0
NB = 5


def all_pairs():
    """Every adjacent paragraph pair with its kind: certain / uncertain (same line, with gap),
    drawing (same line, across a drawing, with gap), line (across a line break, no gap)."""
    d = json.load(gzip.open(SP))
    groups, pages = d["groups"], d["pages"]
    loci = {(l.page, str(l.num)): l for l in v.load()}
    toks = d["tokens"]
    out = []
    for a, b in zip(toks, toks[1:]):
        if a["page"] != b["page"] or not a["locus_type"].startswith("P") or not b["locus_type"].startswith("P"):
            continue
        l = loci.get((a["page"], a["locus"]))
        wa, wb = a["text"].lower(), b["text"].lower()
        if l is None or l.lang not in "AB" or not (wa.isalpha() and wb.isalpha()):
            continue
        x, y = v.recode(wa, "cuva")[-1], v.recode(wb, "cuva")[0]
        if a["locus"] != b["locus"]:
            lb = loci.get((b["page"], b["locus"]))
            if a["boundary"] == "END" and lb is not None and not lb.par_start:
                out.append(dict(kind="line", page=a["page"], lang=l.lang, hand=l.hand, gap=np.inf, x=x, y=y, id=b["id"]))
            continue
        ga, gb = groups.get(a["group"]), groups.get(b["group"])
        if not ga or not gb or len(ga["tokens"]) != 1 or len(gb["tokens"]) != 1 or not ga.get("box") or not gb.get("box") or not (a["strict"] and b["strict"]) or a["page"] not in pages:
            continue
        ba, bb = ga["box"], gb["box"]
        h = pages[a["page"]]["median_height"]
        if abs((ba[1] + ba[3]) / 2 - (bb[1] + bb[3]) / 2) > 1.2 * h:
            continue
        gap = (bb[0] - ba[2]) / h
        kind = {"certain": "certain", "uncertain": "uncertain", "intrusion_aligned": "drawing"}.get(a["boundary"])
        if kind is None or gap < -0.5 or (kind != "drawing" and gap > 2.5):
            continue
        out.append(dict(kind=kind, page=a["page"], lang=l.lang, hand=l.hand, gap=gap, x=x, y=y, id=b["id"]))
    return out


class Coder:
    def __init__(self, rows, min_count=25):
        cx, cy = Counter(r["x"] for r in rows), Counter(r["y"] for r in rows)
        self.xs = sorted(g for g, c in cx.items() if c >= min_count) + ["*"]
        self.ys = sorted(g for g, c in cy.items() if c >= min_count) + ["*"]
        self.ix = {g: k for k, g in enumerate(self.xs)}
        self.iy = {g: k for k, g in enumerate(self.ys)}

    def code(self, rows):
        x = np.array([self.ix.get(r["x"], len(self.xs) - 1) for r in rows])
        y = np.array([self.iy.get(r["y"], len(self.ys) - 1) for r in rows])
        g = np.array([r["gap"] for r in rows], float)
        return x, y, g


def band(g, edges):
    """gap fifth of each pair; pairs without a gap (line breaks) go to the widest fifth."""
    return np.where(np.isfinite(g), np.searchsorted(edges, np.where(np.isfinite(g), g, 0.0)), len(edges))


def strength(kind, g, th):
    """L(g); pairs without a gap get 0 (decay, step) or 1 (constant)."""
    fin = np.isfinite(g)
    gg = np.where(fin, g, 0.0)
    if kind == "exp":
        return np.where(fin, np.exp(-(gg - G_REF) / np.exp(th[0])), 0.0)
    if kind == "step":
        return np.where(fin, 1.0 / (1.0 + np.exp((gg - th[0]) / np.exp(th[1]))), 0.0)
    if kind == "const":
        return np.ones_like(gg)
    if kind == "none":
        return np.zeros_like(gg)
    raise ValueError(kind)


def fit_tilt(x, y, g, k, nx, ny, kind):
    """P(y | x, g) = softmax_y(b[k, y] + L(g) phi[x, y]); ridge on phi; L-BFGS with analytic
    gradient for b and phi, numerical differences for the one or two strength parameters."""
    nth = {"exp": 1, "step": 2, "const": 0, "none": 0}[kind]
    th0 = {"exp": [np.log(0.3)], "step": [0.45, np.log(0.1)], "const": [], "none": []}[kind]
    Y = np.zeros((len(y), ny))
    Y[np.arange(len(y)), y] = 1.0
    use_phi = kind != "none"

    def unpack(p):
        return p[:NB * ny].reshape(NB, ny), p[NB * ny:NB * ny + nx * ny].reshape(nx, ny), p[NB * ny + nx * ny:]

    def nll(p, grad=True):
        b, phi, th = unpack(p)
        L = strength(kind, g, th)
        z = b[k] + L[:, None] * phi[x]
        lse = logsumexp(z, axis=1)
        val = -(z[np.arange(len(y)), y] - lse).sum() + RIDGE * (phi ** 2).sum()
        if not grad:
            return val
        R = Y - np.exp(z - lse[:, None])
        gb = np.zeros((NB, ny))
        np.add.at(gb, k, -R)
        gphi = np.zeros((nx, ny))
        if use_phi:
            np.add.at(gphi, x, -(L[:, None] * R))
        gphi += 2 * RIDGE * phi
        gth = np.zeros(nth)
        for j in range(nth):
            e = np.zeros(nth)
            e[j] = 1e-4
            gth[j] = (nll(np.r_[b.ravel(), phi.ravel(), th + e], False) - nll(np.r_[b.ravel(), phi.ravel(), th - e], False)) / 2e-4
        return val, np.r_[gb.ravel(), gphi.ravel(), gth]

    b0 = np.log(np.bincount(y, minlength=ny) + 1.0)
    p0 = np.r_[np.tile(b0, NB), np.zeros(nx * ny), th0]
    r = minimize(nll, p0, jac=True, method="L-BFGS-B", options=dict(maxiter=500))
    b, phi, th = unpack(r.x)
    return dict(kind=kind, b=b, phi=phi, th=th)


def logits_all_x(m, g, k):
    """A[i, x', y] = b[k_i, y] + L(g_i) phi[x', y]."""
    L = strength(m["kind"], g, m["th"])
    return L[:, None, None] * m["phi"][None, :, :] + m["b"][k][:, None, :]


def ll_tilt(m, x, y, g, k):
    L = strength(m["kind"], g, m["th"])
    z = m["b"][k] + L[:, None] * m["phi"][x]
    return (z[np.arange(len(y)), y] - logsumexp(z, axis=1)) / np.log(2)


def info_tilt(m, x, y, g, k, px):
    """bits that the true x adds over an x drawn from the training marginal."""
    A = logits_all_x(m, g, k)
    lp = A[np.arange(len(y)), :, y] - logsumexp(A, axis=2)
    marg = logsumexp(lp + np.log(px + 1e-12)[None, :], axis=1)
    return (lp[np.arange(len(y)), x] - marg) / np.log(2)


def expected_info_tilt(m, g, k, px):
    """the mutual information between x and y that the fitted model implies at each gap."""
    A = logits_all_x(m, g, k)
    P = np.exp(A - logsumexp(A, axis=2, keepdims=True))
    marg = (px[None, :, None] * P).sum(axis=1)
    return (px[None, :, None] * P * (np.log(P + 1e-300) - np.log(marg + 1e-300)[:, None, :])).sum(axis=(1, 2)) / np.log(2)


def fit_mixture(x, y, g, k, nx, ny, iters=60):
    P0 = np.ones((NB, ny))
    np.add.at(P0, (k, y), 1.0)
    P0 /= P0.sum(axis=1, keepdims=True)
    C = np.ones((nx, ny))
    np.add.at(C, (x, y), 1.0)
    C /= C.sum(axis=1, keepdims=True)
    p0, g0 = 0.8, 0.3
    pi = lambda p0_, g0_: np.clip(p0_ * np.exp(-(g - G_REF) / g0_), 1e-6, 1 - 1e-6)
    for _ in range(iters):
        w = pi(p0, g0)
        a, b = w * C[x, y], (1 - w) * P0[k, y]
        z = a / (a + b)
        C = np.full((nx, ny), 0.5)
        np.add.at(C, (x, y), z)
        C /= C.sum(axis=1, keepdims=True)
        P0 = np.full((NB, ny), 0.5)
        np.add.at(P0, (k, y), 1 - z)
        P0 /= P0.sum(axis=1, keepdims=True)
        f = lambda q: -(z * np.log(pi(q[0], np.exp(q[1]))) + (1 - z) * np.log(1 - pi(q[0], np.exp(q[1])))).sum()
        r = minimize(f, [p0, np.log(g0)], method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-3))
        p0, g0 = float(np.clip(r.x[0], 0.01, 5.0)), float(np.exp(r.x[1]))
    return dict(C=C, P0=P0, p0=p0, g0=g0)


def ll_mixture(m, x, y, g, k):
    fin = np.isfinite(g)
    w = np.where(fin, np.clip(m["p0"] * np.exp(-(np.where(fin, g, 0.0) - G_REF) / m["g0"]), 0.0, 1 - 1e-6), 0.0)
    return np.log2(w * m["C"][x, y] + (1 - w) * m["P0"][k, y])


def fit_free(x, y, k, nx, ny):
    T = np.full((NB, nx, ny), 0.5)
    np.add.at(T, (k, x, y), 1.0)
    return T / T.sum(axis=2, keepdims=True)


def fit_all(x, y, g, k, nx, ny):
    return dict(M0=fit_tilt(x, y, g, k, nx, ny, "none"), M1=fit_tilt(x, y, g, k, nx, ny, "const"), M2=fit_tilt(x, y, g, k, nx, ny, "exp"),
                M2s=fit_tilt(x, y, g, k, nx, ny, "step"), M4=fit_mixture(x, y, g, k, nx, ny), M3=fit_free(x, y, k, nx, ny))


def score(m, x, y, g, k):
    return dict(M0=ll_tilt(m["M0"], x, y, g, k), M1=ll_tilt(m["M1"], x, y, g, k), M2=ll_tilt(m["M2"], x, y, g, k), M2s=ll_tilt(m["M2s"], x, y, g, k),
                M4=ll_mixture(m["M4"], x, y, g, k), M3=np.log2(m["M3"][k, x, y]))


def page_ci(d, pages, n=2000):
    idx = defaultdict(list)
    for i, p in enumerate(pages):
        idx[p].append(i)
    pg = sorted(idx)
    sums = np.array([d[idx[p]].sum() for p in pg])
    cnts = np.array([len(idx[p]) for p in pg])
    kk = rng.integers(0, len(pg), (n, len(pg)))
    bs = sums[kk].sum(axis=1) / cnts[kk].sum(axis=1)
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


if __name__ == "__main__":
    rows = all_pairs()
    print("pairs by kind:", Counter(r["kind"] for r in rows))
    out = {}
    subsets = {"A": lambda r: r["lang"] == "A", "B": lambda r: r["lang"] == "B", "scribe1": lambda r: r["hand"] == "1",
               "scribe2": lambda r: r["hand"] == "2", "scribe3": lambda r: r["hand"] == "3"}
    for name, pred in subsets.items():
        R = [r for r in rows if pred(r)]
        tr = [r for r in R if r["kind"] == "certain"]
        cd = Coder(tr)
        nx, ny = len(cd.xs), len(cd.ys)
        x, y, g = cd.code(tr)
        pages = [r["page"] for r in tr]
        fold = {p: j % 5 for j, p in enumerate(sorted(set(pages)))}
        f = np.array([fold[p] for p in pages])
        cv = {mk: np.zeros(len(tr)) for mk in ("M0", "M1", "M2", "M2s", "M4", "M3")}
        for j in range(5):
            edges = np.quantile(g[f != j], [0.2, 0.4, 0.6, 0.8])
            k = band(g, edges)
            m = fit_all(x[f != j], y[f != j], g[f != j], k[f != j], nx, ny)
            for mk, vals in score(m, x[f == j], y[f == j], g[f == j], k[f == j]).items():
                cv[mk][f == j] = vals
        print(f"\n== {name}: {len(tr)} training pairs (certain space), {nx} x {ny} glyph classes; held-out bits per pair over 'no link' [95% page bootstrap]")
        res = dict(n=len(tr), heldout={})
        for mk, label in (("M1", "constant link"), ("M2", "exponential decay (1 parameter)"), ("M2s", "logistic step (2 parameters)"), ("M4", "mixture, share decays"), ("M3", "free table per gap fifth")):
            res["heldout"][mk] = page_ci(cv[mk] - cv["M0"], pages)
            print(f"   {mk:3s} {label:34s} {res['heldout'][mk][0]:+.4f} [{res['heldout'][mk][1]:+.4f}, {res['heldout'][mk][2]:+.4f}]")
        for a_, b_ in (("M2", "M1"), ("M2", "M3"), ("M2", "M4"), ("M2", "M2s")):
            res["heldout"][f"{a_}-{b_}"] = page_ci(cv[a_] - cv[b_], pages)
            print(f"   {a_} minus {b_}: {res['heldout'][f'{a_}-{b_}'][0]:+.4f} [{res['heldout'][f'{a_}-{b_}'][1]:+.4f}, {res['heldout'][f'{a_}-{b_}'][2]:+.4f}]")
        # full fit; decay length with a page bootstrap
        edges = np.quantile(g, [0.2, 0.4, 0.6, 0.8])
        k = band(g, edges)
        full = fit_all(x, y, g, k, nx, ny)
        g0 = float(np.exp(full["M2"]["th"][0]))
        idx = defaultdict(list)
        for i, p in enumerate(pages):
            idx[p].append(i)
        pg = sorted(idx)
        bs = []
        for _ in range(40):
            ii = np.concatenate([idx[pg[j]] for j in rng.integers(0, len(pg), len(pg))])
            bs.append(float(np.exp(fit_tilt(x[ii], y[ii], g[ii], k[ii], nx, ny, "exp")["th"][0])))
        res.update(g0=g0, g0_ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], mixture=dict(p0=full["M4"]["p0"], g0=full["M4"]["g0"]),
                   step=dict(mid=float(full["M2s"]["th"][0]), width=float(np.exp(full["M2s"]["th"][1]))))
        print(f"   decay length g0 = {g0:.3f} box heights [{res['g0_ci'][0]:.3f}, {res['g0_ci'][1]:.3f}] (strength halves every {g0 * np.log(2):.3f}); "
              f"mixture: coupled share {full['M4']['p0']:.2f} at gap {G_REF}, decay {full['M4']['g0']:.3f}; step: midpoint {full['M2s']['th'][0]:.2f}, width {np.exp(full['M2s']['th'][1]):.3f}")
        dec = np.searchsorted(np.quantile(g, np.linspace(0.1, 0.9, 9)), g)
        res["by_decile"] = [dict(gap=float(np.median(g[dec == j])), M1=float((cv["M1"] - cv["M0"])[dec == j].mean()), M2=float((cv["M2"] - cv["M0"])[dec == j].mean()),
                                 M3=float((cv["M3"] - cv["M0"])[dec == j].mean())) for j in range(10)]
        print("   held-out bits over 'no link' by gap decile  gap: " + " ".join(f"{r_['gap']:.2f}" for r_ in res["by_decile"]))
        for mk in ("M1", "M2", "M3"):
            print(f"                                               {mk}: " + " ".join(f"{r_[mk]:+.3f}" for r_ in res["by_decile"]))
        # pairs the models never saw
        px = np.bincount(x, minlength=nx) / len(x)
        res["extrapolation"] = {}
        for kind in ("certain", "uncertain", "drawing", "line"):
            E = [r for r in R if r["kind"] == kind]
            if len(E) < 50:
                continue
            ex, ey, eg = cd.code(E)
            ek = band(eg, edges)
            ep = [r["page"] for r in E]
            c_ = page_ci(info_tilt(full["M1"], ex, ey, eg, ek, px), ep)
            d_ = page_ci(info_tilt(full["M2"], ex, ey, eg, ek, px), ep)
            pred = float(np.mean(expected_info_tilt(full["M2"], eg, ek, px)))
            res["extrapolation"][kind] = dict(n=len(E), median_gap=float(np.median(eg)), constant=list(c_), decay=list(d_), decay_predicted=pred)
            print(f"   pairs across a {kind:9s} n={len(E):5d} median gap {np.median(eg):5.2f}: bits the previous last glyph adds: constant table {c_[0]:+.4f} [{c_[1]:+.4f}, {c_[2]:+.4f}]; "
                  f"decay model realised {d_[0]:+.4f} [{d_[1]:+.4f}, {d_[2]:+.4f}], predicted from the gaps alone {pred:+.4f}" + ("  (in sample)" if kind == "certain" else ""))
        out[name] = res
        json.dump(out, open(v.OUT / "e3_decay_law.json", "w"), indent=1, default=float)
