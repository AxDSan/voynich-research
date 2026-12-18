import voynich as v, numpy as np
from collections import defaultdict
loci = v.paragraph_loci(v.load())
feats = {"q-": lambda w: w[0]=="q", "ch/sh-": lambda w: w[:2] in ("ch","sh"), "o-": lambda w: w[0]=="o", "d-": lambda w: w[0]=="d",
         "a-": lambda w: w[0]=="a", "s-": lambda w: w[0]=="s" and w[:2]!="sh", "y-": lambda w: w[0]=="y", "l-": lambda w:w[0]=="l",
         "k/t-": lambda w: w[0] in "kt", "-y": lambda w: w[-1]=="y", "-n": lambda w: w[-1]=="n", "-l": lambda w: w[-1]=="l", "-r": lambda w: w[-1]=="r",
         "-m": lambda w: w[-1]=="m", "-edy": lambda w: w.endswith("edy"), "len": len, "gallows": lambda w: any(c in w for c in "ktpf")}
for lang in ("A", "B"):
    for anchor in ("start", "end"):
        prof = {f: defaultdict(list) for f in feats}
        for l in loci:
            if l.ltype not in ("P0","P1") or l.lang != lang or l.par_start: continue
            ws = [w for w in l.words if v.is_clean(w)]
            if len(ws) < 10: continue
            for i, w in enumerate(ws):
                j = i if anchor == "start" else len(ws)-1-i
                if j < 9:
                    for f, fn in feats.items(): prof[f][j].append(float(fn(w)))
        print(f"\n[{lang}] position counted from line {anchor} (0-based), lines>=10 words, n per pos ~{len(prof['len'][0])}")
        print("          " + " ".join(f"{j:6d}" for j in range(9)))
        for f in feats:
            print(f"  {f:8s}" + " ".join(f"{np.mean(prof[f][j]):6.3f}" for j in range(9)))
