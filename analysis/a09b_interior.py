"""A09b - order information that is NOT a line-position effect.
Shuffle only the interior words of each line (first and last word stay in place), so every
line-initial / line-final regularity is preserved in the control.  I_interior is the bits/word
(by all words) that a char n-gram model gains from the true order of interior words."""
import json, random, sys
import voynich as v
from a09_charlm_order import cv_bits, voynich_lines, rewrap_lines

random.seed(12)

def interior_shuffle(seqs):
    out = []
    for s in seqs:
        mid = s[1:-1]
        random.shuffle(mid)
        out.append(s[:1] + mid + s[-1:] if len(s) > 2 else s[:])
    return out

def analyse(name, seqs, out):
    seqs = [s for s in seqs if len(s) >= 5]
    n = sum(len(s) for s in seqs)
    n_int = sum(len(s) - 2 for s in seqs)
    hr = cv_bits(seqs)
    hs = sum(cv_bits(interior_shuffle(seqs)) for _ in range(2)) / 2
    out[name] = dict(n=n, H_real=hr, H_interior_shuf=hs, I_interior=hs - hr, I_per_interior_word=(hs - hr) * n / n_int)
    print(f"{name:30s} n={n:6d} H_real={hr:7.3f} H_intShuf={hs:7.3f} I_interior={hs-hr:6.3f} bits/word "
          f"({(hs-hr)*n/n_int:.3f} per interior word)", flush=True)

loci = v.paragraph_loci(v.load())
out = {}
tmpl = voynich_lines(loci, lambda l: True)
analyse("VMS-all", tmpl, out)
analyse("VMS-A", voynich_lines(loci, lambda l: l.lang == "A"), out)
analyse("VMS-B", voynich_lines(loci, lambda l: l.lang == "B"), out)
loci2 = v.paragraph_loci(v.load(uncertain_as_space=False))
analyse("VMS-all (uncertain spaces joined)", voynich_lines(loci2, lambda l: True), out)
for name, ws in v.reference_corpora(min_words=30000):
    analyse(name, rewrap_lines(ws, tmpl), out)
(v.OUT / "a09b_interior.json").write_text(json.dumps(out, indent=1))
