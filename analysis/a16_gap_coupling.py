"""A16 - is the edge-glyph coupling a function of the PHYSICAL gap between the two words?

Token boxes: Voynichese Project rectangles linked to ZL tokens (external/voynich-spatial/vms-spatial).
For consecutive tokens of the same paragraph line separated by a 'certain' space, gap = x0(next) - x1(prev),
normalised by the page's median box height.  Pairs are binned by gap quantile; in every bin we
compute the shuffle-corrected MI(last glyph ; next first glyph), P(q- | -y), and the CV
alternation difference.  A graphic (collision-avoidance / pen-flow) origin predicts coupling that
decays with distance; a phonological or rule-based origin predicts none.
"""
import gzip, json, random, sys
from collections import Counter, defaultdict
import numpy as np
import voynich as v
from a08_boundary import mi_corrected

random.seed(4)
SP = v.ROOT / "external/voynich-spatial/vms-spatial/data/manuscript/spatial_review.json.gz"
V = set("oayeCSEU")

def main():
    d = json.load(gzip.open(SP))
    groups, pages = d["groups"], d["pages"]
    loci = {(l.page, str(l.num)): l for l in v.load()}
    rows = []  # (lang, gapnorm, boundary, prev_word, next_word)
    toks = d["tokens"]
    for a, b in zip(toks, toks[1:]):
        if a["page"] != b["page"] or a["locus"] != b["locus"]: continue
        if not a["locus_type"].startswith("P"): continue
        if not (a["strict"] and b["strict"]): continue
        ga, gb = groups.get(a["group"]), groups.get(b["group"])
        if not ga or not gb or len(ga["tokens"]) != 1 or len(gb["tokens"]) != 1: continue
        if a["boundary"] not in ("certain", "uncertain"): continue
        wa, wb = a["text"].lower(), b["text"].lower()
        if not (wa.isalpha() and wb.isalpha()): continue
        ba, bb = ga["box"], gb["box"]
        h = pages[a["page"]]["median_height"]
        if abs((ba[1] + ba[3]) / 2 - (bb[1] + bb[3]) / 2) > 1.2 * h: continue   # not same visual line
        gap = (bb[0] - ba[2]) / h
        l = loci.get((a["page"], a["locus"]))
        if l is None: continue
        rows.append((l.lang, gap, a["boundary"], v.recode(wa, "cuva"), v.recode(wb, "cuva")))
    print("pairs with geometry:", len(rows), Counter(r[2] for r in rows))
    out = {}
    for lang in "AB":
        R = [r for r in rows if r[0] == lang]
        cert = [r for r in R if r[2] == "certain"]
        unc = [r for r in R if r[2] == "uncertain"]
        gaps = np.array([r[1] for r in cert])
        qs = np.quantile(gaps, [0, .2, .4, .6, .8, 1.0])
        print(f"\n[{lang}] certain pairs={len(cert)} uncertain={len(unc)}; gap/height quantiles: {np.round(qs,2).tolist()}; "
              f"median uncertain gap={np.median([r[1] for r in unc]):.2f}")
        res = []
        def summarize(label, sub):
            pairs = [(a[-1], b[0]) for _, _, _, a, b in sub]
            mi = mi_corrected(pairs)[0]
            yq = Counter((a[-1] == "y", b[0] == "q") for _, _, _, a, b in sub)
            pq_y = yq[(True, True)] / max(1, yq[(True, True)] + yq[(True, False)])
            pq_n = yq[(False, True)] / max(1, yq[(False, True)] + yq[(False, False)])
            cv = Counter((a[-1] in V, b[0] in V) for _, _, _, a, b in sub)
            f = lambda x: cv[(x, True)] / max(1, cv[(x, True)] + cv[(x, False)])
            print(f"   {label:28s} n={len(sub):5d} edgeMI={mi:.4f}  P(q|y)={pq_y:.3f} P(q|not y)={pq_n:.3f}  CVdiff={f(False)-f(True):+.3f}")
            return dict(label=label, n=len(sub), mi=mi, pq_y=pq_y, pq_n=pq_n, cvdiff=f(False) - f(True))
        res.append(summarize("uncertain spaces", unc))
        for i in range(5):
            sub = [r for r in cert if qs[i] <= r[1] <= qs[i + 1]] if i == 4 else [r for r in cert if qs[i] <= r[1] < qs[i + 1]]
            res.append(summarize(f"certain, gap {qs[i]:.2f}..{qs[i+1]:.2f}", sub))
        wide = [r for r in cert if r[1] >= np.quantile(gaps, 0.95)]
        res.append(summarize(f"certain, widest 5% (>= {np.quantile(gaps, 0.95):.2f})", wide))
        out[lang] = res
    json.dump(out, open(v.OUT / "a16_gap_coupling.json", "w"), indent=1)

if __name__ == "__main__":
    sys.exit(main())
