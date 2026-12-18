import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys
sys.path.insert(0, _ROOT + '/analysis')
from b1_naibbe_blind import lm_lines, _raw_lines, attack, LETTERS
from b1_em import bigram_lm
from naibbe_tools import clean, ROOT, Naibbe

p = ROOT / 'external/naibbe/input/examples/divina_commedia.txt'
dante = lm_lines(p)
half = len(dante) // 2
raw = _raw_lines(p)
cipher_src = raw[4000:6200]
cipher_set = set(clean(x) for x in cipher_src)
nb = Naibbe(seed=5, relabel_seed=21)
enc = nb.encrypt(cipher_src)
lines = [[w for w, _, _ in ln] for ln in enc]
truth = [[c for _, c, _ in ln] for ln in enc]

pi_ov, A_ov = bigram_lm(dante[:half], LETTERS)
disjoint = [x for x in dante if x not in cipher_set]
print('disjoint pool lines:', len(disjoint), 'using', half)
pi_dj, A_dj = bigram_lm(disjoint[:half], LETTERS)

r_ov = attack('OVERLAP Dante LM', lines, pi_ov, A_ov, truth, n_restarts=8, out=None, seed=0)
print('RESULT overlap keys:', sorted(r_ov.keys()))
print('RESULT overlap:', {k: v for k, v in r_ov.items() if not isinstance(v, (list, dict, str))})
r_dj = attack('DISJOINT Dante LM', lines, pi_dj, A_dj, truth, n_restarts=8, out=None, seed=0)
print('RESULT disjoint:', {k: v for k, v in r_dj.items() if not isinstance(v, (list, dict, str))})
