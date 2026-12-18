"""A16c - at which level does gap-dependent coupling live? edge glyph / 2-glyph edge / word identity."""
import gzip, json, random, sys
from collections import Counter
import numpy as np
import voynich as v
from a08_boundary import mi_corrected
from a16_gap_coupling import SP
random.seed(6)
d = json.load(gzip.open(SP)); groups, pages = d["groups"], d["pages"]
loci = {(l.page, str(l.num)): l for l in v.load()}
rows = []; toks = d["tokens"]
for a, b in zip(toks, toks[1:]):
    if a["page"] != b["page"] or a["locus"] != b["locus"] or not a["locus_type"].startswith("P"): continue
    if not (a["strict"] and b["strict"]) or a["boundary"] != "certain": continue
    ga, gb = groups.get(a["group"]), groups.get(b["group"])
    if not ga or not gb or len(ga["tokens"]) != 1 or len(gb["tokens"]) != 1: continue
    wa, wb = a["text"].lower(), b["text"].lower()
    if not (wa.isalpha() and wb.isalpha()): continue
    ba, bb = ga["box"], gb["box"]; h = pages[a["page"]]["median_height"]
    if abs((ba[1] + ba[3]) / 2 - (bb[1] + bb[3]) / 2) > 1.2 * h: continue
    l = loci.get((a["page"], a["locus"]))
    if l is None or l.lang not in "AB": continue
    gap = (bb[0] - ba[2]) / h
    if -0.5 < gap < 2.5: rows.append((l.lang, gap, v.recode(wa, "cuva"), v.recode(wb, "cuva")))
for lang in "AB":
    R = [r for r in rows if r[0] == lang and len(r[2]) >= 3 and len(r[3]) >= 3]
    top = {w for w, _ in Counter([r[2] for r in R] + [r[3] for r in R]).most_common(250)}
    cap = lambda w: w if w in top else "<o>"
    gaps = np.array([r[1] for r in R]); qs = np.quantile(gaps, [0, 1/3, 2/3, 1])
    print(f"\n[{lang}] words>=3 glyphs, n={len(R)}; raw-gap terciles {np.round(qs,2).tolist()}")
    for i, name in enumerate(("narrow", "middle", "wide")):
        sub = [r for r in R if qs[i] <= r[1] < qs[i + 1] or (i == 2 and r[1] == qs[3])]
        e1 = mi_corrected([(a[-1], b[0]) for _, _, a, b in sub])[0]
        e2 = mi_corrected([(a[-2:], b[:2]) for _, _, a, b in sub])[0]
        wid = mi_corrected([(cap(a), cap(b)) for _, _, a, b in sub])[0]
        rev = mi_corrected([(a[0], b[-1]) for _, _, a, b in sub])[0]
        same = np.mean([a == b for _, _, a, b in sub])
        exp_same = sum((c / len(sub)) ** 2 for c in Counter(a for _, _, a, _ in sub).values())
        print(f"   {name:7s} n={len(sub):5d} MI edge1={e1:.3f} edge2={e2:.3f} word-identity(top250)={wid:.3f} first->nextlast={rev:.3f} "
              f"identical-neighbour={100*same:.2f}% (chance {100*exp_same:.2f}%)")
