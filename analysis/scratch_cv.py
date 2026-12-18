import voynich as v, numpy as np
from collections import Counter
V = set("oay") | {"e", "E", "U", "C", "S"}   # o a y e ee eee ch sh   (cuva aliases)
loci = v.paragraph_loci(v.load(uncertain_as_space=False))
for lang in "AB":
    within = Counter(); across = Counter(); fin = Counter(); ini = Counter()
    for l in loci:
        if l.ltype not in ("P0","P1") or l.lang != lang: continue
        ws = [v.recode(w,"cuva") for w in l.words if v.is_clean(w)]
        for w in ws:
            for a,b in zip(w, w[1:]): within[(a in V, b in V)] += 1
        for a,b in zip(ws[1:-1], ws[2:-1]):
            if len(a)>=3 and len(b)>=3:
                across[(a[-1] in V, b[0] in V)] += 1
        for w in ws[1:-1]:
            fin[w[-1] in V]+=1; ini[w[0] in V]+=1
    f = lambda c, x: c[(x, True)]/(c[(x,True)]+c[(x,False)])
    print(f"[{lang}] within-word: P(next V | cur V)={f(within,True):.3f}  P(next V | cur C)={f(within,False):.3f}")
    print(f"     across space: P(init V | final V)={f(across,True):.3f}  P(init V | final C)={f(across,False):.3f}   marginal P(init V)={ini[True]/sum(ini.values()):.3f} P(final V)={fin[True]/sum(fin.values()):.3f}")
