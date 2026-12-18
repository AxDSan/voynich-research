"""E4 - Are the zodiac-page labels a counting or calendar system?

Each zodiac page has about 30 labelled figures in rings.  If the labels were ordinals (degrees
1..30, days of the month, numerals), then
  T1  the label at ring position k on one sign would resemble the label at position k on another
      sign (after the best rotation / direction), beyond a within-ring permutation null;
  T2  neighbouring labels would resemble each other (21, 22, 23 share a part);
  T3  similarity would return at a fixed lag (10 for a decimal system, 7 for weekday letters).
The same statistics are computed on positive controls laid out on the same rings: Roman numerals
and Latin number words 1..30, each with 15% of characters corrupted.

Similarity = 1 - Levenshtein / max length, on CUVA glyph units (labels) or letters (controls).
"""
import json
import random
import re
from collections import Counter, defaultdict

import numpy as np

import voynich as v

random.seed(4)
rng = np.random.default_rng(4)
SIGNS = {"f70v2": "Pisces", "f70v1": "Aries (dark)", "f71r": "Aries (light)", "f71v": "Taurus (light)",
         "f72r1": "Taurus (dark)", "f72r2": "Gemini", "f72r3": "Cancer", "f72v3": "Leo", "f72v2": "Virgo",
         "f72v1": "Libra", "f73r": "Scorpio", "f73v": "Sagittarius"}


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def sim(a, b):
    return 1.0 - lev(a, b) / max(len(a), len(b), 1)


def rings_of(page, loci):
    """Runs of Lz loci between circular-text loci, in file order; each label = tuple of glyph units."""
    rings, cur = [], []
    for l in loci:
        if l.page != page:
            continue
        if l.ltype == "Lz":
            g = tuple(x for w in l.words for x in v.glyphs(w.replace("?", "").replace("*", ""), "cuva"))
            m = re.match(r"<!(\d\d):(\d\d)>", l.raw)
            clock = (int(m.group(1)) % 12) * 60 + int(m.group(2)) if m else None
            if g:
                cur.append(dict(g=g, clock=clock, text=".".join(l.words)))
        elif cur:
            rings.append(cur)
            cur = []
    if cur:
        rings.append(cur)
    return [r for r in rings if len(r) >= 4]          # a lone extra label is not a ring


def alignments(na, nb):
    """Index array J[alignment, i]: the label of ring B paired with label i of ring A, for
    every rotation and both directions; alignment 0 is 'as laid out'."""
    base = np.round(np.arange(na) * nb / na).astype(int)
    return np.array([(base * d + r) % nb for d in (1, -1) for r in range(nb)])


def t1(pages, n_perm=2000):
    """Cross-page positional alignment, ring by ring, for pages with the same ring layout
    (ring sizes within one label of each other).  Statistic: mean similarity of rank-aligned
    labels, at the best rotation / direction and 'as laid out'; null: labels of ring B
    permuted (the best alignment is searched again in every permutation)."""
    names = list(pages)
    obs_best = obs_id = 0.0
    null_best = np.zeros(n_perm)
    null_id = np.zeros(n_perm)
    n_pairs = 0
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            A, B = pages[names[a]], pages[names[b]]
            if len(A) != len(B) or any(abs(len(x) - len(y)) > 1 for x, y in zip(A, B)):
                continue
            for RA, RB in zip(A, B):
                S = np.array([[sim(x["g"], y["g"]) for y in RB] for x in RA])
                J = alignments(len(RA), len(RB))
                i = np.arange(len(RA))
                al = S[i[None, :], J].mean(axis=1)
                obs_best += al.max()
                obs_id += al[0]
                n_pairs += 1
                perms = np.array([rng.permutation(len(RB)) for _ in range(n_perm)])
                nl = S[i[None, None, :], perms[:, J]].mean(axis=2)          # (n_perm, n_align)
                null_best += nl.max(axis=1)
                null_id += nl[:, 0]
    if not n_pairs:
        return None
    z = lambda o, nl: (o - nl.mean()) / nl.std()
    p = lambda o, nl: (1 + (nl >= o).sum()) / (1 + len(nl))
    return dict(ring_pairs=n_pairs, best_alignment=dict(obs=obs_best / n_pairs, null=float(null_best.mean() / n_pairs), z=float(z(obs_best, null_best)), p=float(p(obs_best, null_best))),
                as_transcribed=dict(obs=obs_id / n_pairs, null=float(null_id.mean() / n_pairs), z=float(z(obs_id, null_id)), p=float(p(obs_id, null_id))))


