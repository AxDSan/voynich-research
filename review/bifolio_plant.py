import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Independent recompute of a11 (herbal<->pharma same-plant percentile test).

Copies a11 scoring verbatim (a11 has no __main__ guard, so it is not imported).
Adds: tie counts at the observed score, a dependence-aware null (candidate h is re-drawn
uniformly from the same candidate pool each pair actually uses), and a two-sided p.
"""
import math
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, _ROOT + "/analysis")
import voynich as v  # noqa: E402

PAIRS = [("f1v", "f102r1", True), ("f18v", "f102r2", False), ("f19r", "f102v1", False), ("f23r", "f102r2", True),
         ("f32v", "f102r2", False), ("f37v", "f102r1", False), ("f39r", "f95r2", False), ("f47v", "f102r2", True),
         ("f48r", "f89v2", False), ("f48v", "f89v1", False), ("f90v2", "f100r", False), ("f90v1", "f100r", False),
         ("f96v", "f99r", False)]

loci = v.load()
page_words = defaultdict(list)
lang, sec = {}, {}
for l in loci:
    page_words[l.page] += [w for w in l.words if v.is_clean(w) and len(w) >= 3]
    if l.lang != "?":
        lang[l.page] = l.lang
    sec[l.page] = l.section
lang_of = lambda p: lang.get(p, "?")

df = Counter()
for p, ws in page_words.items():
    df.update(set(ws))
N = len(page_words)
idf = {w: math.log(N / c) for w, c in df.items()}
print("pages in page_words:", N, "vocabulary:", len(idf))


def score(a, b):
    sa, sb = set(page_words[a]), set(page_words[b])
    shared = sa & sb
    return sum(idf[w] for w in shared) / math.sqrt(sum(idf[w] for w in sa) * sum(idf[w] for w in sb))


def pool(h, q):
    return [p for p in page_words if sec.get(p) == "herbal" and lang_of(p) == lang_of(h) and p != q
            and len(page_words[p]) >= 30]


rows = []
for h, q, sure in PAIRS:
    cands = pool(h, q)
    sc = {p: score(p, q) for p in cands}
    s_h = sc[h]
    rank_first = sorted(sc.values(), reverse=True).index(s_h) + 1  # a11 convention
    n_gt = sum(1 for x in sc.values() if x > s_h)
    n_eq = sum(1 for x in sc.values() if x == s_h)
    rank_avg = n_gt + (n_eq + 1) / 2
    pct_a11 = 1 - (rank_first - 0.5) / len(cands)
    pct_avg = 1 - (rank_avg - 0.5) / len(cands)
    rows.append(dict(h=h, q=q, sure=sure, lang=lang_of(h), n=len(cands), rank=rank_first,
                     n_eq=n_eq, pct=pct_a11, pct_avg=pct_avg, pool=cands, q_scores=sc))
    print(f"{h:6s} ~ {q:7s} {'certain ' if sure else 'tentative'} lang={lang_of(h)} n={len(cands):3d} "
          f"score={s_h:.5f} rank={rank_first:3d} ties_incl_self={n_eq} pct={pct_a11:.5f} pct_avg_ties={pct_avg:.5f}")

pcts = np.array([r["pct"] for r in rows])
pcts_avg = np.array([r["pct_avg"] for r in rows])
obs = pcts.mean()
print(f"\nmean pct (a11 convention) = {obs:.5f}; mean pct (average-rank ties) = {pcts_avg.mean():.5f}")
sure_mask = np.array([r["sure"] for r in rows])
print(f"certain-only mean pct = {pcts[sure_mask].mean():.5f} (n={sure_mask.sum()})")

# (1) a11 null: 13 independent U(0,1)
rng = np.random.default_rng(1)
u = rng.uniform(size=(200000, len(pcts))).mean(1)
p_a11_style_one = float((u >= obs).mean())
p_a11_style_two = float((np.abs(u - 0.5) >= abs(obs - 0.5)).mean())
print(f"(1) independent-uniform null: one-sided P(null>=obs) = {p_a11_style_one:.4f}; two-sided = {p_a11_style_two:.4f}")

# (2) dependence-aware null: redraw each true herbal page uniformly from the same pool it was taken from
# (pools share reference pages, so per-query percentile vectors are correlated).
vecs = []
for r in rows:
    sc, n = r["q_scores"], r["n"]
    vals = np.array([sc[p] for p in r["pool"]])
    # percentile of each candidate c under the same a11 convention (rank = first index of its value)
    srt = np.sort(vals)[::-1]
    first_idx = {}
    for k, x in enumerate(srt):
        first_idx.setdefault(float(x), k + 1)
    vecs.append(np.array([1 - (first_idx[float(x)] - 0.5) / n for x in vals]))
null2 = np.empty(100000)
for k in range(len(null2)):
    draws = [vec[rng.integers(len(vec))] for vec in vecs]
    null2[k] = np.mean(draws)
p2_one = float((null2 >= obs).mean())
p2_two = float((np.abs(null2 - 0.5) >= abs(obs - 0.5)).mean())
print(f"(2) pool-redraw null (shared-reference aware): mean={null2.mean():.4f} sd={null2.std():.4f}; "
      f"one-sided P(>=obs)={p2_one:.4f}; two-sided={p2_two:.4f}")

# Reference-page clustering
refs = Counter(r["q"] for r in rows)
print("reference page usage:", dict(refs))
print("mean pct over distinct reference pages (cluster mean):",
      round(float(np.mean([np.mean([r["pct"] for r in rows if r["q"] == q]) for q in refs])), 5), "n_clusters =", len(refs))
