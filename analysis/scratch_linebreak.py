import voynich as v, numpy as np, random
from collections import Counter
from a08_boundary import mi_corrected
random.seed(1)
loci = v.paragraph_loci(v.load())
for lang in ("A","B"):
    within, across, first2 = [], [], []
    wq = Counter(); aq = Counter()
    for para in v.paragraphs(loci):
        if para[0].lang != lang: continue
        lines = [[v.recode(w,"cuva") for w in l.words if v.is_clean(w)] for l in para if l.ltype in ("P0","P1")]
        lines = [ln for ln in lines if len(ln) >= 4]
        for ln in lines:
            for a, b in zip(ln[1:-1], ln[2:-1]):
                within.append((a[-1], b[0])); wq[(a[-1]=="y", b[0]=="q")] += 1
            first2.append((ln[0][-1], ln[1][0]))
        for l1, l2 in zip(lines, lines[1:]):
            across.append((l1[-1][-1], l2[0][0])); aq[(l1[-1][-1]=="y", l2[0][0]=="q")] += 1
    f = lambda c: (c[(True,True)]/(c[(True,True)]+c[(True,False)]), c[(False,True)]/(c[(False,True)]+c[(False,False)]))
    print(f"[{lang}] within-line interior MI={mi_corrected(within)[0]:.4f} (n={len(within)})  line-break MI={mi_corrected(across)[0]:.4f} (n={len(across)})  word1->word2 MI={mi_corrected(first2)[0]:.4f} (n={len(first2)})")
    print(f"     P(next starts q | prev ends y) vs (| prev not y): within-line {f(wq)[0]:.3f} vs {f(wq)[1]:.3f};  across line break {f(aq)[0]:.3f} vs {f(aq)[1]:.3f}")
