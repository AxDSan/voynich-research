"""A15b - edge-glyph coupling PER WRITER (per unit), not pooled.

Pooling writers measures only the coupling they share; each writer of gibberish may have an
idiosyncratic habit.  For every Gaskell & Bowern writer we compute the within-line-shuffle-
corrected MI between the last letter of a word and the first letter of the next, and the
consonant/vowel alternation difference.  Every comparison corpus is cut into 37 pseudo-writers
with the SAME number of adjacent pairs as the real writers:
   Voynich (per scribe)  - contiguous real lines (own line structure kept)
   prose / generators    - words poured into the writer's own line-length template
"""
import json, random, sys, unicodedata
from collections import Counter
import numpy as np
import voynich as v
from a08_boundary import mi_counts
from a15_gibberish_edge import read_lines, VOW

random.seed(33)
NSH = 300

def excess(lines, vowel):
    pairs = [(a[-1], b[0]) for ln in lines for a, b in zip(ln, ln[1:])]
    if len(pairs) < 60: return None
    def cvd(ps):
        c = Counter((vowel(a), vowel(b)) for a, b in ps)
        f = lambda x: c[(x, True)] / max(1, c[(x, True)] + c[(x, False)])
        return f(False) - f(True)
    mi = mi_counts(Counter(pairs)); cv = cvd(pairs)
    sm, sc = [], []
    for _ in range(NSH):
        ps = []
        for ln in lines:
            s = random.sample(ln, len(ln))
            ps += [(a[-1], b[0]) for a, b in zip(s, s[1:])]
        sm.append(mi_counts(Counter(ps))); sc.append(cvd(ps))
    return dict(n=len(pairs), mi=mi - float(np.mean(sm)), z=(mi - np.mean(sm)) / np.std(sm), cv=cv - float(np.mean(sc)))

def summarise(name, res, out):
    res = [r for r in res if r]
    mi = np.array([r["mi"] for r in res]); w = np.array([r["n"] for r in res]); cv = np.array([r["cv"] for r in res])
    boot = [np.average(mi[idx], weights=w[idx]) for idx in (np.random.default_rng(i).integers(0, len(mi), len(mi)) for i in range(2000))]
    out[name] = dict(units=len(res), mean=float(mi.mean()), wmean=float(np.average(mi, weights=w)), median=float(np.median(mi)),
                     ci=[float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))], frac_pos=float((mi > 0).mean()),
                     cv_mean=float(np.average(cv, weights=w)), pairs_per_unit=float(w.mean()))
    o = out[name]
    print(f"{name:34s} units={o['units']:2d} pairs/unit={o['pairs_per_unit']:5.0f}  edge MI excess: weighted mean {o['wmean']:+.3f} "
          f"[{o['ci'][0]:+.3f},{o['ci'][1]:+.3f}] median {o['median']:+.3f} positive {100*o['frac_pos']:.0f}%   CV-alternation excess {o['cv_mean']:+.3f}", flush=True)

def main():
    out = {}
    gdir = v.ROOT / "data/controls/gibberish_gb2022"
    writers = {p.stem: read_lines(p.read_text(encoding="utf-8")) for p in sorted(gdir.glob("*.txt"))}
    writers = {k: d for k, d in writers.items() if sum(len(l) - 1 for l in d) >= 60}
    lv = lambda c: c in VOW
    summarise("HUMAN GIBBERISH (per writer)", [excess(d, lv) for d in writers.values()], out)
    templates = list(writers.values())
    # Voynich per scribe: contiguous real lines with the same number of pairs
    isv = lambda c: c in "oayeCSEU"
    loci = v.paragraph_loci(v.load(uncertain_as_space=False))
    for nm, pred in (("Voynich scribe 1 (A)", lambda l: l.hand == "1"), ("Voynich scribe 2 (B)", lambda l: l.hand == "2"),
                     ("Voynich scribe 3 (B)", lambda l: l.hand == "3")):
        lines = [[v.recode(w, "cuva") for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and pred(l)]
        lines = [l for l in lines if len(l) >= 3]
        res, pos = [], 0
        step = max(1, (len(lines) - 80) // len(templates))
        for i, t in enumerate(templates):
            need = sum(len(l) - 1 for l in t)
            block, k, got = [], i * step, 0
            while got < need and k < len(lines):
                block.append(lines[k]); got += len(lines[k]) - 1; k += 1
            res.append(excess(block, isv))
        summarise(nm, res, out)
    def pour(ws, t, start):
        it = iter(ws[start:]); blk = []
        try:
            for ln in t: blk.append([next(it) for _ in ln])
        except StopIteration: pass
        return blk
    for name, ws in v.reference_corpora(min_words=30000):
        if name.startswith("SYN"):
            vow = isv; ws = [v.recode(w, "cuva") for w in ws]
        else:
            vow = lambda c: unicodedata.normalize("NFD", c)[0] in VOW
        step = (len(ws) - 800) // len(templates)
        summarise(name, [excess(pour(ws, t, i * step), vow) for i, t in enumerate(templates)], out)
    json.dump(out, open(v.OUT / "a15b_per_writer.json", "w"), indent=1)

if __name__ == "__main__":
    sys.exit(main())
