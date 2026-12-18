"""A19b - what do words look like immediately AFTER and BEFORE a drawing intrusion?
Compare first-glyph distribution of post-intrusion words with line-initial words and with ordinary
mid-line words (same pages), and last-glyph distribution of pre-intrusion words with line-final words."""
import json, sys
from collections import Counter
import voynich as v
from a03_positional import jsd

out = {}
loci = v.paragraph_loci(v.load())
for lang in "AB":
    ini = {"line-initial": Counter(), "post-intrusion": Counter(), "ordinary mid-line": Counter()}
    fin = {"line-final": Counter(), "pre-intrusion": Counter(), "ordinary mid-line": Counter()}
    for l in loci:
        if l.ltype not in ("P0", "P1", "Pb") or l.lang != lang or not l.breaks: continue   # only lines WITH an intrusion
        ws = [v.recode(w, "cuva") if v.is_clean(w) else None for w in l.words]
        for i, w in enumerate(ws):
            if w is None: continue
            if i == 0 and not l.par_start: ini["line-initial"][w[0]] += 1
            elif i in l.breaks: ini["post-intrusion"][w[0]] += 1
            elif i > 0: ini["ordinary mid-line"][w[0]] += 1
            if i == len(ws) - 1: fin["line-final"][w[-1]] += 1
            elif (i + 1) in l.breaks: fin["pre-intrusion"][w[-1]] += 1
            else: fin["ordinary mid-line"][w[-1]] += 1
    print(f"\n[{lang}] lines containing a drawing intrusion")
    keys = [g for g, _ in (ini["line-initial"] + ini["ordinary mid-line"]).most_common(11)]
    for k, c in ini.items():
        n = sum(c.values())
        print(f"   first glyph, {k:18s} n={n:5d} " + " ".join(f"{v.decode(g)}:{c[g]/n:.3f}" for g in keys))
    j1, j2 = jsd(ini["post-intrusion"], ini["line-initial"]), jsd(ini["post-intrusion"], ini["ordinary mid-line"])
    print(f"   JSD(post-intrusion, line-initial)={j1:.3f}  JSD(post-intrusion, ordinary)={j2:.3f}  JSD(line-initial, ordinary)={jsd(ini['line-initial'], ini['ordinary mid-line']):.3f}")
    keys = [g for g, _ in (fin["line-final"] + fin["ordinary mid-line"]).most_common(9)]
    for k, c in fin.items():
        n = sum(c.values())
        print(f"   last glyph,  {k:18s} n={n:5d} " + " ".join(f"{v.decode(g)}:{c[g]/n:.3f}" for g in keys))
    j3, j4 = jsd(fin["pre-intrusion"], fin["line-final"]), jsd(fin["pre-intrusion"], fin["ordinary mid-line"])
    print(f"   JSD(pre-intrusion, line-final)={j3:.3f}  JSD(pre-intrusion, ordinary)={j4:.3f}  JSD(line-final, ordinary)={jsd(fin['line-final'], fin['ordinary mid-line']):.3f}")
    out[lang] = dict(jsd_post_vs_lineinit=j1, jsd_post_vs_ordinary=j2, jsd_pre_vs_linefinal=j3, jsd_pre_vs_ordinary=j4)
json.dump(out, open(v.OUT / "a19b_intrusion_initials.json", "w"), indent=1)
