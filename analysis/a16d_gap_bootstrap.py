"""A16d - edge coupling vs physical gap with page-bootstrap confidence intervals, per Currier
language and per scribe; also the two-reader robustness check (ZL certain spaces only vs. pairs
whose gap exceeds half a box height, where no transcriber could doubt the space)."""
import json
import random
import sys
from collections import Counter, defaultdict

import numpy as np

import voynich as v
from a08_boundary import mi_counts
from gapdata import pairs

rng = np.random.default_rng(11)
random.seed(11)
NB = 5


def mi_corr(ps, nshuf=8):
    raw = mi_counts(Counter(ps))
    xs = [p[0] for p in ps]
    ys = [p[1] for p in ps]
    b = []
    for _ in range(nshuf):
        random.shuffle(ys)
        b.append(mi_counts(Counter(zip(xs, ys))))
    return raw - float(np.mean(b))


def curve(rows, edges):
    out = []
    for i in range(len(edges) - 1):
        sub = [(r.a[-1], r.b[0]) for r in rows if edges[i] <= r.gap < edges[i + 1] or (i == len(edges) - 2 and r.gap == edges[-1])]
        out.append(mi_corr(sub) if len(sub) > 200 else float("nan"))
    return out


def main():
    P = [p for p in pairs() if p.boundary == "certain" and len(p.a) >= 3 and len(p.b) >= 3]
    out = {}
    groups = {"A": lambda p: p.lang == "A", "B": lambda p: p.lang == "B",
              "scribe1": lambda p: p.hand == "1", "scribe2": lambda p: p.hand == "2", "scribe3": lambda p: p.hand == "3"}
    for name, pred in groups.items():
        rows = [p for p in P if pred(p)]
        gaps = np.array([r.gap for r in rows])
        edges = np.quantile(gaps, np.linspace(0, 1, NB + 1))
        mids = [float(np.median([r.gap for r in rows if edges[i] <= r.gap <= edges[i + 1]])) for i in range(NB)]
        point = curve(rows, edges)
        by_page = defaultdict(list)
        for r in rows:
            by_page[r.page].append(r)
        pg = list(by_page)
        boots = []
        for _ in range(200):
            samp = [r for k in rng.choice(len(pg), len(pg)) for r in by_page[pg[k]]]
            boots.append(curve(samp, edges))
        boots = np.array(boots)
        lo, hi = np.nanpercentile(boots, [2.5, 97.5], axis=0)
        slope = [np.polyfit(mids, b, 1)[0] for b in boots if not np.isnan(b).any()]
        out[name] = dict(n=len(rows), pages=len(pg), edges=edges.tolist(), mids=mids, mi=point, lo=lo.tolist(), hi=hi.tolist(),
                         slope_ci=[float(np.percentile(slope, 2.5)), float(np.percentile(slope, 97.5))])
        print(f"{name:8s} n={len(rows):5d} pages={len(pg):3d} gap medians {np.round(mids, 2).tolist()}")
        print("         MI   " + " ".join(f"{m:.3f}[{a:.3f},{b:.3f}]" for m, a, b in zip(point, lo, hi)))
        print(f"         slope (bits per box-height of gap) 95% CI: [{out[name]['slope_ci'][0]:.3f}, {out[name]['slope_ci'][1]:.3f}]")
    # only unmistakable spaces
    for lang in "AB":
        rows = [p for p in P if p.lang == lang and p.gap >= 0.5]
        gaps = np.array([r.gap for r in rows])
        edges = np.quantile(gaps, [0, 1 / 3, 2 / 3, 1])
        c = curve(rows, edges)
        out[f"{lang}_gap_ge_0.5"] = dict(n=len(rows), edges=edges.tolist(), mi=c)
        print(f"{lang} only gaps >= 0.5 box heights: n={len(rows)} terciles {np.round(edges, 2).tolist()} MI {np.round(c, 3).tolist()}")
    json.dump(out, open(v.OUT / "a16d_gap_bootstrap.json", "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
