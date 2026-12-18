"""E2b - does the edge coupling reset when the scribe recharges the pen?

Prediction written before the data were looked at.  If the link between the end of one word
and the start of the next belongs to the *flow of writing* (a temporal, motor habit), a pause
to dip the quill should weaken it, at equal gap width.  If it belongs to what the scribe *sees*
next to the pen (a spatial habit), a dip should make no difference once the gap is held fixed.
A text copied from an exemplar predicts neither a gap effect nor a dip effect.

Steps
  1. contrast c = (parchment - ink core) / parchment per word (e2a), minus a smooth quadratic
     page trend (fading, lighting) and minus the effect of the word's glyph composition and
     length (words with loops look darker);
  2. is there a pen-charge signal at all?  A charge cycle is a sawtooth: slow fade, abrupt
     jump.  Selection-free test: skewness and tail asymmetry of the word-to-word increments;
  3. dips = abrupt upward steps of the two-word median; 'drops' = the mirror image (placebo);
  4. where dips fall (line start, after a drawing, by gap width);
  5. edge coupling of pairs that straddle a dip against pairs that do not, at equal gap:
     (a) mean pointwise mutual information under the dialect's own pair table, cross-fitted
         by page ("how well does this pair follow the usual pattern");
     (b) shuffle-corrected MI of the dip pairs against gap-matched samples of the others;
  6. first glyph of the word written right after a dip.
"""
import gzip
import json
import math
import random
import sys
from collections import Counter, defaultdict

import numpy as np

import voynich as v
from a08_boundary import mi_counts

random.seed(22)
rng = np.random.default_rng(22)
SP = v.ROOT / "external/voynich-spatial/vms-spatial/data/manuscript/spatial_review.json.gz"
K = 2                      # window of the step statistic (words on each side)
THETA = 2.0                # dip threshold in robust SDs of the step statistic


def load_tokens(measure="ink_core"):
    """Paragraph tokens in stream order with contrast, gap to the previous token and context."""
    ink = json.load(gzip.open(v.OUT / "e2_ink_darkness.json.gz"))
    rec = {}
    for i, (a, b) in enumerate(zip(ink["id_first"], ink["id_last"])):
        if a != b or ink["paint"][i] > 0.05:
            continue
        bg = ink["bg"][i]
        rec[a] = dict(c=(bg - ink[measure][i]) / bg, sw=ink["sw"][i], xc=(ink["x0"][i] + ink["x1"][i]) / 2 / ink["H_img"][i], line=ink["line"][i])
    d = json.load(gzip.open(SP))
    groups, pages = d["groups"], d["pages"]
    loci = {(l.page, str(l.num)): l for l in v.load()}
    toks = []
    prev = None
    for t in d["tokens"]:
        l = loci.get((t["page"], t["locus"]))
        if l is None or not t["locus_type"].startswith("P") or l.lang not in "AB" or t["page"] not in pages:
            prev = None
            continue
        w = t["text"].lower()
        g = groups.get(t["group"])
        box = g["box"] if g and len(g["tokens"]) == 1 else None
        r = rec.get(t["id"])
        row = dict(id=t["id"], page=t["page"], locus=t["locus"], lang=l.lang, hand=l.hand, w=v.recode(w, "cuva") if w.isalpha() else None,
                   after=t["boundary"], box=box, h=pages[t["page"]]["median_height"], c=r["c"] if r else None, sw=r["sw"] if r else None,
                   xc=r["xc"] if r else None, line=r["line"] if r else None, before=None, gap=None)
        if prev is not None and prev["page"] == row["page"]:
            row["before"] = "line" if prev["locus"] != row["locus"] else prev["after"]
            if row["before"] in ("certain", "uncertain") and prev["box"] and box and abs((prev["box"][1] + prev["box"][3]) - (box[1] + box[3])) / 2 <= 1.2 * row["h"]:
                row["gap"] = (box[0] - prev["box"][2]) / row["h"]
        toks.append(row)
        prev = row
    return toks


