import voynich as v, a08_boundary as b
from collections import Counter
for uas in (True, False):
    loci = v.paragraph_loci(v.load(uncertain_as_space=uas))
    for name, pred in (("all", lambda l: True), ("A", lambda l: l.lang=="A"), ("B", lambda l: l.lang=="B")):
        L = b.lines_of(loci, pred)
        pairs = [(ln[i][-1], ln[i+1][0]) for ln in L for i in range(1, len(ln)-2)]
        # exclude pairs where either word is a single glyph
        pairs2 = [(ln[i][-1], ln[i+1][0]) for ln in L for i in range(1, len(ln)-2) if len(ln[i])>1 and len(ln[i+1])>1]
        pairs3 = [(ln[i][-1], ln[i+1][0]) for ln in L for i in range(1, len(ln)-2) if len(ln[i])>2 and len(ln[i+1])>2]
        print(f"uncertain_as_space={uas} {name}: MI={b.mi_corrected(pairs)[0]:.4f} (n={len(pairs)})  no 1-glyph words: {b.mi_corrected(pairs2)[0]:.4f} (n={len(pairs2)}) both len>=3: {b.mi_corrected(pairs3)[0]:.4f} (n={len(pairs3)})")
