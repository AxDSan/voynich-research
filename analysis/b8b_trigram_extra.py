"""B8b - trigram attack, two extra controls:
 (1) vowelless ('abjad') Latin / Italian / German plaintext: known-answer cipher (Naibbe-XL T=6,
     22.5k words) and Voynich A/B under the consonant-skeleton trigram models;
 (2) the content-free edge-coupled surrogate of Voynich B (b9) under the trigram models, to see
     how much of the real text's trigram gain is edge coupling."""
import json, sys
import langs
import voynich as v
from b2_power import voynich_inventories
from b4_multilang import NaibbeXLAny
from b8_trigram import attack, trigram_lm, lm_tri
from b9_edge_surrogate import surrogate

VOW = set("aeiouy")
out = {}
def lm_abjad(name):
    lines = langs.load(name)
    alpha = "".join(c for c in langs.alphabet(name) if c not in VOW)
    return alpha, trigram_lm(["".join(c for c in ln if c in alpha) for ln in lines[:len(lines) // 2]], alpha)

part = sys.argv[1]
loci = v.paragraph_loci(v.load())
vms = {nm: [ln for ln in ([w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and l.lang == nm) if ln] for nm in "AB"}
if part == "abjad":
    U, P, S = voynich_inventories("B")
    for name in ("latin_pliny", "italian", "german_luther"):
        alpha, lm = lm_abjad(name)
        lines = langs.load(name)
        enc = NaibbeXLAny(U, P, S, alpha, 6, seed=6).encrypt(lines[len(lines) // 2:], 22500)
        attack(f"CIPHER vowelless {name} T=6 vs vowelless {name}", [[w for w, _ in ln] for ln in enc], lm, alpha,
               truth=[[c for _, c in ln] for ln in enc], out=out)
        for nm in "BA":
            attack(f"Voynich {nm} vs vowelless {name}", vms[nm], lm, alpha, out=out)
        json.dump(out, open(v.OUT / "b8b_abjad.json", "w"), indent=1)
else:
    sur = surrogate(vms["B"], seed=1)
    for name in ("hebrew", "german_luther", "latin_pliny", "italian", "arabic"):
        alpha, lm = lm_tri(name)
        attack(f"edge-coupled surrogate of Voynich B vs {name}", sur, lm, alpha, out=out)
        json.dump(out, open(v.OUT / "b8b_surrogate.json", "w"), indent=1)
