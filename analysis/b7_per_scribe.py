"""B7 - blind Naibbe-family attack per scribe/section (a cipher key could differ between hands).
Same pipeline as b4, on scribe 1 (herbal A; pharma A), scribe 2 (bio; herbal B + text), scribe 3 (stars)."""
import json, sys
from collections import Counter
import voynich as v
from b4_multilang import lm_for, run_attack

LMS = ["latin_pliny", "italian", "german_luther", "french", "hebrew", "arabic", "greek", "turkish"]
lms = {n: lm_for(n) for n in LMS}
loci = v.paragraph_loci(v.load())
subsets = {
    "scribe1_herbalA": lambda l: l.hand == "1" and l.section == "herbal",
    "scribe1_pharma": lambda l: l.hand == "1" and l.section == "pharma",
    "scribe2_bio": lambda l: l.hand == "2" and l.section == "bio",
    "scribe2_other": lambda l: l.hand == "2" and l.section != "bio",
    "scribe3_stars": lambda l: l.hand == "3" and l.section == "stars",
}
out = {}
for nm, pred in subsets.items():
    lines = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and pred(l)]
    lines = [ln for ln in lines if ln]
    print(f"== {nm} ({sum(len(l) for l in lines)} words)", flush=True)
    out[nm] = run_attack(lines, lms, n_restarts=4)
    json.dump(out, open(v.OUT / "b7_per_scribe.json", "w"), indent=1)
