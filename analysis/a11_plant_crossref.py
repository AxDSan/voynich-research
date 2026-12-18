"""A11 - semantic anchor test: herbal pages vs. the pharma pages that show the SAME plant
(identifications by Petersen / FSG / Stolfi / Landini recorded in the ZL file comments).

If the text is about the drawings, a herbal page should share more (rare) vocabulary with the
pharma page showing the same plant than other herbal pages of the same scribe/language do.
Statistic: idf-weighted shared-type score; rank of the true herbal page among all candidate
herbal pages (same Currier language) for each pharma page; one-sided permutation p-value on the
mean percentile."""
import json, math, random, sys
from collections import Counter, defaultdict
import numpy as np
import voynich as v

random.seed(3)
PAIRS = [("f1v", "f102r1", True), ("f18v", "f102r2", False), ("f19r", "f102v1", False), ("f23r", "f102r2", True),
         ("f32v", "f102r2", False), ("f37v", "f102r1", False), ("f39r", "f95r2", False), ("f47v", "f102r2", True),
         ("f48r", "f89v2", False), ("f48v", "f89v1", False), ("f90v2", "f100r", False), ("f90v1", "f100r", False),
         ("f96v", "f99r", False)]  # (herbal page, page with same plant, identification marked certain?)

loci = v.load()
page_words = defaultdict(list)
meta = {}
for l in loci:
    page_words[l.page] += [w for w in l.words if v.is_clean(w) and len(w) >= 3]
    meta[l.page] = (l.section, l.lang if l.lang != "?" else meta.get(l.page, ("", "?"))[1], l.hand)
df = Counter()
for p, ws in page_words.items():
    df.update(set(ws))
N = len(page_words)
idf = {w: math.log(N / c) for w, c in df.items()}

def score(a, b):
    sa, sb = set(page_words[a]), set(page_words[b])
    shared = sa & sb
    return sum(idf[w] for w in shared) / math.sqrt(sum(idf[w] for w in sa) * sum(idf[w] for w in sb))

pcts, rows = [], []
for h, q, sure in PAIRS:
    cands = [p for p in page_words if meta[p][0] == "herbal" and meta[p][1] == meta[h][1] and p != q and len(page_words[p]) >= 30]
    sc = {p: score(p, q) for p in cands}
    rank = sorted(sc.values(), reverse=True).index(sc[h]) + 1
    pct = 1 - (rank - 0.5) / len(cands)
    pcts.append(pct)
    shared = sorted(set(page_words[h]) & set(page_words[q]), key=lambda w: -idf[w])[:8]
    rows.append((h, q, sure, rank, len(cands), pct, shared))
    print(f"{h:6s} ~ {q:7s} {'certain ' if sure else 'tentative'} rank {rank:3d}/{len(cands)} pct={pct:.2f} rarest shared: {' '.join(shared)}")
obs = float(np.mean(pcts))
# null: mean of 13 uniform percentiles
null = np.random.default_rng(0).uniform(size=(200000, len(pcts))).mean(1)
p = float((null >= obs).mean())
print(f"mean percentile = {obs:.3f} (0.5 expected by chance); one-sided p = {p:.4f}")
sure = [x for x, r in zip(pcts, rows) if r[2]]
print(f"certain identifications only: mean percentile {np.mean(sure):.3f} (n={len(sure)})")
json.dump(dict(mean_percentile=obs, p=p, rows=[(r[0], r[1], r[2], r[3], r[4], r[5]) for r in rows]),
          open(v.OUT / "a11_plant_crossref.json", "w"), indent=1)
