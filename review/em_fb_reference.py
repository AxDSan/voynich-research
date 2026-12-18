import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import itertools, math, sys
import numpy as np
sys.path.insert(0, _ROOT + '/analysis')
from b1_em import EMDecipher

LN2 = math.log(2.0)
TOL = 1e-8


def lse(x, axis):
    m = np.max(x, axis=axis, keepdims=True)
    return np.squeeze(m + np.log(np.sum(np.exp(x - m), axis=axis, keepdims=True)), axis=axis)


def ref_logfb(o, logpi, logA, logB):
    # textbook log-space forward-backward on ONE unpadded sequence; logB is [K,V]
    n, K = len(o), len(logpi)
    la = np.zeros((n, K))
    lb = np.zeros((n, K))
    la[0] = logpi + logB[:, o[0]]
    for t in range(1, n):
        la[t] = lse(la[t - 1][:, None] + logA, 0) + logB[:, o[t]]
    for t in range(n - 2, -1, -1):
        lb[t] = lse(logA + (logB[:, o[t + 1]] + lb[t + 1])[None, :], 1)
    logP = float(lse(la[-1], 0))
    return logP, np.exp(la + lb - logP)


def brute(o, pi, A, B):
    # full enumeration of all K^n state paths (plain probabilities)
    n, K = len(o), len(pi)
    tot = 0.0
    g = np.zeros((n, K))
    for path in itertools.product(range(K), repeat=n):
        p = pi[path[0]] * B[path[0], o[0]]
        for t in range(1, n):
            p *= A[path[t - 1], path[t]] * B[path[t], o[t]]
        tot += p
        for t in range(n):
            g[t, path[t]] += p
    return math.log(tot), g / tot


def run_case(tag, seqs, pi, A, allowed=None, brute_max=0, seed=0):
    em = EMDecipher(seqs, pi, A, seed=seed, allowed=allowed)
    rng = np.random.default_rng(100 + seed)
    Bs = {'init_B': em.init_B(1.0),
          'normalise(random)': em.normalise(rng.random((em.K, len(em.vocab))) * 3.0)}
    rolecount = {r: 0 for r in em.roles}
    for s in seqs:
        for r, _ in s:
            rolecount[r] += 1
    ntok = em.ntok
    role_term = sum(c * math.log2(c / ntok) for c in rolecount.values())
    print('== %s: lines=%d Tpad=%d ntok=%d K=%d |V|=%d roles=%s' % (tag, len(seqs), em.obs.shape[1], ntok, em.K, len(em.vocab), em.roles))
    print('   role-prior term not in model: %.6f bits/token' % (role_term / ntok))
    ok_all = True
    for bname, B in Bs.items():
        print('   B=%s row sums over whole vocab: %s' % (bname, np.round(B.sum(1), 6).tolist()))
        for beta in (1.0, 0.5):
            A_use = A if beta == 1.0 else EMDecipher._temper(A, beta)
            ll_em, _, gam_em = em.estep(B, beta)
            logB, logpi, logA = np.log(B), np.log(pi), np.log(A_use)
            tot = 0.0
            dg = dbr = dgb = 0.0
            nbr = 0
            for i, s in enumerate(seqs):
                o = np.array([em.tix[t] for t in s])
                logP, g = ref_logfb(o, logpi, logA, logB)
                tot += logP
                dg = max(dg, float(np.abs(gam_em[i, :len(s)] - g).max()))
                if len(s) <= brute_max:
                    nbr += 1
                    lpb, gb = brute(o, pi, A_use, B)
                    dbr = max(dbr, abs(lpb - logP))
                    dgb = max(dgb, float(np.abs(gb - g).max()))
            ll_ref = tot / LN2 / ntok
            dll = abs(ll_em - ll_ref)
            ok = dll <= TOL and dg <= TOL and dbr <= TOL and dgb <= TOL
            ok_all = ok_all and ok
            status = 'PASS' if ok else 'FAIL'
            print('   B=%-18s beta=%.1f LL_em=%.12f LL_ref=%.12f |dLL|=%.2e max|dgamma|=%.2e brute_lines=%d max|dlogP_brute|=%.2e max|dgamma_brute|=%.2e %s' % (bname, beta, ll_em, ll_ref, dll, dg, nbr, dbr, dgb, status))
    return ok_all


def main():
    ok = True
    strings = ['p', 'qq', 'rr', 's']
    for seed in range(5):
        rng = np.random.default_rng(seed)
        K = 3
        pi = rng.dirichlet(np.ones(K))
        A = rng.dirichlet(np.ones(K), size=K)
        vocab = [(r, s) for r in 'UPS' for s in strings]
        seqs = []
        for _ in range(12):
            L = int(rng.integers(1, 7))
            seqs.append([vocab[j] for j in rng.integers(0, len(vocab), L)])
        ok &= run_case('tiny K=3 seed=%d' % seed, seqs, pi, A, brute_max=6, seed=seed)
        allowed = lambda k, t: (k + len(t[1]) + (t[0] == 'P')) % 3 != 0
        ok &= run_case('tiny K=3 allowed-mask seed=%d' % seed, seqs, pi, A, allowed=allowed, brute_max=6, seed=seed)
    rng = np.random.default_rng(7)
    K = 23
    pi = rng.dirichlet(np.ones(K))
    A = rng.dirichlet(np.ones(K), size=K)
    strs = ['s%d' % j for j in range(40)]
    vocab = [(r, s) for r in 'UPS' for s in strs]
    seqs = [[vocab[j] for j in rng.integers(0, len(vocab), int(rng.integers(1, 41)))] for _ in range(30)]
    ok &= run_case('K=23 padded T=40 (ref = log-space FB only)', seqs, pi, A, seed=7)
    print('OVERALL', 'ALL PASS' if ok else 'FAILURES')


main()
