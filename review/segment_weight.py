import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Caveat probe: how the unigram-vs-affix log-odds of one type scales with its token count c."""
import sys
from collections import Counter
sys.path.insert(0, _ROOT + "/analysis")
from b1_segment import Segmenter

rest = {"qok": 40, "qot": 25, "chol": 30, "chedy": 12, "shol": 9, "okal": 6, "dair": 4, "otedy": 15}
for c in (1, 2, 5, 20, 100):
    counts = dict(rest); counts["qokedy"] = c
    seg = Segmenter(counts, seed=0, allow_unigram=True)
    an = {w: 0 for w in seg.types}; an["qokedy"] = 0
    seg.nU, seg.nP, seg.nS = Counter(), Counter(), Counter(); seg.NU = seg.NB = 0; seg.an = {}
    for w in seg.types:
        seg._add(w, 0 if w in rest and w != "chedy" else 0)
    seg._add("qokedy", 0, -1)
    s_u = seg._score("qokedy", 0)
    s_b = seg._score("qokedy", 3)      # qok|edy
    s_b2 = seg._score("qokedy", 2)     # qo|kedy
    print(f"c={c:3d}  score(unigram)-score(qok|edy)={s_u - s_b:9.3f}   score(unigram)-score(qo|kedy)={s_u - s_b2:9.3f}")
