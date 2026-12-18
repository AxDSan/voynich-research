import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys, random
from collections import Counter
sys.path.insert(0, _ROOT + '/analysis')
from b1_naibbe_blind import lm_lines, _raw_lines, tokens_from_words, shuffle_words_in_lines, LETTERS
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
counts = Counter(w for ln in lines for w in ln)
seg = Segmenter(counts, seed=0).run()
real = tokens_from_words(lines, seg)
sh = tokens_from_words(shuffle_words_in_lines(lines, random.Random(1)), seg)
print('ntok real', sum(len(s) for s in real), 'ntok shuffled', sum(len(s) for s in sh))
print('role counts real', Counter(r for s in real for r, _ in s), 'shuffled', Counter(r for s in sh for r, _ in s))
print('per-line multisets equal:', all(sorted(a) == sorted(b) for a, b in zip(real, sh)) if False else 'n/a (lines permuted, compare totals)')
print('type multiset equal:', Counter(t for s in real for t in s) == Counter(t for s in sh for t in s))
(llr, _, _, _), lr = restarts(real, pi, A, n=8)
print('real restarts n=8 lls', [round(x, 4) for x in lr], 'best', round(llr, 4))
(lsh8, _, _, _), ls8 = restarts(sh, pi, A, n=8)
print('shuffled restarts n=8 lls', [round(x, 4) for x in ls8], 'best', round(lsh8, 4))
(lsh4, _, _, _), ls4 = restarts(sh, pi, A, n=4)
print('shuffled restarts n=4 (code setting) lls', [round(x, 4) for x in ls4], 'best', round(lsh4, 4))
print('GAIN equal restarts 8 vs 8: %.4f' % (llr - lsh8))
print('GAIN asymmetric 8 vs 4 (as in attack): %.4f' % (llr - lsh4))
print('GAIN equal restarts 4 vs 4: %.4f' % (max(lr[:4]) - lsh4))
