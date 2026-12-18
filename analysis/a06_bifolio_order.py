"""A06 - codicology from statistics: is the bifolio (not the quire sequence) the unit of writing?

For every pair of pages inside the same section+language, measure Hellinger distance of glyph
bigram profiles and classify the pair by physical relation:
   same-folio (recto/verso), same-bifolio (conjugate leaf), same-quire (other bifolio),
   other-quire.
If text was written bifolio by bifolio before the sheets were nested/bound (and later
re-ordered), conjugate leaves should be about as similar as recto/verso of one leaf, and clearly
more similar than neighbouring leaves from other bifolios of the same quire.
"""
import json
import re
import sys
from collections import defaultdict
from itertools import combinations

import numpy as np

import voynich as v
from a04_sections_scribes import MIN_WORDS, features

rng = np.random.default_rng(0)


def main():
    loci = v.load()
    pages = defaultdict(lambda: dict(words=[]))
    order = []
    for l in loci:
        p = pages[l.page]
        if l.page not in order:
            order.append(l.page)
        p["words"] += [w for w in l.words if v.is_clean(w)]
        p.update(sec=l.section, quire=l.quire, bif=l.bifolio, folio=re.match(r"f(\d+|Ros)", l.page).group(1))
        if l.lang != "?":
            p["lang"] = l.lang
    names = [n for n in order if len(pages[n]["words"]) >= MIN_WORDS]
    X, _ = features(pages, names)
    cats = defaultdict(list)
    per_group = defaultdict(lambda: defaultdict(list))
    for i, j in combinations(range(len(names)), 2):
        a, b = pages[names[i]], pages[names[j]]
        if a["sec"] != b["sec"] or a.get("lang") is None or a.get("lang") != b.get("lang"):
            continue
        d = float(np.linalg.norm(X[i] - X[j]))
        if a["quire"] != b["quire"]:
            c = "other-quire"
        elif a["folio"] == b["folio"]:
            c = "same-folio"
        elif a["bif"] == b["bif"]:
            c = "same-bifolio"
        else:
            c = "same-quire"
        cats[c].append(d)
        per_group[(a["sec"], a.get("lang"))][c].append(d)
    out = {}
    print("ALL same-section pairs:")
    for c in ("same-folio", "same-bifolio", "same-quire", "other-quire"):
        x = np.array(cats[c])
        out[c] = dict(n=len(x), mean=float(x.mean()), se=float(x.std() / np.sqrt(len(x))))
        print(f"  {c:13s} n={len(x):5d} mean={x.mean():.4f} +- {x.std()/np.sqrt(len(x)):.4f}")
    for g, cc in sorted(per_group.items(), key=str):
        if len(cc["same-bifolio"]) < 4:
            continue
        print(g, " ".join(f"{c}: {np.mean(cc[c]):.4f} (n={len(cc[c])})" for c in
                          ("same-folio", "same-bifolio", "same-quire", "other-quire") if cc[c]))
        out[str(g)] = {c: (len(x), float(np.mean(x))) for c, x in cc.items()}
        # permutation test: same-bifolio vs same-quire
        a, b = np.array(cc["same-bifolio"]), np.array(cc["same-quire"])
        if len(a) >= 4 and len(b) >= 4:
            obs = b.mean() - a.mean()
            pool = np.concatenate([a, b])
            cnt = 0
            for _ in range(5000):
                rng.shuffle(pool)
                cnt += (pool[len(a):].mean() - pool[:len(a)].mean()) >= obs
            print(f"    same-quire minus same-bifolio = {obs:+.4f}, permutation p = {(cnt+1)/5001:.4f}")
    (v.OUT / "a06_bifolio.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
