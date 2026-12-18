"""C1b - spread of the dictionary-hit rate over independent Markov surrogates of Voynich B
(the null distribution for table T8) and over EM restarts on the real text."""
import json, sys
import voynich as v
from c1_glyph_substitution import attack, lm_with_space, markov_surrogate

langs_ = sys.argv[1].split(",")
loci = v.paragraph_loci(v.load())
B = [[v.recode(w, "cuva") for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and l.lang == "B"]
B = [ln for ln in B if ln]
out = {}
for lang in langs_:
    alpha, pi, A, vocab = lm_with_space(lang)
    hits = []
    for seed in (11, 12, 13, 14):
        r = attack(markov_surrogate(B, seed=seed), alpha, pi, A, vocab, n_restarts=2)
        hits.append(r["dict_hit"])
        print(f"{lang:14s} surrogate seed {seed}: dict-hit {100*r['dict_hit']:.1f}%", flush=True)
    out[lang] = hits
    json.dump(out, open(v.OUT / f"c1b_surrogate_spread_{langs_[0]}.json", "w"), indent=1)
