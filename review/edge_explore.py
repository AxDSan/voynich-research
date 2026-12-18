import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""edge review: data facts (read-only exploration)."""
import gzip, json, sys
from collections import Counter
sys.path.insert(0, _ROOT + "/analysis")
import voynich as v

SP = _ROOT + "/external/voynich-spatial/vms-spatial/data/manuscript/spatial_review.json.gz"
d = json.load(gzip.open(SP))
toks, groups = d["tokens"], d["groups"]
print("policies:", json.dumps(d["policies"], indent=0)[:1500])
print("metrics:", json.dumps(d["metrics"])[:1200])
print("boundary:", Counter(t["boundary"] for t in toks))
print("after:", Counter(t.get("after") for t in toks))
print("strict:", Counter(t["strict"] for t in toks))
print("sensitivity:", Counter(t.get("sensitivity") for t in toks))
print("locus_type:", Counter(t["locus_type"] for t in toks))
print("group status:", Counter(g.get("status") for g in groups.values()))
print("ntokens per group:", Counter(len(g["tokens"]) for g in groups.values()))
print("flags on tokens:", Counter(f for t in toks for f in t.get("flags", [])).most_common(20))
print("box sample keys:", list(groups[next(iter(groups))].keys()))
print("after x boundary:", Counter((t.get("after"), t["boundary"]) for t in toks))

L = v.load()
print("n loci", len(L))
print("ltype counts:", Counter(l.ltype for l in L).most_common(30))
keys = Counter((l.page, l.num) for l in L)
print("duplicate (page,num) loci:", sum(1 for k, c in keys.items() if c > 1), [k for k, c in keys.items() if c > 1][:10])
print("lang of loci:", Counter(l.lang for l in L))
print("paragraph-type loci (ltype,lang):", Counter((l.ltype, l.lang) for l in v.paragraph_loci(L)).most_common(20))
zl = {}
for l in L:
    zl.setdefault((l.page, str(l.num)), []).append(l)
bad, ex = 0, []
for t in toks:
    ls = zl.get((t["page"], t["locus"]))
    if not ls:
        bad += 1
        if len(ex) < 15: ex.append(("noloc", t["id"], t["text"]))
        continue
    words = [w for l in ls for w in l.words]
    raw = t["text"].lower()
    if raw not in words and raw.replace("'", "") not in words:
        bad += 1
        if len(ex) < 15: ex.append((t["id"], t["text"], t["after"]))
print("token text not found among ZL words of its locus:", bad, "of", len(toks), ex[:15])
