import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys
sys.path.insert(0, _ROOT + '/analysis')
from pathlib import Path
from b1_naibbe_blind import lm_lines, _raw_lines
from naibbe_tools import clean, ROOT

p = ROOT / 'external/naibbe/input/examples/divina_commedia.txt'
dante = lm_lines(p)
half = len(dante) // 2
lm_train = dante[:half]
lm_set = set(lm_train)
raw = _raw_lines(p)
cipher_pt = [clean(ln) for ln in raw[4000:6200]]
print('cleaned LM lines total:', len(dante), 'half:', half, 'LM train lines:', len(lm_train))
print('LM train chars:', sum(len(x) for x in lm_train), 'raw lines total:', len(raw))
print('cipher plaintext lines (raw[4000:6200]):', len(cipher_pt), 'chars:', sum(len(x) for x in cipher_pt))
in_lm = [x for x in cipher_pt if x in lm_set]
print('cipher plaintext lines exactly present in LM train:', len(in_lm))
print('cipher plaintext chars in LM train lines:', sum(len(x) for x in in_lm))
idx = [i for i, x in enumerate(dante) if x in set(cipher_pt)]
print('cleaned-index range of cipher lines present in full dante LM list: min', min(idx) if idx else None, 'max', max(idx) if idx else None, 'count', len(idx), 'of which in first half', sum(1 for i in idx if i < half))
