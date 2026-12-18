import voynich as v
from collections import defaultdict
from a01_basic_stats import lev1
from a11_plant_crossref import PAIRS
loci = v.load()
text = defaultdict(set); labels = defaultdict(list); meta = {}
for l in loci:
    ws = [w for w in l.words if v.is_clean(w)]
    if l.generic == "P": text[l.page].update(ws)
    elif l.generic == "L": labels[l.page] += [w for w in ws if len(w) >= 4]
    meta[l.page] = (l.section, l.lang)
herbA = [p for p in text if meta[p][0] == "herbal" and meta[p][1] == "A"]
def hits(lab, page):
    return [w for w in lab if w in text[page] or any(lev1(w, x) for x in text[page])]
for h, q, sure in PAIRS:
    lab = labels[q]
    if not lab: print(h, q, "no labels"); continue
    hh = hits(lab, h)
    base = sum(len(hits(lab, p)) for p in herbA) / len(herbA)
    print(f"{h:6s}~{q:7s} labels={len(lab):2d} hits(exact/edit1) in herbal page={len(hh)} {hh}  mean over herbal-A pages={base:.2f}")
