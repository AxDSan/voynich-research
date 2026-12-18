"""A13 - structure of the edge-glyph coupling: is it a low-rank (class-alternation) rule?

For interior adjacent word pairs inside a line, take X = final glyph unit, Y = next initial unit.
1. total MI (shuffle-corrected)
2. best 2-class x 2-class partition (coordinate ascent from many random starts): MI retained
3. best 3x3 partition
4. SVD of the pointwise-association matrix: share of chi^2 carried by the first components
Run on Currier A, B, per scribe, with short words (<=2 glyphs) excluded or not, and uncertain
spaces joined or not.
"""
import json, math, random, sys
from collections import Counter
import numpy as np
import voynich as v

random.seed(5)
rng = np.random.default_rng(5)

def table(pairs, min_count=20):
    cx, cy = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    xs = [g for g, c in cx.most_common() if c >= min_count]
    ys = [g for g, c in cy.most_common() if c >= min_count]
    ix, iy = {g: i for i, g in enumerate(xs)}, {g: i for i, g in enumerate(ys)}
    T = np.zeros((len(xs), len(ys)))
    for x, y in pairs:
        if x in ix and y in iy:
            T[ix[x], iy[y]] += 1
    return T, xs, ys

def mi(T):
    P = T / T.sum()
    px, py = P.sum(1, keepdims=True), P.sum(0, keepdims=True)
    nz = P > 0
    return float((P[nz] * np.log2(P[nz] / (px @ py)[nz])).sum())

def mi_shuffle_bias(pairs, n=10):
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    b = []
    for _ in range(n):
        random.shuffle(ys)
        b.append(mi(table(list(zip(xs, ys)))[0]))
    return float(np.mean(b))

def collapse(T, ax, ay, kx, ky):
    C = np.zeros((kx, ky))
    for i in range(T.shape[0]):
        for j in range(T.shape[1]):
            C[ax[i], ay[j]] += T[i, j]
    return C

def best_partition(T, kx, ky, restarts=60):
    best = (-1, None, None)
    for _ in range(restarts):
        ax = rng.integers(0, kx, T.shape[0]); ay = rng.integers(0, ky, T.shape[1])
        cur = mi(collapse(T, ax, ay, kx, ky))
        improved = True
        while improved:
            improved = False
            for arr, k in ((ax, kx), (ay, ky)):
                for i in range(len(arr)):
                    old = arr[i]
                    for c in range(k):
                        if c == old: continue
                        arr[i] = c
                        m = mi(collapse(T, ax, ay, kx, ky))
                        if m > cur + 1e-9:
                            cur, old, improved = m, c, True
                        else:
                            arr[i] = old
        if cur > best[0]:
            best = (cur, ax.copy(), ay.copy())
    return best

def analyse(name, pairs, out):
    T, xs, ys = table(pairs)
    total = mi(T); bias = mi_shuffle_bias(pairs)
    m2, ax, ay = best_partition(T, 2, 2)
    m3, ax3, ay3 = best_partition(T, 3, 3)
    # correspondence-analysis spectrum
    P = T / T.sum(); px = P.sum(1); py = P.sum(0)
    S = (P - np.outer(px, py)) / np.sqrt(np.outer(px, py))
    sv = np.linalg.svd(S, compute_uv=False)
    inertia = sv ** 2 / (sv ** 2).sum()
    dec = lambda g: v.decode(g)
    print(f"\n== {name}: n={int(T.sum())} MI={total:.4f} (shuffle bias {bias:.4f}; corrected {total-bias:.4f})")
    print(f"   best 2x2 partition keeps {m2:.4f} bits ({100*m2/total:.0f}%):")
    for c in range(2):
        print(f"     final class {c}: {' '.join(dec(g) for g, a in zip(xs, ax) if a == c)}")
    for c in range(2):
        print(f"     initial class {c}: {' '.join(dec(g) for g, a in zip(ys, ay) if a == c)}")
    C = collapse(T, ax, ay, 2, 2)
    print("     P(initial class 1 | final class): " + " ".join(f"{C[c,1]/C[c].sum():.3f}" for c in range(2)))
    print(f"   best 3x3 partition keeps {m3:.4f} bits ({100*m3/total:.0f}%)")
    for c in range(3):
        print(f"     final {c}: {' '.join(dec(g) for g, a in zip(xs, ax3) if a == c)}  | initial {c}: {' '.join(dec(g) for g, a in zip(ys, ay3) if a == c)}")
    C3 = collapse(T, ax3, ay3, 3, 3)
    E3 = np.outer(C3.sum(1), C3.sum(0)) / C3.sum()
    print("     obs/exp 3x3:", np.round(C3 / E3, 2).tolist())
    print(f"   chi2 inertia by CA axis: {np.round(inertia[:5], 3).tolist()}")
    out[name] = dict(n=int(T.sum()), mi=total, mi_corrected=total - bias, mi_2x2=m2, mi_3x3=m3, inertia=inertia[:5].tolist(),
                     final_classes={dec(g): int(a) for g, a in zip(xs, ax)}, initial_classes={dec(g): int(a) for g, a in zip(ys, ay)})

def pairs_of(loci, pred, minlen=1):
    out = []
    for l in loci:
        if l.ltype not in ("P0", "P1") or not pred(l): continue
        ws = [v.recode(w, "cuva") for w in l.words if v.is_clean(w)]
        for a, b in zip(ws[1:-1], ws[2:-1]):
            if len(a) >= minlen and len(b) >= minlen:
                out.append((a[-1], b[0]))
    return out

def main():
    out = {}
    for uas in (True, False):
        loci = v.paragraph_loci(v.load(uncertain_as_space=uas))
        tag = "" if uas else " [uncertain spaces joined]"
        for nm, pred in (("A", lambda l: l.lang == "A"), ("B", lambda l: l.lang == "B")):
            analyse(f"{nm}{tag}", pairs_of(loci, pred), out)
            analyse(f"{nm}{tag} both words >=3 glyphs", pairs_of(loci, pred, 3), out)
    loci = v.paragraph_loci(v.load())
    for h in "123":
        analyse(f"scribe {h}, words>=3", pairs_of(loci, lambda l, h=h: l.hand == h, 3), out)
    json.dump(out, open(v.OUT / "a13_edge_classes.json", "w"), indent=1)

if __name__ == "__main__":
    sys.exit(main())
