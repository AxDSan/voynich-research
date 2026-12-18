import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys
from collections import Counter
sys.path.insert(0, _ROOT + '/analysis')
from b1_naibbe_blind import lm_lines, _raw_lines, tokens_from_words, LETTERS
from b1_segment import Segmenter
from b1_em import bigram_lm, EMDecipher
from naibbe_tools import clean, ROOT, Naibbe

p = ROOT / 'external/naibbe/input/examples/divina_commedia.txt'
raw = _raw_lines(p)
src = raw[9000:9600]
src_set = set(clean(x) for x in src)
lm_pool = [x for x in lm_lines(p) if x not in src_set][:4000]
pi, A = bigram_lm(lm_pool, LETTERS)
enc = Naibbe(seed=5, relabel_seed=21).encrypt(src)
lines = [[w for w, _, _ in ln] for ln in enc]
truth = [[c for _, c, _ in ln] for ln in enc]
ana = {}
for ln in enc:
    for w, c, ps in ln:
        ana[w] = ps

class Oracle:
    def analysis(self, w):
        return ana[w]

def score(seg, dec):
    ok = n = 0
    for ln_w, ln_t, d in zip(lines, truth, dec):
        j = 0
        for w, chunk in zip(ln_w, ln_t):
            k = 1 if seg.analysis(w) is None else 2
            got = ''.join(LETTERS[x] for x in d[j:j + k])
            j += k
            for a, b in zip(got, chunk):
                ok += a == b
            n += max(len(got), len(chunk))
    return ok / n

def arm(seg, tag, n=8):
    seqs = tokens_from_words(lines, seg)
    best = None
    for r in range(n):
        em = EMDecipher(seqs, pi, A, seed=r)
        ll, B, gamma = em.fit(iters=120)
        acc = score(seg, em.decode(gamma))
        print('%-12s restart %d  LL=%.4f  acc=%.4f' % (tag, r, ll, acc), flush=True)
        if best is None or ll > best[0]:
            best = (ll, acc, r)
    print('%-12s SELECTED (best LL) restart %d LL=%.4f acc=%.4f' % (tag, best[2], best[0], best[1]), flush=True)

arm(Oracle(), 'oracle')
counts = Counter(w for ln in lines for w in ln)
seg = Segmenter(counts, seed=0).run()
arm(seg, 'segmenter')
