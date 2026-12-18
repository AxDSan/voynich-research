import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Independent re-implementation of a05 cv_gain (deleted-interpolation bigram) + leakage variants.

Read-only w.r.t. analysis/ and data/.
"""
import math
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, _ROOT + "/analysis")
import voynich as v  # noqa: E402  (no import-time side effects)

D = 0.75


def bucket(c):
    return 0 if c == 0 else min(int(math.log2(c)) + 1, 12)


def build_pages():
    """Same selection as a05.voynich_pages(loci, lambda l: True)."""
    loci = v.paragraph_loci(v.load())
    pages = defaultdict(list)
    for para in v.paragraphs(loci):
        seq = [w for l in para for w in l.words if v.is_clean(w)]
        if len(seq) >= 5:
            pages[para[0].page].append(seq)
    return pages


def cv(units, d=1, oov="oracle", K=None, folds=10, seed=0, em_iters=25):
    """units: list of groups (each a list of word-sequences). Fold membership = unit index % folds.

    oov='oracle': unseen-type mass divided by number of distinct train-unseen types in test+dev (as a05).
    oov='fixed' : unseen-type mass divided by constant K (test-independent).
    """
    U = len(units)
    idx = list(range(U))
    random.Random(seed).shuffle(idx)
    hu = hb = 0.0
    n = 0
    n_oov_tok = 0
    lam_fold0 = None
    for f in range(folds):
        test_u = [units[i] for i in range(U) if i % folds == f]
        rest = [units[i] for i in idx if i % folds != f]
        dev_u = rest[::10]
        train_u = [u for j, u in enumerate(rest) if j % 10]
        test = [s for u in test_u for s in u]
        dev = [s for u in dev_u for s in u]
        train = [s for u in train_u for s in u]

        uni = Counter(w for s in train for w in s)
        N = sum(uni.values())
        V = len(uni)
        big = defaultdict(Counter)
        ctxn = Counter()
        for s in train:
            for a, b in zip(s, s[d:]):
                big[a][b] += 1
                ctxn[a] += 1
        oov_types = {w for s in test + dev for w in s} - set(uni)
        nU = max(1, len(oov_types)) if oov == "oracle" else K

        def pu(w):
            c = uni.get(w, 0)
            if c:
                return (c - D) / N
            return D * V / N / nU

        def events(data):
            for s in data:
                for i, w in enumerate(s):
                    p1 = pu(w)
                    if i >= d:
                        a = s[i - d]
                        cn = ctxn.get(a, 0)
                        pml = big[a][w] / cn if cn else 0.0
                        yield bucket(cn), pml, p1, w
                    else:
                        yield 0, 0.0, p1, w

        lam = [0.5] * 13
        lam[0] = 0.0
        dev_ev = list(events(dev))
        for _ in range(em_iters):
            num = [0.0] * 13
            den = [0.0] * 13
            for b, pml, p1, _w in dev_ev:
                if b == 0:
                    continue
                x = lam[b] * pml
                num[b] += x / (x + (1 - lam[b]) * p1)
                den[b] += 1
            lam = [min(0.999, num[b] / den[b]) if den[b] else lam[b] for b in range(13)]
            lam[0] = 0.0
        if f == 0:
            lam_fold0 = lam[1:]
        for b, pml, p1, w in events(test):
            hu -= math.log2(p1)
            hb -= math.log2(lam[b] * pml + (1 - lam[b]) * p1)
            n += 1
            if uni.get(w, 0) == 0:
                n_oov_tok += 1
    return {"hu": hu / n, "hb": hb / n, "gain": (hu - hb) / n, "n": n,
            "n_oov_tok": n_oov_tok, "lam_fold0": lam_fold0}


def seq_units(pages):
    return [[s] for p in pages.values() for s in p]


def page_units(pages):
    return [p for p in pages.values()]


def shuffle_within_pages(pages, seed):
    rng = random.Random(seed)
    out = {}
    for pg, paras in pages.items():
        pool = [w for s in paras for w in s]
        rng.shuffle(pool)
        it = iter(pool)
        out[pg] = [[next(it) for _ in s] for s in paras]
    return out


def shuffle_global(pages, seed):
    rng = random.Random(seed)
    seqs = [s for p in pages.values() for s in p]
    pool = [w for s in seqs for w in s]
    rng.shuffle(pool)
    it = iter(pool)
    return [[next(it) for _ in s] for s in seqs]


def fmt(tag, r):
    return (f"{tag} hu={r['hu']:.6f} hb={r['hb']:.6f} gain={r['gain']:.6f} n={r['n']} "
            f"oovTok={r['n_oov_tok']}")


if __name__ == "__main__":
    pages = build_pages()
    nseq = sum(len(p) for p in pages.values())
    ntok = sum(len(s) for p in pages.values() for s in p)
    print(f"pages={len(pages)} seqs={nseq} tokens={ntok}", flush=True)

    print("== A. replication of a05 cv_gain (seq-level folds, oracle OOV), d=1, fold-shuffle seeds")
    for seed in (0, 1, 2):
        print(fmt(f"seed={seed}", cv(seq_units(pages), 1, "oracle", seed=seed)), flush=True)

    print("== B. OOV unseen-mass denominator: oracle (test+dev types) vs fixed constant K")
    for K in (1, 100, 1000, 10000):
        r = cv(seq_units(pages), 1, "fixed", K=K, seed=0)
        print(fmt(f"K={K}", r), "lam_fold0_b1..12=", [round(x, 3) for x in r["lam_fold0"]], flush=True)

    print("== C. page-grouped folds")
    print(fmt("page-folds oracle", cv(page_units(pages), 1, "oracle", seed=0)), flush=True)
    print(fmt("page-folds K=1000", cv(page_units(pages), 1, "fixed", K=1000, seed=0)), flush=True)

    print("== D. controls (seq folds, oracle)")
    pg = shuffle_within_pages(pages, seed=5)
    print(fmt("page-shuffled", cv(seq_units(pg), 1, "oracle", seed=0)), flush=True)
    gl = shuffle_global(pages, seed=6)
    print(fmt("global-shuffled", cv([[s] for s in gl], 1, "oracle", seed=0)), flush=True)