def t0(pages):
    """Alignment-free: for every label, its best similarity to any label of another page,
    averaged over labels and page pairs; and the share of labels with an exact match on the
    other page.  A shared set of ordinals gives values near the controls'."""
    names = list(pages)
    nn, exact = [], []
    for a in names:
        for b in names:
            if a == b:
                continue
            LB = [y["g"] for r in pages[b] for y in r]
            if not LB:
                continue
            for r in pages[a]:
                for x in r:
                    s = max(sim(x["g"], y) for y in LB)
                    nn.append(s)
                    exact.append(s == 1.0)
    return dict(nn_similarity=float(np.mean(nn)), exact_share=float(np.mean(exact)))


def lag_profile(pages, lags=range(1, 11), n_perm=2000, min_ring=15):
    """z of the mean similarity between labels `lag` apart along a ring (circular), against
    permutation of the labels within their ring."""
    out = {}
    rings = [r for rs in pages.values() for r in rs]
    mats = [np.array([[sim(x["g"], y["g"]) for y in r] for x in r]) for r in rings]
    for lag in lags:
        use = [(m, len(r)) for m, r in zip(mats, rings) if len(r) >= (min_ring if lag > 1 else 4) and len(r) > 2 * lag]
        if not use:
            continue
        def stat(perms):
            tot = cnt = 0
            for (m, n), pm in zip(use, perms):
                i = np.arange(n)
                tot += m[pm[i], pm[(i + lag) % n]].sum()
                cnt += n
            return tot / cnt
        obs = stat([np.arange(n) for _, n in use])
        null = np.array([stat([rng.permutation(n) for _, n in use]) for _ in range(n_perm)])
        out[lag] = dict(obs=float(obs), null=float(null.mean()), z=float((obs - null.mean()) / null.std()), p=float((1 + (null >= obs).sum()) / (1 + n_perm)), rings=len(use))
    return out


ROMAN = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
LATIN = "unus duo tres quattuor quinque sex septem octo novem decem undecim duodecim tredecim quattuordecim quindecim sedecim septendecim duodeviginti undeviginti viginti vigintiunus vigintiduo vigintitres vigintiquattuor vigintiquinque vigintisex vigintiseptem duodetriginta undetriginta triginta".split()


def roman(n):
    s = ""
    for val, sym in ROMAN:
        while n >= val:
            s += sym
            n -= val
    return s


def control(pages, system, noise=0.15):
    """Same ring layout; labels = numerals 1..N running through the rings of a page, each page
    with its own random starting position per ring and direction; characters corrupted at `noise`."""
    alpha = "abcdefghiklmnopqrstuvx"
    out = {}
    for name, rs in pages.items():
        k = 1
        new = []
        for r in rs:
            n = len(r)
            labs = []
            for _ in range(n):
                s = roman(k) if system == "roman" else LATIN[(k - 1) % 30]
                s = "".join(random.choice(alpha) if random.random() < noise else c for c in s)
                labs.append(dict(g=tuple(s), clock=None, text=s))
                k += 1
            start, d = random.randrange(n), random.choice((1, -1))
            new.append([labs[(start + d * i) % n] for i in range(n)])
        out[name] = new
    return out


