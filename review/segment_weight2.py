import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Caveat probe at a converged state: unigram-vs-best-affix log-odds of one type as its count c varies."""
import math, random, sys
from collections import Counter
sys.path.insert(0, _ROOT + "/analysis")
from b1_segment import Segmenter

rng = random.Random(3)
alph = "abcdefghij"
words = set()
while len(words) < 60:
    words.add("".join(rng.choice(alph) for _ in range(rng.randint(2, 6))))
words = sorted(words)
base = {w: max(1, int(300 / (i + 1))) for i, w in enumerate(words)}   # Zipf counts
seg0 = Segmenter(base, seed=1).run(sweeps=40)
w = "ab" * 2 + "cd"          # probe type (not in corpus unless present)
print("probe", w)
for c in (1, 3, 10, 30, 100, 300):
    counts = dict(base); counts[w] = c
    seg = Segmenter(counts, seed=1)
    seg.an = {}
    seg.nU, seg.nP, seg.nS = Counter(), Counter(), Counter(); seg.NU = seg.NB = 0
    for x in seg.types:
        seg._add(x, seg0.an.get(x, 0) if x != w else 0)
    seg._add(w, 0, -1)
    sU = seg._score(w, 0)
    sB = {k: seg._score(w, k) for k in seg.options(w) if k}
    kbest = max(sB, key=sB.get)
    print(f"c={c:4d}  best affix k={kbest} ({w[:kbest]}|{w[kbest:]})  logodds(U - best affix)={sU - sB[kbest]:8.3f}  log c={math.log(c):6.3f}")
