"""A04 - Currier languages, scribes, sections: what drives the variation between pages?

Page feature vector = relative frequencies of glyph-unit bigrams (cuva scheme, incl. word
boundary marker) -> robust for pages of >= 80 words.  Analyses:
  1. PCA + unsupervised 2-means: does it recover Currier A/B?
  2. distance-based variance partition (PERMANOVA R^2) for factors: language, scribe, section
  3. the natural experiment: same scribe/different topic  vs  same topic/different scribe
  4. marker words: most A-specific / B-specific words and suffixes
  5. within-language drift along the physical page order (is 'B-ness' a continuum?)
"""
import json
import math
import sys
from collections import Counter, defaultdict

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

import voynich as v

rng = np.random.default_rng(3)
MIN_WORDS = 80


def page_table(loci):
    pages = defaultdict(lambda: dict(words=[], lang="?", hand="?", sec="?", quire="?"))
    order = []
    for l in loci:
        p = pages[l.page]
        if l.page not in order:
            order.append(l.page)
        p["words"] += [w for w in l.words if v.is_clean(w)]
        # majority values (text tags can switch inside a page) -> keep first non-?
        for k, val in (("lang", l.lang), ("hand", l.hand)):
            if p[k] == "?" and val != "?":
                p[k] = val
        p["sec"], p["quire"] = l.section, l.quire
    return pages, order


def features(pages, names):
    vocab = Counter()
    docs = []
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
    X = X / X.sum(1, keepdims=True)
    return np.sqrt(X), keys  # Hellinger transform


def permanova_r2(D2, labels, nperm=999):
    """R^2 and permutation p-value for one factor from a squared-distance matrix."""
    labels = np.asarray(labels)
    n = len(labels)

    def ss_within(lab):
        s = 0.0
        for g in np.unique(lab):
            idx = np.where(lab == g)[0]
            if len(idx) > 1:
                s += D2[np.ix_(idx, idx)].sum() / (2 * len(idx))
        return s

    sst = D2.sum() / (2 * n)
    r2 = 1 - ss_within(labels) / sst
    perm = [1 - ss_within(rng.permutation(labels)) / sst for _ in range(nperm)]
    p = (1 + sum(x >= r2 for x in perm)) / (nperm + 1)
    return r2, p, float(np.mean(perm))


