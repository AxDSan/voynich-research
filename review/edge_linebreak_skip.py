import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""edge review: quantify scratch_linebreak.py's across-line pairing (lines dropped if <4 clean words,
then consecutive survivors paired). Counts pairs whose two lines are NOT physically consecutive in the
paragraph, and the MI of those vs. physically consecutive ones. Read-only w.r.t. analysis/."""
import sys
from collections import Counter
sys.path.insert(0, _ROOT + "/review")
sys.path.insert(0, _ROOT + "/analysis")
import voynich as v
import edge_common as e

loci = v.load()
for lang in ("A", "B"):
    phys, skip, lost_last = [], [], 0
    for para in v.paragraphs(loci):
        if para[0].lang != lang:
            continue
        raw = [l for l in para if l.ltype in ("P0", "P1")]
        cl = [[v.recode(w, "cuva") for w in l.words if v.is_clean(w)] for l in raw]
        idx = [i for i, ln in enumerate(cl) if len(ln) >= 4]  # scratch_linebreak.py:12
        for i, j in zip(idx, idx[1:]):
            pair = (cl[i][-1][-1], cl[j][0][0])  # scratch_linebreak.py:17-18
            (phys if j == i + 1 else skip).append(pair)
    print(f"[{lang}] across pairs physically consecutive n={len(phys)}  skipping >=1 line n={len(skip)}")
    if phys:
        print(f"    MI_corr physically consecutive = {e.mic(phys)['corr']:.4f}")
    if skip:
        print(f"    MI_corr skipping = {e.mic(skip)['corr']:.4f}")
