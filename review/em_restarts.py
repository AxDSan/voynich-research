import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys
import numpy as np
sys.path.insert(0, _ROOT + '/analysis')
from b1_em import EMDecipher, restarts

for seed in range(3):
    rng = np.random.default_rng(seed)
    K = 4
    pi = rng.dirichlet(np.ones(K))
    A = rng.dirichlet(np.ones(K), size=K)
    vocab = [(r, s) for r in 'UPS' for s in ['a', 'bb', 'c', 'dd', 'e']]
    seqs = [[vocab[j] for j in rng.integers(0, len(vocab), int(rng.integers(3, 25)))] for _ in range(40)]
    (ll, B, gamma, em), lls = restarts(seqs, pi, A, n=6, iters=60, seed0=0)
    print('seed', seed, 'lls', [round(x, 10) for x in lls])
    print('  best ll', round(ll, 12), 'max(lls)', round(max(lls), 12), 'argmax', int(np.argmax(lls)), 'match:', abs(ll - max(lls)) < 1e-12)
    ll_re, _, gam_re = em.estep(B)
    print('  |ll - estep(B).ll| =', abs(ll - ll_re), ' max|gamma - estep gamma| =', float(np.abs(gamma - gam_re).max()))
    # each restart: fit's returned ll vs estep(B) of its own returned B
    for r in range(3):
        e = EMDecipher(seqs, pi, A, seed=r)
        llf, Bf, _ = e.fit(iters=60)
        lle, _, _ = e.estep(Bf)
        print('  restart', r, 'fit ll', round(llf, 10), 'estep(B) ll', round(lle, 10), 'diff', abs(llf - lle))
