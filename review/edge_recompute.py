import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""edge review (i)/(ii): within-line and across-line-break MI, A and B. Read-only w.r.t. analysis/."""
import sys, random
from collections import Counter
sys.path.insert(0, _ROOT + "/review")
sys.path.insert(0, _ROOT + "/analysis")
import voynich as v
import edge_common as e

loci = v.load()
paras = v.paragraphs(v.paragraph_loci(loci))
print("paragraphs:", len(paras))


def lines_for(para, minlen, clean_filter=True):
    out = []
    for l in para:
        if l.ltype not in ("P0", "P1"):
            continue
        ws = [v.recode(w, "cuva") for w in l.words if (not clean_filter or v.is_clean(w))]
        if len(ws) >= minlen:
            out.append(ws)
    return out


def within_pairs(lines, interior=True):
    P = []
    for ln in lines:
        if interior:
            P += [(ln[i][-1], ln[i + 1][0]) for i in range(1, len(ln) - 2)]
        else:
            P += [(ln[i][-1], ln[i + 1][0]) for i in range(len(ln) - 1)]
    return P


def across_pairs(lines):
    return [(l1[-1][-1], l2[0][0]) for l1, l2 in zip(lines, lines[1:])]


for lang in ("A", "B"):
    P4, P3 = [], []
    for para in paras:
        if para[0].lang != lang:
            continue
        P4.append(lines_for(para, 4))
        P3.append(lines_for(para, 3))
    res = {}
    for tag, PP in (("len>=4", P4), ("len>=3", P3)):
        w_int = []; w_all = []; acr = []
        for lines in PP:
            w_int += within_pairs(lines, True)
            w_all += within_pairs(lines, False)
            acr += across_pairs(lines)
        res[tag] = (w_int, w_all, acr)
        ci = e.mi_corrected(*zip(*w_int), nperm=200, seed=2)
        ca = e.mi_corrected(*zip(*acr), nperm=200, seed=2) if acr else None
        print(f"[{lang} {tag}] within-line interior n={len(w_int)} MI={ci['corr']:.4f} (raw {ci['raw']:.4f}, null {ci['null_mean']:.4f}+-{ci['null_sd']:.4f}); "
              f"all-adjacent n={len(w_all)} MI={e.mi_corrected(*zip(*w_all), nperm=200, seed=2)['corr']:.4f}; "
              f"across n={len(acr)} MI={ca['corr'] if ca else float('nan'):.4f}")
        print(f"        cond within {e.cond_stats(w_int)}")
        if acr:
            print(f"        cond across {e.cond_stats(acr)}")

# Unclean-word removal adjacency: fraction of within-line pairs whose two words are NOT adjacent in the raw line
for lang in ("A", "B"):
    nonadj = adj = 0
    for para in paras:
        if para[0].lang != lang:
            continue
        for l in para:
            if l.ltype not in ("P0", "P1"):
                continue
            raw = l.words
            keep = [i for i, w in enumerate(raw) if v.is_clean(w)]
            for j in range(len(keep) - 1):
                if keep[j + 1] == keep[j] + 1:
                    adj += 1
                else:
                    nonadj += 1
    print(f"[{lang}] clean-word neighbour pairs: adjacent in raw line={adj}, separated by an unclean word={nonadj} ({nonadj/(adj+nonadj):.3f})")

# Compare MI of adjacent-only pairs (both words clean and raw-adjacent) against all clean-neighbour pairs
for lang in ("A", "B"):
    adj_pairs, all_pairs = [], []
    for para in paras:
        if para[0].lang != lang:
            continue
        for l in para:
            if l.ltype not in ("P0", "P1"):
                continue
            raw = l.words
            keep = [i for i, w in enumerate(raw) if v.is_clean(w)]
            if len(keep) < 4:
                continue
            for j in range(1, len(keep) - 2):
                pa = (v.recode(raw[keep[j]], "cuva")[-1], v.recode(raw[keep[j + 1]], "cuva")[0])
                all_pairs.append(pa)
                if keep[j + 1] == keep[j] + 1:
                    adj_pairs.append(pa)
    ca = e.mi_corrected(*zip(*all_pairs), nperm=200, seed=2)
    cb = e.mi_corrected(*zip(*adj_pairs), nperm=200, seed=2)
    print(f"[{lang}] MI all clean-neighbour pairs={ca['corr']:.4f} (n={len(all_pairs)}); raw-adjacent only={cb['corr']:.4f} (n={len(adj_pairs)})")
