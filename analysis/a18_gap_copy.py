"""A18 - is a word that follows a wider gap (a pause?) more likely to be a (near-)copy of a word
visible just above?  Local-copy rate = P(the word, or an edit-distance-1 variant, occurs in the
previous 3 lines of the same paragraph/page); baseline = the same test against 3 random lines of
another page of the same section (controls for word frequency).  Ratio by preceding-gap tercile."""
import gzip, json, random, sys
from collections import defaultdict
import numpy as np
import voynich as v
from a01_basic_stats import lev1
from a16_gap_coupling import SP

random.seed(13)
d = json.load(gzip.open(SP)); groups, pages = d["groups"], d["pages"]
loci = {(l.page, str(l.num)): l for l in v.load()}
toks = d["tokens"]
# lines in order per page
page_lines = defaultdict(list)   # page -> list of (locus, [tokens])
cur = None
for t in toks:
    l = loci.get((t["page"], t["locus"]))
    if l is None or l.ltype not in ("P0", "P1"): continue
    key = (t["page"], t["locus"])
    if key != cur:
        page_lines[t["page"]].append((l, []))
        cur = key
    page_lines[t["page"]][-1][1].append(t)
sec_pages = defaultdict(list)
for pg, ls in page_lines.items():
    sec_pages[(ls[0][0].section, ls[0][0].lang)].append(pg)

def hit(w, pool):
    ex = w in pool
    return ex, ex or any(lev1(w, x) for x in pool)

rows = []   # (lang, gap, exact_local, near_local, exact_base, near_base)
for pg, ls in page_lines.items():
    key = (ls[0][0].section, ls[0][0].lang)
    others = [p for p in sec_pages[key] if p != pg]
    if not others: continue
    for li in range(3, len(ls)):
        l, ts = ls[li]
        local = {t["text"].lower() for _, tt in ls[li - 3:li] for t in tt}
        op = random.choice(others); ol = page_lines[op]
        k = random.randrange(max(1, len(ol) - 2))
        base = {t["text"].lower() for _, tt in ol[k:k + 3] for t in tt}
        for a, b in zip(ts, ts[1:]):
            if a["boundary"] != "certain" or not (a["strict"] and b["strict"]): continue
            ga, gb = groups.get(a["group"]), groups.get(b["group"])
            if not ga or not gb or len(ga["tokens"]) != 1 or len(gb["tokens"]) != 1: continue
            w = b["text"].lower()
            if not w.isalpha() or len(w) < 4: continue
            gap = (gb["box"][0] - ga["box"][2]) / pages[pg]["median_height"]
            if not -0.5 < gap < 2.5: continue
            el, nl = hit(w, local); eb, nb = hit(w, base)
            rows.append((l.lang, gap, el, nl, eb, nb))
for lang in "AB":
    R = [r for r in rows if r[0] == lang]
    g = np.array([r[1] for r in R]); qs = np.quantile(g, [0, .25, .5, .75, 1])
    print(f"[{lang}] n={len(R)} words (len>=4)")
    for i in range(4):
        sub = [r for r in R if qs[i] <= r[1] < qs[i + 1] or (i == 3 and r[1] == qs[4])]
        el, nl, eb, nb = (np.mean([r[k] for r in sub]) for k in (2, 3, 4, 5))
        print(f"   gap quartile {i+1} [{qs[i]:.2f},{qs[i+1]:.2f}] n={len(sub):5d} exact copy above: {100*el:.1f}% (other page {100*eb:.1f}%, ratio {el/max(eb,1e-9):.2f})   "
              f"exact-or-edit1: {100*nl:.1f}% (other page {100*nb:.1f}%, ratio {nl/max(nb,1e-9):.2f})")
