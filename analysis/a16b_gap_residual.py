"""A16b - gap-dependence of edge coupling with glyph-shape effects removed.
gap = mu + alpha[final glyph] + beta[initial glyph] + residual (least squares, per language);
pairs are binned by RESIDUAL gap, so that a wide/narrow bin is not a selection of particular
glyph shapes.  Also restricted to pairs where both words have >= 3 glyph units (no loose
particles such as 'ol', 'or', 's')."""
import gzip, json, random, sys
from collections import Counter
import numpy as np
import voynich as v
from a08_boundary import mi_corrected
from a16_gap_coupling import SP, V

random.seed(4)
d = json.load(gzip.open(SP))
groups, pages = d["groups"], d["pages"]
loci = {(l.page, str(l.num)): l for l in v.load()}
rows = []
toks = d["tokens"]
for a, b in zip(toks, toks[1:]):
    if a["page"] != b["page"] or a["locus"] != b["locus"] or not a["locus_type"].startswith("P"): continue
    if not (a["strict"] and b["strict"]) or a["boundary"] != "certain": continue
    ga, gb = groups.get(a["group"]), groups.get(b["group"])
    if not ga or not gb or len(ga["tokens"]) != 1 or len(gb["tokens"]) != 1: continue
    wa, wb = a["text"].lower(), b["text"].lower()
    if not (wa.isalpha() and wb.isalpha()): continue
    ba, bb = ga["box"], gb["box"]
    h = pages[a["page"]]["median_height"]
    if abs((ba[1] + ba[3]) / 2 - (bb[1] + bb[3]) / 2) > 1.2 * h: continue
    l = loci.get((a["page"], a["locus"]))
    if l is None or l.lang not in "AB": continue
    gap = (bb[0] - ba[2]) / h
    if not -0.5 < gap < 2.5: continue
    rows.append((l.lang, gap, v.recode(wa, "cuva"), v.recode(wb, "cuva"), a["page"]))
out = {}
for lang in "AB":
    for minlen in (1, 3):
        R = [r for r in rows if r[0] == lang and len(r[2]) >= minlen and len(r[3]) >= minlen]
        fin = sorted({r[2][-1] for r in R}); ini = sorted({r[3][0] for r in R}); pgs = sorted({r[4] for r in R})
        X = np.zeros((len(R), len(fin) + len(ini) + len(pgs)))
        for i, r in enumerate(R):
            X[i, fin.index(r[2][-1])] = 1; X[i, len(fin) + ini.index(r[3][0])] = 1; X[i, len(fin) + len(ini) + pgs.index(r[4])] = 1
        y = np.array([r[1] for r in R])
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ coef
        r2 = 1 - resid.var() / y.var()
        qs = np.quantile(resid, np.linspace(0, 1, 7))
        print(f"\n[{lang}] words>={minlen}: n={len(R)}; additive glyph+page model explains R2={r2:.3f} of gap variance")
        res = []
        for i in range(6):
            idx = [j for j in range(len(R)) if qs[i] <= resid[j] <= qs[i + 1]] if i == 5 else [j for j in range(len(R)) if qs[i] <= resid[j] < qs[i + 1]]
            sub = [R[j] for j in idx]
            pairs = [(a[-1], b[0]) for _, _, a, b, _ in sub]
            mi = mi_corrected(pairs)[0]
            yq = Counter((a[-1] == "y", b[0] == "q") for _, _, a, b, _ in sub)
            py = yq[(True, True)] / max(1, yq[(True, True)] + yq[(True, False)]); pn = yq[(False, True)] / max(1, yq[(False, True)] + yq[(False, False)])
            cv = Counter((a[-1] in V, b[0] in V) for _, _, a, b, _ in sub)
            f = lambda x: cv[(x, True)] / max(1, cv[(x, True)] + cv[(x, False)])
            print(f"   residual gap sextile {i+1} [{qs[i]:+.2f},{qs[i+1]:+.2f}] mean raw gap={np.mean([s[1] for s in sub]):.2f} n={len(sub):5d} "
                  f"edgeMI={mi:.4f} P(q|y)={py:.3f} P(q|~y)={pn:.3f} ratio={py/max(pn,1e-9):.1f} CVdiff={f(False)-f(True):+.3f}")
            res.append(dict(lo=float(qs[i]), hi=float(qs[i + 1]), n=len(sub), mi=mi, pq_y=py, pq_n=pn, cvdiff=f(False) - f(True)))
        out[f"{lang}_min{minlen}"] = dict(r2=float(r2), bins=res)
json.dump(out, open(v.OUT / "a16b_gap_residual.json", "w"), indent=1)
