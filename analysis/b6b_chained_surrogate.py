"""B6b - the chained model on the content-free edge-coupled surrogate (b9): the chained model
conditions emissions on the previous word's final-glyph class, so it scores the edge coupling
itself; the surrogate shows how much."""
import json
from collections import Counter
import voynich as v
from b1_segment import Segmenter
from b6_chained import gain, lm
from b9_edge_surrogate import surrogate

loci = v.paragraph_loci(v.load())
out = {}
for nm in "BA":
    lines = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and l.lang == nm]
    lines = [ln for ln in lines if ln]
    sur = surrogate(lines, seed=1)
    seg = Segmenter(Counter(w for ln in sur for w in ln), seed=0).run()
    for name in ("latin_pliny", "hebrew"):
        a, (pi, A) = lm(name)
        g, _, _ = gain(sur, seg, pi, A, True, n=3)
        out[f"surrogate_{nm}|chained|{name}"] = g
        print(f"surrogate of Voynich {nm}, chained model vs {name}: gain={g:+.4f}", flush=True)
        json.dump(out, open(v.OUT / "b6b_chained_surrogate.json", "w"), indent=1)
