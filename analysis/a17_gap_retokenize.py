"""A17 - re-tokenise the text by PHYSICAL gap width instead of the transliterators' spaces.

Units = maximal runs of ZL tokens whose inter-token gap (normalised by page median box height)
is below a threshold theta (uncertain 'comma' spaces always merge).  For each theta: inventory
statistics and word-order information (held-out word-bigram gain, edge-glyph MI between units).
If Voynich 'words' were sub-word chunks of a natural language written with small internal
gaps, merged units should approach natural-language word-order statistics.
"""
import gzip, json, random, sys
from collections import Counter, defaultdict
import numpy as np
import voynich as v
from a05_word_order import cv_gain
from a08_boundary import mi_corrected
from a16_gap_coupling import SP

random.seed(2)

def build():
    d = json.load(gzip.open(SP)); groups, pages = d["groups"], d["pages"]
    loci = {(l.page, str(l.num)): l for l in v.load()}
    lines = defaultdict(list)   # (page, locus) -> list of (word, gap_to_next or None, boundary)
    toks = d["tokens"]
    for i, a in enumerate(toks):
        l = loci.get((a["page"], a["locus"]))
        if l is None or l.ltype not in ("P0", "P1"): continue
        w = a["text"].lower()
        gap = None
        b = toks[i + 1] if i + 1 < len(toks) else None
        if b and b["page"] == a["page"] and b["locus"] == a["locus"]:
            ga, gb = groups.get(a["group"]), groups.get(b["group"])
            if ga and gb and a["strict"] and b["strict"] and len(ga["tokens"]) == 1 and len(gb["tokens"]) == 1:
                h = pages[a["page"]]["median_height"]
                g = (gb["box"][0] - ga["box"][2]) / h
                if -0.5 < g < 3: gap = g
        lines[(a["page"], a["locus"])].append((w, gap, a["boundary"]))
    return lines, loci

def retok(lines, theta, lang, loci):
    out = []
    for key, seq in lines.items():
        if lang and loci[key].lang != lang: continue
        units, cur = [], ""
        for w, gap, bnd in seq:
            cur += w
            merge = (bnd == "uncertain") or (gap is not None and gap < theta and bnd == "certain")
            if not merge:
                units.append(cur); cur = ""
        if cur: units.append(cur)
        units = [u for u in units if u.isalpha()]
        if len(units) >= 2: out.append(units)
    return out

def report(name, seqs):
    ws = [w for s in seqs for w in s]
    fr = Counter(ws)
    hap = sum(1 for c in fr.values() if c == 1) / len(fr)
    hu, hb = cv_gain(seqs, 1)
    pairs = [(v.recode(a, "cuva")[-1], v.recode(b, "cuva")[0]) for s in seqs for a, b in zip(s[1:-1], s[2:-1])]
    emi = mi_corrected(pairs)[0] if len(pairs) > 500 else float("nan")
    rep = np.mean([a == b for s in seqs for a, b in zip(s, s[1:])])
    print(f"   {name:34s} tokens={len(ws):6d} types={len(fr):5d} hapax={hap:.2f} mean_len={np.mean([len(w) for w in ws]):.2f} "
          f"H1={hu:.2f} bigram-gain={hu-hb:+.3f} edgeMI={emi:.3f} rep={100*rep:.2f}%", flush=True)
    return dict(tokens=len(ws), types=len(fr), hapax=hap, gain=hu - hb, edge_mi=emi)

def main():
    lines, loci = build()
    out = {}
    for lang in ("A", "B"):
        print(f"[{lang}]")
        base = retok(lines, -9, lang, loci)   # only uncertain spaces merged
        raw = [[w for w, _, _ in seq if w.isalpha()] for key, seq in lines.items() if loci[key].lang == lang]
        out[f"{lang}_raw"] = report("ZL tokens (all spaces)", [s for s in raw if len(s) >= 2])
        out[f"{lang}_unc"] = report("uncertain spaces merged", base)
        for theta in (0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60):
            out[f"{lang}_{theta}"] = report(f"merge gaps < {theta:.2f} h", retok(lines, theta, lang, loci))
        # control: merge the same NUMBER of randomly chosen certain spaces
        for theta in (0.35, 0.45):
            target = out[f"{lang}_{theta}"]["tokens"]
            seqs = [[w for w, _, _ in seq if w.isalpha()] for key, seq in lines.items() if loci[key].lang == lang]
            seqs = [s for s in seqs if len(s) >= 2]
            n = sum(len(s) for s in seqs); p = 1 - target / n
            rnd = []
            for s in seqs:
                u, cur = [], s[0]
                for w in s[1:]:
                    if random.random() < p * len(s) / max(1, len(s) - 1): cur += w
                    else: u.append(cur); cur = w
                u.append(cur)
                if len(u) >= 2: rnd.append(u)
            out[f"{lang}_rand_{theta}"] = report(f"RANDOM merges (same rate as {theta:.2f})", rnd)
    json.dump(out, open(v.OUT / "a17_gap_retokenize.json", "w"), indent=1)

if __name__ == "__main__":
    sys.exit(main())
