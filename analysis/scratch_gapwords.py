import gzip, json, math
from collections import Counter
import numpy as np
import voynich as v
from a16_gap_coupling import SP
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
    if -0.5 < gap < 2.5: rows.append((l.lang, gap, wa, wb))
for lang in "AB":
    R = [r for r in rows if r[0] == lang]
    gaps = np.array([r[1] for r in R]); lo, hi = np.quantile(gaps, [0.25, 0.75])
    nar = [r for r in R if r[1] <= lo]; wid = [r for r in R if r[1] >= hi]
    for side, idx in (("LEFT word", 2), ("RIGHT word", 3)):
        cn, cw, ca = Counter(r[idx] for r in nar), Counter(r[idx] for r in wid), Counter(r[idx] for r in R)
        sc = sorted(((math.log2(((cn[w] + 1) / len(nar)) / ((cw[w] + 1) / len(wid))), w) for w in ca if ca[w] >= 40), reverse=True)
        print(f"[{lang}] {side}: most 'narrow-gap' types:", " ".join(f"{w}({cn[w]}/{cw[w]})" for _, w in sc[:22]))
        print(f"[{lang}] {side}: most 'wide-gap' types:  ", " ".join(f"{w}({cn[w]}/{cw[w]})" for _, w in sc[-22:]))
    # mean gap by final glyph and by initial glyph
    fg, ig = {}, {}
    for _, g, a, b in R:
        fg.setdefault(v.recode(a, "cuva")[-1], []).append(g); ig.setdefault(v.recode(b, "cuva")[0], []).append(g)
    print(f"[{lang}] mean gap by FINAL glyph:  ", " ".join(f"{v.decode(k)}:{np.mean(x):.2f}" for k, x in sorted(fg.items(), key=lambda kv: -len(kv[1])) if len(x) >= 100))
    print(f"[{lang}] mean gap by INITIAL glyph:", " ".join(f"{v.decode(k)}:{np.mean(x):.2f}" for k, x in sorted(ig.items(), key=lambda kv: -len(kv[1])) if len(x) >= 100))
    # mean gap for specific pair classes
    def mg(f, i): 
        x = [g for _, g, a, b in R if a.endswith(f) and b.startswith(i)]
        return f"{f}|{i}:{np.mean(x):.2f}(n={len(x)})" if x else ""
    print(f"[{lang}] pair gaps:", " ".join(mg(f, i) for f, i in (("y","q"),("y","o"),("y","ch"),("y","d"),("n","o"),("n","ch"),("n","q"),("r","a"),("r","o"),("l","k"),("l","ch"),("l","o"),("s","a"),("o","l"),("o","r"))))
