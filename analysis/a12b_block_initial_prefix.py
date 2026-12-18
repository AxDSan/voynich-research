"""A12b - are block-initial words (line-initial, post-intrusion) ordinary words with an extra
first glyph?  For a word w = g + R:  A = 'w itself is an interior word type (>=2 other tokens)',
B = 'R is an interior word type (>=2 tokens)'.  Prefixing signature = P(B and not A).
Baseline = the same rate for interior words with the same first glyph (accidental decomposability).
Leave-one-out counts so that a token never vouches for itself."""
import json, sys
from collections import Counter, defaultdict
import numpy as np
import voynich as v

loci = v.paragraph_loci(v.load())
cls = defaultdict(list)
interior = Counter()
for para in v.paragraphs(loci):
    for li, l in enumerate(para):
        if l.ltype not in ("P0", "P1"): continue
        ws = [w if v.is_clean(w) else None for w in l.words]
        for i, w in enumerate(ws):
            if w is None: continue
            if i == 0 and l.par_start: cls["paragraph-initial"].append(w)
            elif i == 0: cls["line-initial"].append(w)
            elif i in l.breaks: cls["post-intrusion"].append(w)
            elif i == len(ws) - 1: cls["line-final"].append(w)
            else:
                cls["interior"].append(w); interior[w] += 1

def sig(words, g, self_counted):
    ws = [w for w in words if w.startswith(g) and not (g in ("s", "c") and w[:2] in ("sh", "ch")) and len(w) >= len(g) + 2]
    if len(ws) < 20: return None
    A = np.array([interior[w] - (1 if self_counted else 0) >= 2 for w in ws])
    B = np.array([interior[w[len(g):]] >= 2 for w in ws])
    return len(ws), A.mean(), B.mean(), (B & ~A).mean(), (~A).mean(), ((B & ~A).sum() / max(1, (~A).sum()))

out = {}
print("glyph  class               n    P(whole known)  P(rest known)  P(rest known & whole unknown)  P(rest known | whole unknown)")
for g in ("y", "s", "d", "o", "q", "t", "k", "p", "f", "ch", "sh", "l"):
    base = sig(cls["interior"], g, True)
    for c in ("interior", "line-initial", "post-intrusion", "paragraph-initial"):
        r = sig(cls[c], g, c == "interior")
        if r is None: continue
        out[f"{g}|{c}"] = r
        flag = ""
        if base and c != "interior" and r[5] > base[5] + 0.15: flag = "  <== prefix-like"
        print(f"  {g:3s}  {c:18s} {r[0]:5d}   {r[1]:.2f}            {r[2]:.2f}           {r[3]:.2f}                           {r[5]:.2f}{flag}")
json.dump(out, open(v.OUT / "a12b_block_initial_prefix.json", "w"), indent=1, default=float)
