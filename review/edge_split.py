import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""edge review: reproduce a16f split-word regimes (joinable = concatenation attested >=2 as a clean word)
with my own gap_pairs (trimmed, certain only), plus random re-pairing chance baseline.
Does NOT run analysis/a16f_split_words.py (it writes analysis/out/)."""
import sys, random
from collections import Counter
import numpy as np
sys.path.insert(0, _ROOT + "/review")
sys.path.insert(0, _ROOT + "/analysis")
import voynich as v
import edge_common as e

random.seed(5)
loci = v.load()
vocab = Counter(v.recode(w, "cuva") for l in loci for w in l.words if v.is_clean(w))
d = e.spatial_data()
P = [r for r in e.gap_pairs(d, loci) if r["sep"] == "certain"]
for lang in ("A", "B"):
    R = [r for r in P if r["lang"] == lang]
    gaps = np.array([r["gap"] for r in R]); qs = np.quantile(gaps, np.linspace(0, 1, 6))
    print(f"[{lang}] n={len(R)}")
    for i in range(5):
        sub = [r for r in R if qs[i] <= r["gap"] < qs[i + 1] or (i == 4 and r["gap"] == qs[5])]
        joined = [r for r in sub if vocab["".join(r["a"]) + "".join(r["b"])] >= 2]
        rest = [r for r in sub if vocab["".join(r["a"]) + "".join(r["b"])] < 2]
        mi_all = e.mic([(r["a"][-1], r["b"][0]) for r in sub])["corr"]
        mi_rest = e.mic([(r["a"][-1], r["b"][0]) for r in rest])["corr"]
        print(f"  Q{i+1} [{qs[i]:.2f},{qs[i+1]:.2f}] n={len(sub)} joinable={100*len(joined)/len(sub):.1f}% "
              f"MI all={mi_all:.3f} non-joinable={mi_rest:.3f} (n={len(rest)})")
    L = [r["a"] for r in R]; Rt = [r["b"] for r in R]; random.shuffle(Rt)
    print(f"  chance (random re-pairing) joinable={100*np.mean([vocab["".join(a) + "".join(b)] >= 2 for a, b in zip(L, Rt)]):.1f}%")
    print(f"  observed overall joinable={100*np.mean([vocab[''.join(r['a']) + ''.join(r['b'])] >= 2 for r in R]):.1f}%")
