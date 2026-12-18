import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""edge review: shared independent helpers (re-implementations; read-only w.r.t. analysis/)."""
import gzip, json, math, random, re, sys
from collections import Counter
import numpy as np

ANALYSIS = _ROOT + "/analysis"
BASE = _ROOT + "/external/voynich-spatial/vms-spatial/data/manuscript/"
sys.path.insert(0, ANALYSIS)
import voynich as v  # shared loader only for Locus objects; word splitting re-implemented below

# CUVA units, re-implemented: longest-match over benches, i-sequences, e-sequences.
UNITS = sorted(["cth", "ckh", "cph", "cfh", "ch", "sh", "iiin", "iin", "in", "iiir", "iir", "ir",
                "iiil", "iil", "il", "iiim", "iim", "im", "eee", "ee"], key=len, reverse=True)


def cuva(word):
    out, i = [], 0
    while i < len(word):
        for u in UNITS:
            if word.startswith(u, i):
                out.append(u)
                i += len(u)
                break
        else:
            out.append(word[i])
            i += 1
    return out


def clean(word):
    return "?" not in word and "*" not in word


def split_words(raw):
    """Re-implementation of word splitting for a locus text (uncertain ',' = space; intrusions = space)."""
    t = re.sub(r"<![^>]*>", "", raw)
    t = re.sub(r"<@\w=\S>", "", t)
    t = t.replace("<%>", "").replace("<$>", "")
    t = t.replace("<->", ".").replace("<~>", ".")
    t = re.sub(r"\[([^\]]*)\]", lambda m: m.group(1).split(":")[0], t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    t = re.sub(r"@\d{3};", "*", t)
    t = t.replace("'", "").replace(",", ".")
    t = re.sub(r"\s+", "", t).lower()
    return [w for w in t.split(".") if w]


def mi_plugin(xs, ys):
    n = len(xs)
    cx, cy, cxy = Counter(xs), Counter(ys), Counter(zip(xs, ys))
    return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in cxy.items())


def mi_corrected(xs, ys, nperm=200, seed=0):
    """Plug-in MI minus mean MI over nperm permutations of ys (same marginals, independence null)."""
    rng = random.Random(seed)
    raw = mi_plugin(xs, ys)
    yl = list(ys)
    null = []
    for _ in range(nperm):
        rng.shuffle(yl)
        null.append(mi_plugin(xs, yl))
    return dict(corr=raw - float(np.mean(null)), raw=raw, null_mean=float(np.mean(null)),
                null_sd=float(np.std(null)), n=len(xs))


def cond_stats(pairs):
    """P(next starts q | prev ends y), P(... | prev not y), and CV-class difference for pairs of (final, initial)."""
    V = set("oayeCSEU")
    yq = Counter((a == "y", b == "q") for a, b in pairs)
    py = yq[(True, True)] / max(1, yq[(True, True)] + yq[(True, False)])
    pn = yq[(False, True)] / max(1, yq[(False, True)] + yq[(False, False)])
    cv = Counter((a in V, b in V) for a, b in pairs)
    f = lambda x: cv[(x, True)] / max(1, cv[(x, True)] + cv[(x, False)])
    return dict(pq_y=py, pq_noty=pn, cvdiff=f(False) - f(True))


def spatial_data():
    return json.load(gzip.open(BASE + "spatial_review.json.gz"))


def loci_by_key(loci):
    return {(l.page, str(l.num)): l for l in loci}


def gap_pairs(d, loci, lo=-0.5, hi=2.5):
    """Independent re-implementation of the spatial adjacent-pair construction.
    Consecutive tokens (list order) in the same page+locus, previous token's separator certain ('.') or
    uncertain (','), both strict, both single-box groups, both alphabetic text, same visual line
    (|cy diff| <= 1.2*page median height), gap = (x0 next - x1 prev)/median height."""
    groups, pages = d["groups"], d["pages"]
    lk = loci_by_key(loci)
    toks = d["tokens"]
    out = []
    for a, b in zip(toks, toks[1:]):
        if a["page"] != b["page"] or a["locus"] != b["locus"]:
            continue
        if not a["locus_type"].startswith("P"):
            continue
        if not (a["strict"] and b["strict"]):
            continue
        if a["boundary"] not in ("certain", "uncertain"):
            continue
        ga, gb = groups.get(a["group"]), groups.get(b["group"])
        if ga is None or gb is None or len(ga["tokens"]) != 1 or len(gb["tokens"]) != 1:
            continue
        wa, wb = a["text"].lower(), b["text"].lower()
        if not (wa.isalpha() and wb.isalpha()):
            continue
        ba, bb = ga["box"], gb["box"]
        h = pages[a["page"]]["median_height"]
        if abs((ba[1] + ba[3]) / 2 - (bb[1] + bb[3]) / 2) > 1.2 * h:
            continue
        l = lk.get((a["page"], a["locus"]))
        if l is None:
            continue
        gap = (bb[0] - ba[2]) / h
        if lo is not None and not (lo < gap < hi):
            continue
        out.append(dict(page=a["page"], lang=l.lang, hand=l.hand, sep=a["boundary"], gap=gap,
                        a=cuva(wa), b=cuva(wb), ida=a["id"], idb=b["id"]))
    return out


def quint_edges(gaps, k=5):
    return np.quantile(np.asarray(gaps), np.linspace(0, 1, k + 1))


def bins_by(rows, key, edges):
    k = len(edges) - 1
    out = []
    for i in range(k):
        if i == k - 1:
            sub = [r for r in rows if edges[i] <= key(r) <= edges[i + 1]]
        else:
            sub = [r for r in rows if edges[i] <= key(r) < edges[i + 1]]
        out.append(sub)
    return out


def mic(pairs, nperm=200, seed=2):
    """mi_corrected on a list of (x, y) pairs."""
    return mi_corrected(*zip(*pairs), nperm=nperm, seed=seed)
