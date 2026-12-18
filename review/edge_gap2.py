import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""edge review: ink-gap replication (a16e logic copied), selection of excluded pairs vs gap,
locus-type inclusion, and shuffle-correction behaviour at unequal N. Read-only w.r.t. analysis/."""
import sys, gzip, json, random
from collections import Counter
import numpy as np
sys.path.insert(0, _ROOT + "/review")
sys.path.insert(0, _ROOT + "/analysis")
import voynich as v
import edge_common as e

loci_list = v.load()
loci = {(l.page, str(l.num)): l for l in loci_list}
d = e.spatial_data()
BASE = e.BASE
ink = json.load(gzip.open(BASE + "ink_measures.json.gz"))
u = ink["units"]; ids = ink["token_ids"]
BAD = 1 | 2 | 8 | 16 | 256
rec = {}
for i, tid in enumerate(ids):
    if u["first"][i] != u["last"][i]: continue
    if u["x0"][i] is None or u["xheight"][i] is None or (u["flags"][i] & BAD): continue
    rec[tid] = (u["x0"][i], u["x1"][i], u["xheight"][i], u["line"][i], u["flags"][i])
print("tokens with clean ink extents:", len(rec), "of", len(ids))

# ---- ink replication (a16e exact logic)
toks = d["tokens"]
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
        rows.append((l.lang, gap, a["boundary"], v.recode(wa, "cuva"), v.recode(wb, "cuva")))
print("ink pairs:", len(rows), Counter((r[0], r[2]) for r in rows))
for lang in "AB":
    R = [r for r in rows if r[0] == lang and r[2] == "certain"]
    gaps = np.array([r[1] for r in R]); qs = np.quantile(gaps, np.linspace(0, 1, 6))
    print(f"[ink {lang}] n={len(R)} edges={np.round(qs,2).tolist()}")
    for i in range(5):
        sub = [r for r in R if qs[i] <= r[1] < qs[i + 1] or (i == 4 and r[1] == qs[5])]
        c = e.mic([(r[3][-1], r[4][0]) for r in sub])
        print(f"   Q{i+1} n={len(sub)} MI_corr={c['corr']:.3f}")

# ---- selection: consecutive same-locus, same-line, single-token-group pairs, excluded by strict/alpha/sep
groups = d["groups"]; pages = d["pages"]
incl, excl = [], []
nobox = 0
for a, b in zip(toks, toks[1:]):
    if a["page"] != b["page"] or a["locus"] != b["locus"] or not a["locus_type"].startswith("P"): continue
    if a["boundary"] not in ("certain", "uncertain"): continue
    ga, gb = groups.get(a["group"]), groups.get(b["group"])
    if ga is None or gb is None or len(ga["tokens"]) != 1 or len(gb["tokens"]) != 1: continue
    ba, bb = ga["box"], gb["box"]
    if ba is None or bb is None:
        nobox += 1; continue
    h = pages[a["page"]]["median_height"]
    if abs((ba[1] + ba[3]) / 2 - (bb[1] + bb[3]) / 2) > 1.2 * h: continue
    gap = (bb[0] - ba[2]) / h
    if not (-0.5 < gap < 2.5): continue
    ok = a["strict"] and b["strict"] and a["text"].lower().isalpha() and b["text"].lower().isalpha()
    (incl if ok else excl).append((gap, a["boundary"], a["locus_type"]))
print("pairs dropped for null box (any strictness):", nobox)
print(f"selection: included n={len(incl)}, excluded-by-strict/alpha n={len(excl)} (both single-box, same-line, trimmed gap)")
print("  mean gap included %.3f  excluded %.3f;  frac gap<0.2 included %.3f excluded %.3f" % (
    np.mean([g for g, _, _ in incl]), np.mean([g for g, _, _ in excl]),
    np.mean([g < 0.2 for g, _, _ in incl]), np.mean([g < 0.2 for g, _, _ in excl])))

# ---- locus-type inclusion check: gapdata uses startswith('P') (incl Pb,Pc,Pr,Pt); a08/a13 use P0/P1 only
B_all = [r for r in e.gap_pairs(d, loci_list) if r["lang"] == "B" and r["sep"] == "certain"]
lt = {}
for a in toks:
    lt[(a["page"], a["locus"], a["id"])] = a["locus_type"]
print("B certain pairs total", len(B_all))
# re-derive locus type of the pair's first token via the id map
ltmap = {t["id"]: t["locus_type"] for t in toks}
P01 = [r for r in B_all if ltmap[r["ida"]] in ("P0", "P1")]
print(f"B certain pairs: all P* loci n={len(B_all)} MI={e.mic([(r['a'][-1], r['b'][0]) for r in B_all])['corr']:.3f}; P0/P1 only n={len(P01)} MI={e.mic([(r['a'][-1], r['b'][0]) for r in P01])['corr']:.3f}")

# ---- shuffle correction at unequal N, independent glyphs from B marginals
rng = random.Random(3)
Bc = [r for r in B_all]
fin = [r["a"][-1] for r in Bc]; ini = [r["b"][0] for r in Bc]
for N in (150, 500, 2000, 8000):
    vals = []
    for rep in range(20):
        xs = [rng.choice(fin) for _ in range(N)]; ys = [rng.choice(ini) for _ in range(N)]
        vals.append(e.mi_corrected(xs, ys, nperm=100, seed=rep)["corr"])
    print(f"null N={N}: corrected MI mean={np.mean(vals):+.4f} sd={np.std(vals):.4f} (20 reps)")
