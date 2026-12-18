"""A16f - two regimes inside the edge coupling.
(i)  'split words': the two tokens concatenate to an attested single word type (ol+keedy -> olkeedy)
(ii) everything else (e.g. ...y q...), which never joins.
How does each depend on the gap, and does regime (ii) alone still show gap-dependent coupling?"""
import json, random, sys
from collections import Counter
import numpy as np
import voynich as v
from a08_boundary import mi_corrected
from gapdata import pairs

random.seed(5)
vocab = Counter(v.recode(w, "cuva") for l in v.load() for w in l.words if v.is_clean(w))
P = [p for p in pairs() if p.boundary == "certain" and p.lang in "AB"]
out = {}
for lang in "AB":
    R = [p for p in P if p.lang == lang]
    gaps = np.array([r.gap for r in R]); qs = np.quantile(gaps, np.linspace(0, 1, 6))
    print(f"\n[{lang}] n={len(R)}")
    res = []
    for i in range(5):
        sub = [r for r in R if qs[i] <= r.gap < qs[i + 1] or (i == 4 and r.gap == qs[5])]
        joined = [r for r in sub if vocab[r.a + r.b] >= 2]
        rest = [r for r in sub if vocab[r.a + r.b] < 2]
        mi_all = mi_corrected([(r.a[-1], r.b[0]) for r in sub])[0]
        mi_rest = mi_corrected([(r.a[-1], r.b[0]) for r in rest])[0]
        rest3 = [r for r in rest if len(r.a) >= 3 and len(r.b) >= 3]
        mi_rest3 = mi_corrected([(r.a[-1], r.b[0]) for r in rest3])[0]
        print(f"   gap quintile {i+1} [{qs[i]:.2f},{qs[i+1]:.2f}] n={len(sub):5d} concatenation attested: {100*len(joined)/len(sub):5.1f}%  "
              f"edge MI all={mi_all:.3f}  non-joinable={mi_rest:.3f}  non-joinable & both>=3 glyphs={mi_rest3:.3f} (n={len(rest3)})")
        res.append(dict(lo=float(qs[i]), hi=float(qs[i + 1]), n=len(sub), joinable=len(joined) / len(sub), mi_all=mi_all, mi_nonjoin=mi_rest, mi_nonjoin3=mi_rest3))
    out[lang] = res
    unc = [p for p in pairs() if p.boundary == "uncertain" and p.lang == lang]
    print(f"   uncertain spaces: concatenation attested {100*np.mean([vocab[r.a + r.b] >= 2 for r in unc]):.1f}% (n={len(unc)})")
    # chance level: random re-pairing of left and right words
    L = [r.a for r in R]; Rt = [r.b for r in R]; random.shuffle(Rt)
    print(f"   chance (random re-pairing): {100*np.mean([vocab[a + b] >= 2 for a, b in zip(L, Rt)]):.1f}%")
json.dump(out, open(v.OUT / "a16f_split_words.json", "w"), indent=1)
