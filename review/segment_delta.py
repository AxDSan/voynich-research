import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Check: Delta logpost == Delta _score when one type moves (rest fixed)."""
import math, random, sys
from collections import Counter
sys.path.insert(0, _ROOT + "/analysis")
from b1_segment import Segmenter


def set_state(seg, an):
    seg.nU, seg.nP, seg.nS = Counter(), Counter(), Counter()
    seg.NU = seg.NB = 0
    seg.an = {}
    for w in seg.types:
        seg._add(w, an[w])


def rand_word(rng, alph, lmax):
    return "".join(rng.choice(alph) for _ in range(rng.randint(1, lmax)))


def check_corpus(counts, alpha, max_aff, allow_u, seed, n_states, rng):
    seg = Segmenter(counts, alpha=alpha, seed=seed, max_affix=max_aff, allow_unigram=allow_u)
    worst_d = 0.0; worst_p = 0.0; n = 0; span = 0.0
    for _ in range(n_states):
        an = {w: rng.choice(seg.options(w)) for w in seg.types}
        for w in seg.types:
            opts = seg.options(w)
            L, S = {}, {}
            for k in opts:
                an2 = dict(an); an2[w] = k
                set_state(seg, an2)
                L[k] = seg.logpost()
            set_state(seg, an)
            seg._add(w, an[w], -1)              # remove w: rest-only counts
            for k in opts:
                S[k] = seg._score(w, k)
            set_state(seg, an)                  # restore
            for k in opts:
                for k2 in opts:
                    dL = L[k2] - L[k]; dS = S[k2] - S[k]
                    worst_d = max(worst_d, abs(dL - dS)); span = max(span, abs(dL)); n += 1
            # normalised conditional
            def sm(d):
                m = max(d.values()); z = sum(math.exp(v - m) for v in d.values())
                return {k: math.exp(v - m) / z for k, v in d.items()}
            pL, pS = sm(L), sm(S)
            worst_p = max(worst_p, max(abs(pL[k] - pS[k]) for k in opts))
    return worst_d, worst_p, n, span


def main():
    rng = random.Random(20260)
    tot_n = 0; W_d = 0.0; W_p = 0.0; SPAN = 0.0; cases = 0
    for trial in range(400):
        alph = "abcdefg"[:rng.randint(2, 5)]
        nt = rng.randint(2, 7)
        words = set()
        while len(words) < nt:
            words.add(rand_word(rng, alph, 6))
        counts = {w: rng.randint(1, 6) for w in words}
        alpha = rng.choice([(1.0, 1.0, 1.0), (0.5, 2.0, 0.3),
                            tuple(rng.uniform(0.05, 3.0) for _ in range(3))])
        max_aff = rng.choice([None, 2, 3])
        allow_u = rng.random() < 0.7
        wd, wp, n, span = check_corpus(counts, alpha, max_aff, allow_u, trial, 4, rng)
        W_d = max(W_d, wd); W_p = max(W_p, wp); tot_n += n; SPAN = max(SPAN, span); cases += 1
    print(f"[small random] corpora={cases} pair-checks={tot_n} max|dLogpost-dScore|={W_d:.3e} "
          f"max|dProb| (normalised conditionals)={W_p:.3e} max|dLogpost| magnitude={SPAN:.2f}")

    # larger synthetic corpus: realistic counts, many types
    rng2 = random.Random(7)
    words = set()
    while len(words) < 300:
        words.add(rand_word(rng2, "abcdefghijklmnopqrstuvwxyz"[:12], 9))
    counts = {w: rng2.randint(1, 200) for w in words}
    wd, wp, n, span = check_corpus(counts, (1.0, 1.0, 1.0), None, True, 99, 3, rng2)
    print(f"[large synthetic 300 types, counts<=200] pair-checks={n} max|dLogpost-dScore|={wd:.3e} "
          f"max|dProb|={wp:.3e} max|dLogpost| magnitude={span:.1f}")

    # lgamma-difference precision for _lrise at large n
    seg = Segmenter({"a": 1}, seed=0)
    worst = 0.0
    for n_ in (10, 1000, 100000, 1000000):
        for a in (1e-6, 0.5, 2.0):
            for c in (1, 50, 500):
                direct = sum(math.log(n_ + a + j) for j in range(c))
                via = seg._lrise(n_, a, c)
                worst = max(worst, abs(direct - via))
                if abs(direct - via) > 1e-9:
                    print(f"  _lrise drift n={n_} a={a} c={c}: {abs(direct-via):.3e}")
    print(f"[_lrise vs direct log-sum] max abs err={worst:.3e}")


if __name__ == "__main__":
    main()