def detrend(toks):
    """residual contrast: quadratic page surface (robust), then glyph composition + length."""
    by = defaultdict(list)
    for i, t in enumerate(toks):
        if t["c"] is not None and t["w"]:
            by[t["page"]].append(i)
    res = np.full(len(toks), np.nan)
    for page, idx in by.items():
        if len(idx) < 30:
            continue
        x = np.array([toks[i]["xc"] for i in idx])
        y = np.array([toks[i]["line"] for i in idx], float)
        c = np.array([toks[i]["c"] for i in idx])
        x = (x - x.mean()) / (x.std() + 1e-9)
        y = (y - y.mean()) / (y.std() + 1e-9)
        X = np.c_[np.ones_like(x), x, y, x * x, x * y, y * y]
        w = np.ones_like(c)
        for _ in range(4):                                   # iteratively trimmed least squares
            beta = np.linalg.lstsq(X * w[:, None], c * w, rcond=None)[0]
            e = c - X @ beta
            s = 1.4826 * np.median(np.abs(e - np.median(e))) + 1e-9
            w = (np.abs(e) < 2.5 * s).astype(float)
        res[idx] = c - X @ beta
    ok = np.where(~np.isnan(res))[0]
    alpha = sorted({g for i in ok for g in toks[i]["w"]})
    col = {g: k for k, g in enumerate(alpha)}
    F = np.zeros((len(ok), len(alpha) + 2))
    for r, i in enumerate(ok):
        for g in toks[i]["w"]:
            F[r, col[g]] += 1
        F[r, -2] = len(toks[i]["w"])
        F[r, -1] = 1
    beta = np.linalg.lstsq(F, res[ok], rcond=None)[0]
    fit = F @ beta
    r2 = 1 - ((res[ok] - fit) ** 2).sum() / ((res[ok] - res[ok].mean()) ** 2).sum()
    res[ok] = res[ok] - fit
    return res, float(r2)


def runs(toks, res):
    """maximal runs of consecutive paragraph tokens on one page that all have a residual."""
    out, cur = [], []
    for i, t in enumerate(toks):
        if not np.isnan(res[i]) and (not cur or (toks[cur[-1]]["page"] == t["page"] and cur[-1] == i - 1)):
            cur.append(i)
        else:
            if len(cur) >= 2 * K + 1:
                out.append(cur)
            cur = [i] if not np.isnan(res[i]) else []
    if len(cur) >= 2 * K + 1:
        out.append(cur)
    return out


def steps(toks, res, leave_out=False):
    """step statistic s_t = median(r_t..r_t+K-1) - median(r_t-K..r_t-1) at every interior position.
    leave_out=True drops the two words of the pair itself (r_t-1 and r_t) from the windows."""
    s = np.full(len(toks), np.nan)
    o = 1 if leave_out else 0
    for run in runs(toks, res):
        r = res[run]
        for k in range(K + o, len(run) - K - o + 1):
            s[run[k]] = np.median(r[k + o:k + o + K]) - np.median(r[k - o - K:k - o])
    return s


def events(s, sign, theta=None):
    """positions where sign*s is a local maximum above `theta` robust SDs (default THETA)."""
    theta = THETA if theta is None else theta
    ok = ~np.isnan(s)
    sd = 1.4826 * np.median(np.abs(s[ok] - np.median(s[ok])))
    z = sign * s / sd
    ev = np.zeros(len(s), bool)
    for i in np.where(ok)[0]:
        if z[i] >= theta and (i == 0 or np.isnan(z[i - 1]) or z[i] >= z[i - 1]) and (i + 1 == len(s) or np.isnan(z[i + 1]) or z[i] > z[i + 1]):
            ev[i] = True
    return ev, z, float(sd)


def skew(x):
    x = np.asarray(x)
    m = x.mean()
    return float(((x - m) ** 3).mean() / ((x - m) ** 2).mean() ** 1.5)


def pmi_scores(pairs, pages):
    """cross-fitted pointwise MI (bits) of each (last glyph, first glyph) pair: the table is
    estimated on the pages of the other nine folds."""
    folds = {p: k % 10 for k, p in enumerate(sorted(set(pages)))}
    out = np.zeros(len(pairs))
    for f in range(10):
        tr = [pr for pr, p in zip(pairs, pages) if folds[p] != f]
        ab, a, b = Counter(tr), Counter(x for x, _ in tr), Counter(y for _, y in tr)
        n = len(tr)
        na, nb = len(a), len(b)
        for i, (pr, p) in enumerate(zip(pairs, pages)):
            if folds[p] == f:
                x, y = pr
                pxy = (ab[pr] + 0.5) / (n + 0.5 * na * nb)
                px = (a[x] + 0.5 * nb) / (n + 0.5 * na * nb)
                py = (b[y] + 0.5 * na) / (n + 0.5 * na * nb)
                out[i] = math.log2(pxy / (px * py))
    return out


