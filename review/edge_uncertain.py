import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""edge review: MI of gap-pairs by boundary class (certain vs uncertain space), trimmed gap.
Checks whether 'uncertain' spaces behave like within-word joins. Read-only w.r.t. analysis/."""
import sys
import numpy as np
sys.path.insert(0, _ROOT + "/review")
sys.path.insert(0, _ROOT + "/analysis")
import voynich as v
import edge_common as e

loci = v.load()
d = e.spatial_data()
P = e.gap_pairs(d, loci)
for lang in ("A", "B"):
    for sep in ("certain", "uncertain"):
        R = [r for r in P if r["lang"] == lang and r["sep"] == sep]
        c = e.mic([(r["a"][-1], r["b"][0]) for r in R])
        cs = e.cond_stats([(r["a"][-1], r["b"][0]) for r in R])
        print(f"[{lang} {sep}] n={len(R)} MI_corr={c['corr']:.3f} (null mean {c['null_mean']:.3f}) "
              f"P(q|y)={cs['pq_y']:.3f} P(q|~y)={cs['pq_noty']:.3f} cvdiff={cs['cvdiff']:.3f}")
    # gap-matched comparison: certain pairs with gap below uncertain median
    unc = [r["gap"] for r in P if r["lang"] == lang and r["sep"] == "uncertain"]
    med = float(np.median(unc))
    R = [r for r in P if r["lang"] == lang and r["sep"] == "certain" and r["gap"] <= med]
    c = e.mic([(r["a"][-1], r["b"][0]) for r in R])
    print(f"[{lang} certain with gap <= uncertain median {med:.3f}] n={len(R)} MI_corr={c['corr']:.3f}")
