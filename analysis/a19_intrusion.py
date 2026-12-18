"""A19 - natural experiment: word pairs separated by a DRAWING intrusion (<-> in ZL).
The plant drawing forces a large physical gap between two textually adjacent words; where the
drawing falls has nothing to do with phrase structure.  If the edge coupling belonged to the
text (sandhi, syntax, cipher state) it should survive the interruption; if it belongs to the act
of writing one word right after another it should vanish, as it does at wide gaps and line breaks.
"""
import json, random, sys
from collections import Counter
import numpy as np
import voynich as v
from a08_boundary import mi_counts

random.seed(17)
V = set("oayeCSEU")

def stats(pairs, nshuf=300):
    raw = mi_counts(Counter(pairs))
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    b = []
    for _ in range(nshuf):
        random.shuffle(ys); b.append(mi_counts(Counter(zip(xs, ys))))
    cv = Counter((a in V, c in V) for a, c in pairs)
    f = lambda x: cv[(x, True)] / max(1, cv[(x, True)] + cv[(x, False)])
    yq = Counter((a == "y", c == "q") for a, c in pairs)
    py = yq[(True, True)] / max(1, yq[(True, True)] + yq[(True, False)]); pn = yq[(False, True)] / max(1, yq[(False, True)] + yq[(False, False)])
    return dict(n=len(pairs), mi_excess=raw - float(np.mean(b)), z=(raw - np.mean(b)) / np.std(b), cvdiff=f(False) - f(True), pq_y=py, pq_n=pn)

out = {}
for uas in (True,):
    loci = v.paragraph_loci(v.load())
    for lang in ("A", "B", "AB"):
        intr, ordn = [], []
        for l in loci:
            if l.ltype not in ("P0", "P1", "Pb") or l.lang not in lang: continue
            ws = [v.recode(w, "cuva") if v.is_clean(w) else None for w in l.words]
            for i in range(1, len(ws)):
                a, b = ws[i - 1], ws[i]
                if a is None or b is None: continue
                (intr if i in l.breaks else ordn).append((a[-1], b[0]))
        si = stats(intr)
        # ordinary boundaries subsampled to the same n (distribution of the estimator)
        sub = [stats(random.sample(ordn, len(intr)), nshuf=60) for _ in range(40)]
        so = {k: float(np.mean([s[k] for s in sub])) for k in ("mi_excess", "cvdiff", "pq_y", "pq_n")}
        sd = {k: float(np.std([s[k] for s in sub])) for k in ("mi_excess", "cvdiff")}
        print(f"[{lang}] across drawing intrusion: n={si['n']} MI excess={si['mi_excess']:+.3f} (z={si['z']:+.1f}) CVdiff={si['cvdiff']:+.3f} P(q|y)={si['pq_y']:.3f} P(q|~y)={si['pq_n']:.3f}")
        print(f"      ordinary spaces, same n (40 subsamples): MI excess={so['mi_excess']:+.3f}±{sd['mi_excess']:.3f} CVdiff={so['cvdiff']:+.3f}±{sd['cvdiff']:.3f} P(q|y)={so['pq_y']:.3f} P(q|~y)={so['pq_n']:.3f}")
        out[lang] = dict(intrusion=si, ordinary_mean=so, ordinary_sd=sd)
json.dump(out, open(v.OUT / "a19_intrusion.json", "w"), indent=1, default=float)
