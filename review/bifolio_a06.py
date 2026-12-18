import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Independent recompute of a06 categories and headline means, plus controls.

Uses analysis/voynich.py only for loading and glyph recoding (module has no __main__ work at import).
Features re-implemented here: cuva bigrams with ^/$ word boundaries, global count>=40 key filter,
row-normalisation over kept keys, Hellinger = sqrt. Distance = Euclidean norm of difference.
"""
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np

sys.path.insert(0, _ROOT + "/analysis")
import voynich as v  # noqa: E402

MIN_WORDS = 80
CATS = ("same-folio", "same-bifolio", "same-quire", "other-quire")
rng = np.random.default_rng(20250101)

loci = v.load()
pages, order = {}, []
for l in loci:
    if l.page not in pages:
        pages[l.page] = dict(words=[], lang=None, hand=None)
        order.append(l.page)
    p = pages[l.page]
    p["words"] += [w for w in l.words if v.is_clean(w)]
    if l.lang != "?":
        p["lang"] = l.lang
    if p["hand"] is None and l.hand != "?":
        p["hand"] = l.hand
    p["sec"], p["quire"], p["bif"] = l.section, l.quire, l.bifolio
    p["folio"] = re.match(r"f(\d+|Ros)", l.page).group(1)

names = [n for n in order if len(pages[n]["words"]) >= MIN_WORDS]
print("pages total:", len(order), "pages >=80 clean words:", len(names))

vocab, docs = Counter(), []
for n in names:
    c = Counter()
    for w in pages[n]["words"]:
        s = "^" + v.recode(w, "cuva") + "$"
        for a, b in zip(s, s[1:]):
            c[a + b] += 1
    docs.append(c)
    vocab.update(c)
keys = [k for k, cnt in vocab.items() if cnt >= 40]
X = np.array([[d[k] for k in keys] for d in docs], dtype=float)
X = np.sqrt(X / X.sum(1, keepdims=True))
print("bigram keys kept:", len(keys))


def cat(a, b):
    if a["quire"] != b["quire"]:
        return "other-quire"
    if a["folio"] == b["folio"]:
        return "same-folio"
    if a["bif"] == b["bif"]:
        return "same-bifolio"
    return "same-quire"


def pair_table(filter_fn=lambda a, b: True):
    rows = []
    tot = Counter()
    for i, j in combinations(range(len(names)), 2):
        a, b = pages[names[i]], pages[names[j]]
        tot["all"] += 1
        if a["sec"] != b["sec"]:
            tot["sec-mismatch"] += 1
            continue
        if a.get("lang") != b.get("lang"):
            tot["lang-mismatch"] += 1
            continue
        if not filter_fn(a, b):
            tot["filtered"] += 1
            continue
        d = float(np.linalg.norm(X[i] - X[j]))
        rows.append((i, j, cat(a, b), d, a["sec"], a.get("lang"), a["hand"], b["hand"]))
    return rows, tot


def summarize(rows, title):
    print(title)
    for c in CATS:
        x = np.array([r[3] for r in rows if r[2] == c])
        if len(x):
            print(f"  {c:13s} n={len(x):5d} mean={x.mean():.4f} se={x.std()/np.sqrt(len(x)):.4f}")
        else:
            print(f"  {c:13s} n=0")


rows, tot = pair_table()
print("pair bookkeeping:", dict(tot), "included:", len(rows))
summarize(rows, "A) a06 as coded (None==None lang allowed):")

none_rows = [r for r in rows if r[5] is None]
summarize(none_rows, "B) included pairs with lang None (both pages unknown language):")
print("  pages with lang None among names:", sorted(n for n in names if pages[n].get("lang") is None))

known_rows = [r for r in rows if r[5] is not None]
summarize(known_rows, "C) known-language pairs only:")

groups = defaultdict(list)
for r in rows:
    groups[(r[4], r[5])].append(r)
print("D) per (sec,lang) group, all pair counts:")
for g in sorted(groups, key=str):
    cnt = Counter(r[2] for r in groups[g])
    print(" ", g, {c: cnt.get(c, 0) for c in CATS})

# Herbal A group, the basis of the NOTES headline
HA = [r for r in rows if r[4] == "herbal" and r[5] == "A"]
print("\nE) herbal/A pooled:")
summarize(HA, "  herbal/A:")
print("  hands among herbal/A pages:", Counter(pages[n]["hand"] for n in names if pages[n]["sec"] == "herbal" and pages[n].get("lang") == "A"))

# Same-hand restriction
HA_hand = [r for r in HA if r[6] == r[7]]
summarize(HA_hand, "F) herbal/A restricted to pairs with equal hand:")

# Page-level jackknife on difference same-quire minus same-bifolio
def diff(rs):
    q = [r[3] for r in rs if r[2] == "same-quire"]
    b = [r[3] for r in rs if r[2] == "same-bifolio"]
    return np.mean(q) - np.mean(b)

obs = diff(HA)
pg_idx = sorted({r[0] for r in HA} | {r[1] for r in HA})
jk = []
for p in pg_idx:
    sub = [r for r in HA if r[0] != p and r[1] != p]
    jk.append(diff(sub))
jk = np.array(jk)
m = len(jk)
se = np.sqrt((m - 1) / m * np.sum((jk - jk.mean()) ** 2))
print(f"\nG) herbal/A same-quire minus same-bifolio = {obs:+.4f}, page-jackknife SE = {se:.4f}, pages involved = {m}")

# Within-quire permutation of bifolio labels among herbal/A pages (keeps quire & folio)
HA_pages = [n for n in names if pages[n]["sec"] == "herbal" and pages[n].get("lang") == "A"]
idx = {n: k for k, n in enumerate(names)}
by_quire = defaultdict(list)
for n in HA_pages:
    by_quire[pages[n]["quire"]].append(n)
perm_stats = []
for _ in range(2000):
    bif_perm = {}
    for q, ns in by_quire.items():
        vals = [pages[n]["bif"] for n in ns]
        rng.shuffle(vals)
        for n, val in zip(ns, vals):
            bif_perm[n] = val
    rs = []
    for i, j, _c, d, sec, lang, _h1, _h2 in HA:
        a = dict(pages[names[i]])
        b = dict(pages[names[j]])
        if names[i] in bif_perm:
            a["bif"] = bif_perm[names[i]]
        if names[j] in bif_perm:
            b["bif"] = bif_perm[names[j]]
        rs.append((i, j, cat(a, b), d))
    perm_stats.append(diff([(r[0], r[1], r[2], r[3]) for r in rs]))
perm_stats = np.array(perm_stats)
p_one = (1 + np.sum(perm_stats >= obs)) / (len(perm_stats) + 1)
print(f"H) within-quire bif-label permutation (2000): null mean={perm_stats.mean():+.4f} sd={perm_stats.std():.4f}, one-sided p={p_one:.4f}")

# Reproduce a06's pair-label permutation for comparison
a_b = np.array([r[3] for r in HA if r[2] == "same-bifolio"])
b_q = np.array([r[3] for r in HA if r[2] == "same-quire"])
pool = np.concatenate([a_b, b_q])
obs2 = b_q.mean() - a_b.mean()
cnt = 0
for _ in range(5000):
    rng.shuffle(pool)
    cnt += (pool[len(a_b):].mean() - pool[:len(a_b)].mean()) >= obs2
print(f"I) a06-style pair-label permutation for herbal/A: obs={obs2:+.4f}, p={(cnt+1)/5001:.4f} (n_bif={len(a_b)}, n_quire={len(b_q)})")
