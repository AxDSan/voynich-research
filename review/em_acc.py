import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys
from collections import Counter
sys.path.insert(0, _ROOT + '/analysis')
from b1_naibbe_blind import lm_lines, _raw_lines, tokens_from_words, LETTERS
from b1_segment import Segmenter
from b1_em import bigram_lm, restarts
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
        prev = ana.get(w, 'unset')
        assert prev == 'unset' or prev == ps, 'word type with two analyses'
        ana[w] = ps
print('lines', len(lines), 'words', sum(len(l) for l in lines), 'word types', len(ana), 'LM lines', len(lm_pool))

class Oracle:
    def analysis(self, w):
        return ana[w]

class AllUnigram:
    def analysis(self, w):
        return None

def score(kfun, dec):
    ok = n = 0
    for ln_w, ln_t, d in zip(lines, truth, dec):
        j = 0
        for w, chunk in zip(ln_w, ln_t):
            k = kfun(w)
            got = ''.join(LETTERS[x] for x in d[j:j + k])
            j += k
            for a, b in zip(got, chunk):
                ok += a == b
            n += max(len(got), len(chunk))
    return ok / n

def run_em(seg, tag):
    seqs = tokens_from_words(lines, seg)
    (ll, B, gamma, em), lls = restarts(seqs, pi, A, n=2)
    dec = em.decode(gamma)
    kf = (lambda w: 1 if seg.analysis(w) is None else 2)
    acc = score(lambda w, _s=seg: 1 if _s.analysis(w) is None else 2, dec)
    print('%-28s ntok=%d LL=%.4f acc=%.4f' % (tag, em.ntok, ll, acc), flush=True)
    return acc

counts = Counter(w for ln in lines for w in ln)
seg = Segmenter(counts, seed=0).run()
num_split = sum(1 for w in ana if ana[w] is not None)
agree = sum(1 for w in ana if (seg.analysis(w) is None) == (ana[w] is None))
print('segmenter type agreement with truth: %d/%d = %.4f' % (agree, len(ana), agree / len(ana)))
print('truth PS types: %d of %d' % (num_split, len(ana)))
run_em(Oracle(), 'oracle segmentation')
run_em(seg, 'Segmenter segmentation')
run_em(AllUnigram(), 'all-unigram segmentation')
ce = LETTERS.index('e')
const_dec = [[ce] * sum(1 if seg.analysis(w) is None else 2 for w in ln) for ln in lines]
print('constant-letter decoder on Segmenter tokens (always e): acc=%.4f' % score(lambda w: 1 if seg.analysis(w) is None else 2, const_dec))
