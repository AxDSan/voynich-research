import gzip, json, math
from collections import Counter
import numpy as np
import voynich as v
from a03_positional import jsd
from a16_gap_coupling import SP
d = json.load(gzip.open(SP)); groups, pages = d["groups"], d["pages"]
loci = {(l.page, str(l.num)): l for l in v.load()}
toks = d["tokens"]
for lang in "AB":
    ini = {"line-initial": Counter(), "narrow": Counter(), "mid": Counter(), "wide": Counter(), "widest5": Counter()}
    fin = {"line-final": Counter(), "narrow": Counter(), "mid": Counter(), "wide": Counter(), "widest5": Counter()}
    rows = []
    prev = None
    for i, a in enumerate(toks):
        l = loci.get((a["page"], a["locus"]))
        if l is None or l.lang != lang or l.ltype not in ("P0", "P1"): prev = None; continue
        w = a["text"].lower()
        if not w.isalpha(): prev = None; continue
        cw = v.recode(w, "cuva")
        first = prev is None or prev["locus"] != a["locus"] or prev["page"] != a["page"]
        if first and not l.par_start: ini["line-initial"][cw[0]] += 1
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        if (nxt is None or nxt["locus"] != a["locus"] or nxt["page"] != a["page"]) and not l.par_end: fin["line-final"][cw[-1]] += 1
        if not first and prev["boundary"] == "certain" and prev["strict"] and a["strict"]:
            ga, gb = groups.get(prev["group"]), groups.get(a["group"])
            if ga and gb and len(ga["tokens"]) == 1 and len(gb["tokens"]) == 1:
                h = pages[a["page"]]["median_height"]; gap = (gb["box"][0] - ga["box"][2]) / h
                if -0.5 < gap < 2.5: rows.append((gap, v.recode(prev["text"].lower(), "cuva")[-1] if prev["text"].isalpha() else None, cw[0]))
        prev = a
    gaps = np.array([r[0] for r in rows]); q = np.quantile(gaps, [1/3, 2/3, 0.95])
    for g, f, c in rows:
        k = "narrow" if g < q[0] else "mid" if g < q[1] else "wide"
        ini[k][c] += 1
        if f: fin[k][f] += 1
        if g >= q[2]:
            ini["widest5"][c] += 1
            if f: fin["widest5"][f] += 1
    print(f"\n[{lang}] first-glyph distributions; JSD (bits) to LINE-INITIAL:", {k: round(jsd(ini[k], ini["line-initial"]), 4) for k in ("narrow", "mid", "wide", "widest5")})
    keys = [g for g, _ in (ini["line-initial"] + ini["mid"]).most_common(12)]
    for k in ini:
        n = sum(ini[k].values())
        print(f"   {k:13s} n={n:5d} " + " ".join(f"{v.decode(g)}:{ini[k][g]/n:.3f}" for g in keys))
    print(f"[{lang}] last-glyph distributions; JSD to LINE-FINAL:", {k: round(jsd(fin[k], fin["line-final"]), 4) for k in ("narrow", "mid", "wide", "widest5")})
    keys = [g for g, _ in (fin["line-final"] + fin["mid"]).most_common(10)]
    for k in fin:
        n = sum(fin[k].values())
        print(f"   {k:13s} n={n:5d} " + " ".join(f"{v.decode(g)}:{fin[k][g]/n:.3f}" for g in keys))
