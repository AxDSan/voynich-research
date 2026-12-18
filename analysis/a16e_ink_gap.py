"""A16e - replicate the gap-dependence of edge coupling with INK-TO-INK gaps measured on the
Beinecke scans (vms-spatial ink product), instead of the Voynichese Project boxes.
gap_ink = (ink x0 of next word - ink x1 of previous word) / line median x-height."""
import gzip, json, random, sys
from collections import Counter, defaultdict
import numpy as np
import voynich as v
from a08_boundary import mi_corrected

random.seed(8)
base = v.ROOT / "external/voynich-spatial/vms-spatial/data/manuscript"
ink = json.load(gzip.open(base / "ink_measures.json.gz"))
rev = json.load(gzip.open(base / "spatial_review.json.gz"))
u = ink["units"]; ids = ink["token_ids"]
BAD = 1 | 2 | 8 | 16 | 256          # little ink, paint, poor registration, band not found, clipped
rec = {}
for i, tid in enumerate(ids):
    if u["first"][i] != u["last"][i]: continue        # unit spans several tokens
    if u["x0"][i] is None or u["xheight"][i] is None or (u["flags"][i] & BAD): continue
    rec[tid] = (u["x0"][i], u["x1"][i], u["xheight"][i], u["line"][i], u["flags"][i])
print("tokens with clean ink extents:", len(rec), "of", len(ids))
loci = {(l.page, str(l.num)): l for l in v.load()}
toks = rev["tokens"]
rows = []
for a, b in zip(toks, toks[1:]):
    if a["page"] != b["page"] or a["locus"] != b["locus"] or not a["locus_type"].startswith("P"): continue
    if a["boundary"] not in ("certain", "uncertain"): continue
    ra, rb = rec.get(a["id"]), rec.get(b["id"])
    if ra is None or rb is None or ra[3] != rb[3]: continue
    wa, wb = a["text"].lower(), b["text"].lower()
    if not (wa.isalpha() and wb.isalpha()): continue
    l = loci.get((a["page"], a["locus"]))
    if l is None or l.lang not in "AB": continue
    gap = (rb[0] - ra[1]) / ((ra[2] + rb[2]) / 2)
    if -1 < gap < 6:
        rows.append((l.lang, gap, a["boundary"], v.recode(wa, "cuva"), v.recode(wb, "cuva"), (ra[4] | rb[4]) & 4))
print("pairs:", len(rows), Counter((r[0], r[2]) for r in rows))
out = {}
V = set("oayeCSEU")
for lang in "AB":
    for minlen in (1, 3):
        R = [r for r in rows if r[0] == lang and r[2] == "certain" and len(r[3]) >= minlen and len(r[4]) >= minlen]
        gaps = np.array([r[1] for r in R]); qs = np.quantile(gaps, np.linspace(0, 1, 6))
        unc = [r[1] for r in rows if r[0] == lang and r[2] == "uncertain"]
        print(f"\n[{lang}] words>={minlen}: certain pairs n={len(R)}; ink gap (x-heights) quintile edges {np.round(qs, 2).tolist()}; "
              f"median uncertain-space ink gap {np.median(unc):.2f} (n={len(unc)})")
        res = []
        for i in range(5):
            sub = [r for r in R if qs[i] <= r[1] < qs[i + 1] or (i == 4 and r[1] == qs[5])]
            mi = mi_corrected([(r[3][-1], r[4][0]) for r in sub])[0]
            yq = Counter((r[3][-1] == "y", r[4][0] == "q") for r in sub)
            py = yq[(True, True)] / max(1, yq[(True, True)] + yq[(True, False)]); pn = yq[(False, True)] / max(1, yq[(False, True)] + yq[(False, False)])
            cv = Counter((r[3][-1] in V, r[4][0] in V) for r in sub)
            f = lambda x: cv[(x, True)] / max(1, cv[(x, True)] + cv[(x, False)])
            print(f"   ink-gap quintile {i+1} [{qs[i]:.2f},{qs[i+1]:.2f}] n={len(sub):5d} edgeMI={mi:.4f} P(q|y)={py:.3f} P(q|~y)={pn:.3f} CVdiff={f(False)-f(True):+.3f}")
            res.append(dict(lo=float(qs[i]), hi=float(qs[i + 1]), n=len(sub), mi=mi, cvdiff=f(False) - f(True)))
        out[f"{lang}_min{minlen}"] = res
json.dump(out, open(v.OUT / "a16e_ink_gap.json", "w"), indent=1)
