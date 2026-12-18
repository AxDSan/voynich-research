import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Check exchangeability of logpost, token-level Polya reference, and Gibbs stationarity on tiny corpora."""
import itertools, math, random, sys
from collections import Counter
sys.path.insert(0, _ROOT + "/analysis")
from b1_segment import Segmenter


def indep_G0_factory(counts):
    # independent re-implementation of the base measure: glyph unigram x geometric length (p=1/4)
    gl = Counter(g for w, c in counts.items() for g in w for _ in range(1))
    tot = sum(gl.values())
    pg = {g: n / tot for g, n in gl.items()}
    def G0(s):
        return 0.25 * 0.75 ** (len(s) - 1) * math.prod(pg[g] for g in s)
    return G0


def ref_token_logp(tokens, an, aU, aP, aS, G0):
    """Token-by-token sequential predictive (no lgamma, no blocks). Route: Beta(1,1) Polya urn."""
    nU, nP, nS = Counter(), Counter(), Counter()
    NU = NB = 0
    lp = 0.0
    for w in tokens:
        k = an[w]
        N = NU + NB
        if k == 0:
            lp += math.log((NU + 1) / (N + 2))
            lp += math.log((nU[w] + aU * G0(w)) / (NU + aU))
            nU[w] += 1; NU += 1
        else:
            p, s = w[:k], w[k:]
            lp += math.log((NB + 1) / (N + 2))
            lp += math.log((nP[p] + aP * G0(p)) / (NB + aP))
            lp += math.log((nS[s] + aS * G0(s)) / (NB + aS))
            nP[p] += 1; nS[s] += 1; NB += 1
    return lp


def route_closed_form(NU, NB):
    # Beta(1,1) marginal of the route sequence: B(NU+1, NB+1)
    return math.lgamma(NU + 1) + math.lgamma(NB + 1) - math.lgamma(NU + NB + 2)


def main():
    rng = random.Random(4242)
    worst_order = 0.0; worst_ref = 0.0; worst_route = 0.0; ncfg = 0
    for trial in range(60):
        alph = "abcd"[: rng.randint(2, 4)]
        nt = rng.randint(2, 4)
        words = set()
        while len(words) < nt:
            words.add("".join(rng.choice(alph) for _ in range(rng.randint(1, 4))))
        counts = {w: rng.randint(1, 3) for w in words}
        alpha = rng.choice([(1.0, 1.0, 1.0), (0.4, 1.5, 2.5)])
        seg = Segmenter(counts, alpha=alpha, seed=trial, allow_unigram=rng.random() < 0.8)
        G0 = indep_G0_factory(counts)
        aU, aP, aS = alpha
        base_tokens = [w for w in counts for _ in range(counts[w])]
        orders = [list(seg.types)] + [rng.sample(seg.types, len(seg.types)) for _ in range(3)]
        token_orders = [base_tokens] + [rng.sample(base_tokens, len(base_tokens)) for _ in range(3)]
        opt_lists = [seg.options(w) for w in seg.types]
        for choice in itertools.product(*opt_lists):
            an = dict(zip(seg.types, choice))
            seg.an = dict(an)
            seg.nU, seg.nP, seg.nS = Counter(), Counter(), Counter(); seg.NU = seg.NB = 0
            for w in seg.types:
                seg._add(w, an[w])
            ref_lp = logps = None
            vals = []
            for od in orders:
                seg.types = od
                vals.append(seg.logpost())
            seg.types = orders[0]
            worst_order = max(worst_order, max(vals) - min(vals))
            base = vals[0]
            for toks in token_orders:
                r = ref_token_logp(toks, an, aU, aP, aS, G0)
                worst_ref = max(worst_ref, abs(r - base))
            # route marginal closed form vs token-level route factors
            NU = sum(counts[w] for w in seg.types if an[w] == 0)
            NB = sum(counts[w] for w in seg.types if an[w] != 0)
            ntok = NU + NB
            route_seq = [1 if an[w] == 0 else 0 for w in base_tokens]
            # route-only sequential product
            a = b = 0; rl = 0.0
            for r_ in route_seq:
                rl += math.log(((a if r_ else b) + 1) / (a + b + 2))
                if r_: a += 1
                else: b += 1
            worst_route = max(worst_route, abs(rl - route_closed_form(NU, NB)))
            ncfg += 1
    print(f"[logpost order invariance] configs={ncfg} max spread over 4 type orders={worst_order:.3e}")
    print(f"[token-level Polya reference vs logpost] max|diff| over 4 token orders={worst_ref:.3e}")
    print(f"[route Beta(1,1) closed form vs sequential] max|diff|={worst_route:.3e}")

    # brute-force stationary check on one tiny corpus
    counts = {"ab": 3, "a": 2, "ba": 1, "bab": 2}
    seg = Segmenter(counts, alpha=(1.0, 1.0, 1.0), seed=5)
    cfgs = list(itertools.product(*[seg.options(w) for w in seg.types]))
    logZ_terms = []
    for choice in cfgs:
        an = dict(zip(seg.types, choice))
        seg.an = dict(an)
        seg.nU, seg.nP, seg.nS = Counter(), Counter(), Counter(); seg.NU = seg.NB = 0
        for w in seg.types:
            seg._add(w, an[w])
        logZ_terms.append((choice, seg.logpost()))
    m = max(v for _, v in logZ_terms)
    Z = sum(math.exp(v - m) for _, v in logZ_terms)
    target = {c: math.exp(v - m) / Z for c, v in logZ_terms}
    # Gibbs from scratch, sweep at temp=1 (the exact code path used by run() for T>0.05)
    seg = Segmenter(counts, alpha=(1.0, 1.0, 1.0), seed=11)
    burn, N = 2000, 120000
    hist = Counter()
    for it in range(burn + N):
        seg.sweep(1.0)
        if it >= burn:
            hist[tuple(seg.an[w] for w in seg.types)] += 1
    tv = 0.5 * sum(abs(hist[c] / N - target[c]) for c in cfgs)
    print(f"[brute-force Gibbs stationarity] configs={len(cfgs)} sweeps={N} TV(empirical, exp(logpost)/Z)={tv:.4f}")
    top = sorted(cfgs, key=lambda c: -target[c])[:3]
    for c in top:
        print(f"   {dict(zip(seg.types, c))}: target={target[c]:.4f} empirical={hist[c]/N:.4f}")


if __name__ == "__main__":
    main()