def main():
    loci = v.load()
    pages, order = page_table(loci)
    names = [n for n in order if len(pages[n]["words"]) >= MIN_WORDS]
    X, keys = features(pages, names)
    lang = [pages[n]["lang"] for n in names]
    hand = [pages[n]["hand"] for n in names]
    sec = [pages[n]["sec"] for n in names]
    print(f"pages with >= {MIN_WORDS} words: {len(names)}; features: {len(keys)}")

    # 1. PCA + KMeans
    pca = PCA(6).fit(X)
    Z = pca.transform(X)
    print("PCA explained variance:", np.round(pca.explained_variance_ratio_, 3))
    km = KMeans(2, n_init=20, random_state=0).fit(X)
    known = [i for i, l in enumerate(lang) if l in "AB"]
    agree = np.mean([(km.labels_[i] == 0) == (lang[i] == "A") for i in known])
    print(f"2-means vs Currier A/B agreement: {max(agree, 1 - agree):.3f} on {len(known)} pages")
    for k in (2, 3, 4, 5, 6):
        km_k = KMeans(k, n_init=20, random_state=0).fit(X)
        tab = Counter((int(c), f"{s}/{l}/{h}") for c, s, l, h in zip(km_k.labels_, sec, lang, hand))
        print(f" k={k} inertia={km_k.inertia_:.3f}")
        for c in range(k):
            print("    cluster", c, {g: n for (cc, g), n in sorted(tab.items()) if cc == c})

    # 2. variance partition
    D2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(-1)
    out = {}
    for fname, lab in (("language", lang), ("scribe", hand), ("section", sec),
                       ("scribe+section", [h + s for h, s in zip(hand, sec)])):
        r2, p, null = permanova_r2(D2, lab)
        out[fname] = dict(r2=r2, p=p, null_r2=null, levels=len(set(lab)))
        print(f"PERMANOVA {fname:15s} R2={r2:.3f} (null {null:.3f}) p={p:.3f} levels={len(set(lab))}")

    # 3. natural experiment: centroid distances between groups
    groups = defaultdict(list)
    for i, n in enumerate(names):
        groups[(sec[i], lang[i], hand[i])].append(i)
    big = {g: idx for g, idx in groups.items() if len(idx) >= 4}
    print("\ngroups (section, lang, scribe): pages")
    for g, idx in sorted(big.items()):
        print("  ", g, len(idx))

    def dist(g1, g2, nboot=300):
        a, b = big[g1], big[g2]
        d = []
        for _ in range(nboot):
            ia, ib = rng.choice(a, len(a)), rng.choice(b, len(b))
            d.append(np.linalg.norm(X[ia].mean(0) - X[ib].mean(0)))
        return float(np.mean(d)), float(np.std(d))

    def within(g, nboot=300):
        a = big[g]
        d = []
        for _ in range(nboot):
            perm = rng.permutation(a)
            h = len(a) // 2
            d.append(np.linalg.norm(X[perm[:h]].mean(0) - X[perm[h:2 * h]].mean(0)))
        return float(np.mean(d))

    gl = sorted(big)
    print("\ncentroid Hellinger distances (diag = split-half within-group baseline):")
    print(" " * 26 + "".join(f"{'/'.join(g)[:11]:>12s}" for g in gl))
    mat = {}
    for g1 in gl:
        row = []
        for g2 in gl:
            d = within(g1) if g1 == g2 else dist(g1, g2)[0]
            mat["/".join(g1) + "|" + "/".join(g2)] = d
            row.append(d)
        print(f"{'/'.join(g1):26s}" + "".join(f"{d:12.3f}" for d in row))
    out["centroid_dist"] = mat

    # 4. marker words & endings
    wa, wb = Counter(), Counter()
    for n in pages:
        (wa if pages[n]["lang"] == "A" else wb if pages[n]["lang"] == "B" else Counter()).update(pages[n]["words"])
    na, nb = sum(wa.values()), sum(wb.values())

    def lor(w):
        return math.log2(((wa[w] + 0.5) / na) / ((wb[w] + 0.5) / nb))

    common = [w for w in set(wa) | set(wb) if wa[w] + wb[w] >= 40]
    common.sort(key=lor)
    print(f"\nA tokens {na}, B tokens {nb}; shared types {len(set(wa) & set(wb))} of A {len(wa)} / B {len(wb)}")
    print("most B-specific words:", " ".join(f"{w}({wa[w]}/{wb[w]})" for w in common[:30]))
    print("most A-specific words:", " ".join(f"{w}({wa[w]}/{wb[w]})" for w in common[-30:]))
    for k in (2, 3):
        ea = Counter(w[-k:] for w, c in wa.items() for _ in range(c) if len(w) >= k)
        eb = Counter(w[-k:] for w, c in wb.items() for _ in range(c) if len(w) >= k)
        ends = [e for e in set(ea) | set(eb) if ea[e] + eb[e] >= 100]
        ends.sort(key=lambda e: math.log2(((ea[e] + 0.5) / na) / ((eb[e] + 0.5) / nb)))
        print(f"endings[{k}] B-specific:", " ".join(f"{e}({1000*ea[e]/na:.0f}/{1000*eb[e]/nb:.0f})" for e in ends[:12]),
              "| A-specific:", " ".join(f"{e}({1000*ea[e]/na:.0f}/{1000*eb[e]/nb:.0f})" for e in ends[-12:]))

    # 5. continuum: project every page on the A-B axis (PC1) in physical order
    pc1 = Z[:, 0]
    if np.mean([pc1[i] for i in known if lang[i] == "B"]) < np.mean([pc1[i] for i in known if lang[i] == "A"]):
        pc1 = -pc1
    print("\npage PC1 ('B-ness') in manuscript order:")
    for n, x, l, h, s in zip(names, pc1, lang, hand, sec):
        print(f"  {n:7s} {s:11s} L={l} H={h} pc1={x:+.3f} " + "#" * int(40 * (x - pc1.min()) / (pc1.max() - pc1.min())))
    out["pc1"] = {n: float(x) for n, x in zip(names, pc1)}
    (v.OUT / "a04_sections_scribes.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