def mi_excess(pairs, nshuf=100):
    raw = mi_counts(Counter(pairs))
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    b = []
    for _ in range(nshuf):
        random.shuffle(ys)
        b.append(mi_counts(Counter(zip(xs, ys))))
    return raw - float(np.mean(b))


def boot_diff(score, flag, strata, page, n=2000):
    """stratified (by gap stratum) difference of mean score, flagged minus unflagged, with a
    page-bootstrap interval.  Strata weights = share of flagged pairs."""
    pg = sorted(set(page))
    idx_by_page = defaultdict(list)
    for i, p in enumerate(page):
        idx_by_page[p].append(i)

    def est(idx):
        sc, fl, st = score[idx], flag[idx], strata[idx]
        tot = w = 0.0
        for q in np.unique(st):
            m = st == q
            a, b = sc[m & fl], sc[m & ~fl]
            if len(a) and len(b):
                tot += len(a) * (a.mean() - b.mean())
                w += len(a)
        return tot / w if w else np.nan
    obs = est(np.arange(len(score)))
    bs = []
    for _ in range(n):
        idx = np.concatenate([idx_by_page[pg[k]] for k in rng.integers(0, len(pg), len(pg))])
        bs.append(est(idx))
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    return float(obs), float(lo), float(hi)


if __name__ == "__main__":
    measure = sys.argv[1] if len(sys.argv) > 1 else "ink_core"
    out = {"measure": measure}
    toks = load_tokens(measure)
    res, r2 = detrend(toks)
    n_meas = int((~np.isnan(res)).sum())
    print(f"paragraph tokens {len(toks)}; with a darkness residual {n_meas}; glyph composition explains R2={r2:.3f} of the page-detrended contrast")
    out.update(n_tokens=len(toks), n_measured=n_meas, r2_composition=r2)

    # ---- 2. is there a charge signal?  increments within a line
    inc, incpage = [], []
    for i in range(1, len(toks)):
        if toks[i]["before"] in ("certain", "uncertain") and not np.isnan(res[i]) and not np.isnan(res[i - 1]):
            inc.append(res[i] - res[i - 1])
            incpage.append(toks[i]["page"])
    inc = np.array(inc)
    sd = 1.4826 * np.median(np.abs(inc - np.median(inc)))
    pgs = sorted(set(incpage))
    ip = defaultdict(list)
    for x, p in zip(inc, incpage):
        ip[p].append(x)
    bs = [skew(np.concatenate([ip[pgs[k]] for k in rng.integers(0, len(pgs), len(pgs))])) for _ in range(1000)]
    tails = {th: (int((inc > th * sd).sum()), int((inc < -th * sd).sum())) for th in (2, 3, 4)}
    ac = [float(np.corrcoef(res[[i for i in range(len(toks) - d) if toks[i + d]["before"] != "line" and toks[i]["page"] == toks[i + d]["page"] and not np.isnan(res[i]) and not np.isnan(res[i + d])]],
                            res[[i + d for i in range(len(toks) - d) if toks[i + d]["before"] != "line" and toks[i]["page"] == toks[i + d]["page"] and not np.isnan(res[i]) and not np.isnan(res[i + d])]])[0, 1]) for d in (1, 2, 3, 5, 8)]
    print(f"\n== charge signal: {len(inc)} within-line increments, robust SD {sd:.4f}; skewness {skew(inc):+.3f} [{np.percentile(bs, 2.5):+.3f}, {np.percentile(bs, 97.5):+.3f}] (page bootstrap)")
    print("   upward / downward jumps beyond 2, 3, 4 SD:", {k: f"{a}/{b} ratio {a / max(1, b):.2f}" for k, (a, b) in tails.items()})
    print("   autocorrelation of the residual at lags 1,2,3,5,8:", np.round(ac, 3).tolist())
    out["charge"] = dict(n=len(inc), sd=float(sd), skew=skew(inc), skew_ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], tails=tails, autocorr=ac)

    # ---- 3. dips and drops
    s = steps(toks, res)
    dip, zd, sds = events(s, +1)
    drop, _, _ = events(s, -1)
    n_pos = int((~np.isnan(s)).sum())
    print(f"\n== events at {THETA} SD of the step statistic (SD {sds:.4f}): {int(dip.sum())} dips, {int(drop.sum())} drops among {n_pos} positions "
          f"(one dip per {n_pos / max(1, dip.sum()):.1f} words)")
    prof = {}
    for name, ev, sg in (("dip", dip, 1), ("drop", drop, -1)):
        pr = []
        for off in range(-6, 7):
            vals = [res[i + off] for i in np.where(ev)[0] if 0 <= i + off < len(toks) and toks[i + off]["page"] == toks[i]["page"] and not np.isnan(res[i + off])]
            pr.append(float(np.mean(vals)) * sg)
        prof[name] = pr
        print(f"   mean residual around a {name} (offsets -6..+6, sign-flipped for drops): " + " ".join(f"{x:+.3f}" for x in pr))
    out["events"] = dict(n_dip=int(dip.sum()), n_drop=int(drop.sum()), positions=n_pos, profile=prof, step_sd=sds)

    # ---- 4. where dips fall
    print("\n== where dips fall (share of positions that start a dip | a drop)")
    loc = {}
    ctx = defaultdict(list)
    for i, t in enumerate(toks):
        if np.isnan(s[i]) or t["before"] is None:
            continue
        ctx[{"intrusion_aligned": "after a drawing", "intrusion_misaligned": "after a drawing"}.get(t["before"], t["before"])].append(i)
    for k, idx in ctx.items():
        idx = np.array(idx)
        loc[k] = dict(n=len(idx), dip=float(dip[idx].mean()), drop=float(drop[idx].mean()))
        print(f"   {k:16s} n={len(idx):6d}  dip {100 * dip[idx].mean():5.1f}%   drop {100 * drop[idx].mean():5.1f}%")
    out["location"] = loc

    # ---- 5. coupling at dips, gap held fixed
    out["coupling"] = {}
    for lang in ("A", "B", "AB"):
        I = [i for i, t in enumerate(toks) if t["before"] == "certain" and t["gap"] is not None and -0.5 < t["gap"] < 2.5 and t["lang"] in lang
             and t["w"] and toks[i - 1]["w"] and not np.isnan(s[i])]
        pairs = [(toks[i - 1]["w"][-1], toks[i]["w"][0]) for i in I]
        page = [toks[i]["page"] for i in I]
        gap = np.array([toks[i]["gap"] for i in I])
        if lang == "AB":                                   # tables per dialect, then pooled
            sc = np.zeros(len(I))
            for L in "AB":
                m = [k for k, i in enumerate(I) if toks[i]["lang"] == L]
                sc[m] = pmi_scores([pairs[k] for k in m], [page[k] for k in m])
        else:
            sc = pmi_scores(pairs, page)
        q = np.searchsorted(np.quantile(gap, [0.2, 0.4, 0.6, 0.8]), gap)
        fd, fr = dip[I], drop[I]
        print(f"\n== [{lang}] {len(I)} within-line pairs with a certain space; {int(fd.sum())} straddle a dip, {int(fr.sum())} a drop")
        print("   mean PMI (bits) by gap quintile, all pairs: " + " ".join(f"{sc[q == k].mean():+.3f}" for k in range(5)))
        print("   share of pairs that straddle a dip, by gap quintile: " + " ".join(f"{100 * fd[q == k].mean():.1f}%" for k in range(5)))
        r = dict(n=len(I), n_dip=int(fd.sum()), n_drop=int(fr.sum()), pmi_by_gap=[float(sc[q == k].mean()) for k in range(5)], dip_share_by_gap=[float(fd[q == k].mean()) for k in range(5)])
        for name, fl in (("dip", fd), ("drop", fr)):
            oth = ~(fd | fr)
            keep = fl | oth
            d_, lo, hi = boot_diff(sc[keep], fl[keep], q[keep], [p for p, k in zip(page, keep) if k])
            print(f"   {name}: mean PMI {sc[fl].mean():+.3f} vs others {sc[oth].mean():+.3f}; gap-stratified difference {d_:+.3f} [{lo:+.3f}, {hi:+.3f}]")
            # (b) MI of the event pairs against gap-matched samples of the others
            ev_pairs = [pairs[k] for k in np.where(fl)[0]]
            mi_ev = mi_excess(ev_pairs)
            pool = {k: np.where(oth & (q == k))[0] for k in range(5)}
            need = Counter(q[fl].tolist())
            subs = []
            for _ in range(60):
                pick = np.concatenate([rng.choice(pool[k], size=min(c, len(pool[k])), replace=False) for k, c in need.items()])
                subs.append(mi_excess([pairs[k] for k in pick], nshuf=40))
            print(f"         shuffle-corrected MI of the {len(ev_pairs)} {name} pairs {mi_ev:+.3f}; gap-matched samples of other pairs {np.mean(subs):+.3f} ± {np.std(subs):.3f}")
            r[name] = dict(pmi_event=float(sc[fl].mean()), pmi_other=float(sc[oth].mean()), diff=d_, ci=[lo, hi], mi_event=mi_ev, mi_matched=float(np.mean(subs)), mi_matched_sd=float(np.std(subs)))
        # dose-response: step size among all pairs
        zz = zd[I]
        qs = np.quantile(zz, [0.5, 0.8, 0.95])
        b = np.searchsorted(qs, zz)
        r["pmi_by_step"] = [float(sc[b == k].mean()) for k in range(4)]
        print("   mean PMI by upward step size (below median, 50-80%, 80-95%, top 5%): " + " ".join(f"{x:+.3f}" for x in r["pmi_by_step"]))
        # ---- 6. first glyph after a dip
        fg = lambda idx: Counter(pairs[k][1] for k in idx)
        a, o = fg(np.where(fd)[0]), fg(np.where(~(fd | fr))[0])
        na, no = sum(a.values()), sum(o.values())
        r["first_glyph"] = {v.decode(g): [a[g] / na, o[g] / no] for g in ("q", "o", "y", "d", "C", "S", "k", "t", "s", "a", "l")}
        print("   first glyph after a dip vs other pairs: " + "  ".join(f"{g} {100 * x:.1f}/{100 * y:.1f}%" for g, (x, y) in r["first_glyph"].items()))
        out["coupling"][lang] = r

    # ---- 7. robustness
    def effect(langs, hands=None, theta=THETA, by_type=False, leave_out=False, n_boot=1000):
        r_ = res.copy()
        if by_type:                                         # remove the mean residual of every word type seen 5+ times
            d_ = defaultdict(list)
            for i, t in enumerate(toks):
                if not np.isnan(r_[i]):
                    d_[t["w"]].append(r_[i])
            for i, t in enumerate(toks):
                if not np.isnan(r_[i]) and len(d_[t["w"]]) >= 5:
                    r_[i] -= np.mean(d_[t["w"]])
        s_ = steps(toks, r_, leave_out)
        dp, z_, _ = events(s_, +1, theta)
        dr, _, _ = events(s_, -1, theta)
        I = [i for i, t in enumerate(toks) if t["before"] == "certain" and t["gap"] is not None and -0.5 < t["gap"] < 2.5 and t["lang"] in langs
             and (hands is None or t["hand"] in hands) and t["w"] and toks[i - 1]["w"] and not np.isnan(s_[i])]
        pairs = [(toks[i - 1]["w"][-1], toks[i]["w"][0]) for i in I]
        page = [toks[i]["page"] for i in I]
        sc = pmi_scores(pairs, page)
        gap = np.array([toks[i]["gap"] for i in I])
        q = np.searchsorted(np.quantile(gap, [0.2, 0.4, 0.6, 0.8]), gap)
        o_ = {}
        for nm, fl in (("dip", dp[I]), ("drop", dr[I])):
            oth = ~(dp[I] | dr[I])
            keep = fl | oth
            o_[nm] = (int(fl.sum()),) + boot_diff(sc[keep], fl[keep], q[keep], [p for p, k in zip(page, keep) if k], n=n_boot)
        ys = [p[1] for p in pairs]
        indep = float(np.mean([pmi_scores(list(zip([p[0] for p in pairs], rng.permutation(ys).tolist())), page).mean() for _ in range(3)]))
        return dict(dip=o_["dip"], drop=o_["drop"], pmi_all=float(sc.mean()), pmi_independent=indep, I=I, sc=sc, dp=dp, dr=dr, s=s_, q=q)

    print("\n== robustness: gap-stratified effect on the mean PMI of the pair (bits) [95% page bootstrap]")
    print("   variant                                       dips   effect at dips                drops   effect at drops")
    out["robustness"] = {}
    variants = [("B, 1.5 SD", dict(langs="B", theta=1.5)), ("B, 2 SD (main)", dict(langs="B")), ("B, 2.5 SD", dict(langs="B", theta=2.5)), ("B, 3 SD", dict(langs="B", theta=3.0)),
                ("B, word-type means removed", dict(langs="B", by_type=True)), ("B, pair's own two words left out", dict(langs="B", leave_out=True)),
                ("B, scribe 2", dict(langs="B", hands="2")), ("B, scribe 3", dict(langs="B", hands="3")),
                ("A (scribe 1), 1.5 SD", dict(langs="A", theta=1.5)), ("A (scribe 1), 2 SD", dict(langs="A")), ("A (scribe 1), 3 SD", dict(langs="A", theta=3.0))]
    keepB = None
    for label, kw in variants:
        e_ = effect(**kw)
        if label == "B, 2 SD (main)":
            keepB = e_
        d_, r_ = e_["dip"], e_["drop"]
        out["robustness"][label] = dict(n_dip=d_[0], dip=list(d_[1:]), n_drop=r_[0], drop=list(r_[1:]), pmi_all=e_["pmi_all"], pmi_independent=e_["pmi_independent"])
        print(f"   {label:44s} {d_[0]:5d}   {d_[1]:+.3f} [{d_[2]:+.3f}, {d_[3]:+.3f}]     {r_[0]:5d}   {r_[1]:+.3f} [{r_[2]:+.3f}, {r_[3]:+.3f}]   "
              f"(all pairs {e_['pmi_all']:+.3f}; if the first glyph ignored the previous word {e_['pmi_independent']:+.3f})", flush=True)

    # event-time profile and 'pen running dry' split, Currier B
    I, sc, dpB, drB, sB, qB = (keepB[k] for k in ("I", "sc", "dp", "dr", "s", "q"))
    pos = {i: k for k, i in enumerate(I)}
    out["profile"] = {}
    for nm, ev in (("dip", dpB), ("drop", drB)):
        prof = []
        for off in range(-4, 5):
            vals = [sc[pos[i + off]] for i in np.where(ev)[0] if (i + off) in pos and toks[i + off]["page"] == toks[i]["page"] and toks[i + off]["locus"] == toks[i]["locus"]]
            prof.append((float(np.mean(vals)), float(np.std(vals) / np.sqrt(len(vals))), len(vals)))
        out["profile"][nm] = prof
        print(f"   mean PMI of the pair that ends 4 words before ... 4 words after a {nm}: " + " ".join(f"{m:+.3f}" for m, _, _ in prof))
    idx = [i for i in I if dpB[i]]
    pre = np.array([np.median(res[i - K:i]) for i in idx])
    t3 = np.searchsorted(np.quantile(pre, [1 / 3, 2 / 3]), pre)
    out["pre_level"] = [dict(pre=float(pre[t3 == k].mean()), pmi=float(np.mean([sc[pos[i]] for i, t in zip(idx, t3) if t == k])), n=int((t3 == k).sum())) for k in range(3)]
    print("   dips split by the ink level just before (driest third first): " + "  ".join(f"level {x['pre']:+.3f}: PMI {x['pmi']:+.3f} (n={x['n']})" for x in out["pre_level"]))
    out["by_gap"] = [dict(dip=float(sc[(qB == k) & dpB[I]].mean()), other=float(sc[(qB == k) & ~dpB[I]].mean()), n=int(((qB == k) & dpB[I]).sum())) for k in range(5)]
    print("   by gap quintile, dip pairs vs others: " + "  ".join(f"{x['dip']:+.3f}/{x['other']:+.3f} (n={x['n']})" for x in out["by_gap"]))
    yq = lambda idx_: (np.mean([toks[i]["w"][0] == "q" for i in idx_ if toks[i - 1]["w"][-1] == "y"]), np.mean([toks[i]["w"][0] == "q" for i in idx_ if toks[i - 1]["w"][-1] != "y"]))
    for nm, sel in (("dip", [i for i in I if dpB[i]]), ("drop", [i for i in I if drB[i]]), ("other", [i for i in I if not (dpB[i] or drB[i])])):
        a_, b_ = yq(sel)
        out.setdefault("q_after_y", {})[nm] = [float(a_), float(b_)]
        print(f"   {nm:5s} pairs: next word begins with q in {100 * a_:.1f}% of cases after a word ending in y, {100 * b_:.1f}% after any other ending")
    json.dump(out, open(v.OUT / f"e2b_pen_dips_{measure}.json", "w"), indent=1, default=float)
