import voynich as v, unicodedata
from collections import Counter
def isv(c):
    b = unicodedata.normalize("NFD", c)[0]
    return b in "aeiouyäöüœæ"
for name, ws in v.reference_corpora(min_words=30000, synthetic=False):
    ws = ws[:35000]
    within = Counter(); across = Counter()
    for w in ws:
        for a,b in zip(w, w[1:]): within[(isv(a), isv(b))] += 1
    for a,b in zip(ws, ws[1:]):
        if len(a)>=3 and len(b)>=3: across[(isv(a[-1]), isv(b[0]))] += 1
    f = lambda c, x: c[(x, True)]/(c[(x,True)]+c[(x,False)])
    print(f"{name:26s} within: P(V|V)={f(within,True):.3f} P(V|C)={f(within,False):.3f} | across: P(initV|finV)={f(across,True):.3f} P(initV|finC)={f(across,False):.3f}  diff={f(across,False)-f(across,True):+.3f}")