def text_baseline(loci, pages):
    """Ordinary running text cut to the same ring sizes: consecutive words of the circular text
    of the zodiac pages (same scribe, same pages), as a measure of what local reuse alone gives."""
    words = [tuple(v.glyphs(w, "cuva")) for l in loci if l.page in pages and l.ltype.startswith("C") for w in l.words if v.is_clean(w)]
    out, k = {}, 0
    for name, rs in pages.items():
        new = []
        for r in rs:
            seg = words[k:k + len(r)]
            k += len(r)
            if len(seg) == len(r):
                new.append([dict(g=g, clock=None, text="") for g in seg])
        out[name] = new
    return out


if __name__ == "__main__":
    loci = v.load()
    pages = {p: rings_of(p, loci) for p in SIGNS}
    res = {"layout": {}}
    print("== ring layout (labels per ring, file order)")
    for p, rs in pages.items():
        print(f"   {p:6s} {SIGNS[p]:15s} rings {[len(r) for r in rs]}  first clock {[r[0]['clock'] for r in rs]}")
        res["layout"][p] = [len(r) for r in rs]
    full = {p: rs for p, rs in pages.items() if sum(len(r) for r in rs) >= 25}
    half = {p: rs for p, rs in pages.items() if sum(len(r) for r in rs) < 25}

    labels = [x["text"] for rs in pages.values() for r in rs for x in r]
    cnt = Counter(labels)
    bypage = defaultdict(set)
    for p, rs in pages.items():
        for r in rs:
            for x in r:
                bypage[x["text"]].add(p)
    multi = {t: sorted(ps) for t, ps in bypage.items() if len(ps) > 1}
    print(f"\n== repetition: {len(labels)} labels, {len(cnt)} distinct; {sum(1 for c in cnt.values() if c == 1)} occur once; "
          f"{len(multi)} label types occur on more than one page: {dict(list(multi.items())[:12])}")
    res["repetition"] = dict(n=len(labels), distinct=len(cnt), once=sum(1 for c in cnt.values() if c == 1), on_several_pages=multi)
    first = Counter(x["g"][0] for rs in pages.values() for r in rs for x in r)
    print("   first glyph:", first.most_common(6))

    sets = {"Voynich zodiac labels": (full, half), "running text of the same pages (baseline)": (text_baseline(loci, full), text_baseline(loci, half))}
    for system, noise in (("roman", 0.15), ("latin", 0.15), ("roman", 0.40), ("latin", 0.40)):
        sets[f"control: {system} numerals 1..30, {int(100 * noise)}% of characters corrupted"] = (control(full, system, noise), control(half, system, noise))
    for name, (F, H) in sets.items():
        print(f"\n== {name}")
        r = {}
        r["T1_full_pages"] = t1(F)
        r["T1_half_pages"] = t1(H) if H and all(H.values()) else None
        allp = dict(F)
        allp.update(H)
        r["T0"] = t0(allp)
        print(f"   T0 nearest label on another page: mean similarity {r['T0']['nn_similarity']:.3f}; exact match {100 * r['T0']['exact_share']:.1f}%")
        r["lags"] = lag_profile(allp)
        for k in ("T1_full_pages", "T1_half_pages"):
            if r[k]:
                b, a = r[k]["best_alignment"], r[k]["as_transcribed"]
                print(f"   {k}: {r[k]['ring_pairs']} ring pairs; best rotation/direction: mean sim {b['obs']:.3f} vs null {b['null']:.3f} (z {b['z']:+.2f}, p {b['p']:.4f}); "
                      f"as laid out: {a['obs']:.3f} vs {a['null']:.3f} (z {a['z']:+.2f}, p {a['p']:.4f})")
        print("   lag z: " + "  ".join(f"{lag}:{x['z']:+.1f}" for lag, x in r["lags"].items()))
        res[name] = r
    json.dump(res, open(v.OUT / "e4_zodiac_rings.json", "w"), indent=1)
