"""B3 - model-free signature of 'word = letter + letter' ciphers.

If a word encodes two consecutive plaintext letters (prefix string -> letter 1, suffix string ->
letter 2) and the plaintext was respaced, then every adjacent pair of affix tokens is a pair of
adjacent plaintext letters, whether the pair sits inside a word (P_i,S_i) or straddles a space
(S_i,P_{i+1}), (U_i, P_{i+1}), ...  Hence
        I(P_i ; S_i)  ~=  I(last token of word i ; first token of word i+1)  ~=  I(letter_t ; letter_t+1)
(homophones only add noise to the estimate; by the data-processing inequality they cannot reduce
the true MI).  We estimate both with a shuffle baseline on affix strings from the stage-1
segmentation and compare Voynich with Naibbe / Naibbe-XL ciphertexts and the self-citation text.
To tame the plug-in bias with ~500 x 500 tables, affix strings are restricted to the 60 most
frequent per role (rest -> OTHER) and the bias is removed with 30 shuffles.
"""
import json, random, sys
from collections import Counter
import numpy as np
import voynich as v
from a08_boundary import mi_counts
from b1_segment import Segmenter
from naibbe_tools import ROOT, Naibbe

random.seed(3)

def mi_c(pairs, n=30):
    raw = mi_counts(Counter(pairs))
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    b = []
    for _ in range(n):
        random.shuffle(ys); b.append(mi_counts(Counter(zip(xs, ys))))
    return raw - float(np.mean(b)), float(np.std(b))

def analyse(name, lines, out, cap=60, letter_truth=None):
    counts = Counter(w for ln in lines for w in ln)
    seg = Segmenter(counts, seed=0).run()
    U, P, S = seg.inventories()
    top = {r: {k for k, _ in sorted(d.items(), key=lambda kv: -kv[1])[:cap]} for r, d in (("U", U), ("P", P), ("S", S))}
    tok = lambda r, s: (r, s if s in top[r] else "<o>")
    within, across = [], []
    for ln in lines:
        prev_last = None
        for w in ln:
            a = seg.analysis(w)
            if a is None:
                first = last = tok("U", w)
            else:
                first, last = tok("P", a[0]), tok("S", a[1])
                within.append((first, last))
            if prev_last is not None:
                across.append((prev_last, first))
            prev_last = last
    mw, sw = mi_c(within); ma, sa = mi_c(across)
    res = dict(n_within=len(within), n_across=len(across), mi_within=mw, mi_across=ma, U=len(U), P=len(P), S=len(S))
    print(f"{name:40s} |U|={len(U):4d} |P|={len(P):4d} |S|={len(S):4d}  I(prefix;suffix | same word)={mw:.3f}±{sw:.3f} (n={len(within)})   "
          f"I(last token; next first token)={ma:.3f}±{sa:.3f} (n={len(across)})", flush=True)
    out[name] = res

def main():
    out = {}
    pl = (ROOT / "external/naibbe/input/examples/nathist_book16.txt").read_text(encoding="utf-8").split("\n")
    for rl in (None, 11):
        enc = Naibbe(seed=3, relabel_seed=rl).encrypt(pl)
        analyse(f"Naibbe(Latin) {'published' if rl is None else 'relabelled'}", [[w for w, _, _ in ln] for ln in enc], out)
    dante = [l for l in (ROOT / "external/naibbe/input/examples/divina_commedia.txt").read_text(encoding="utf-8").split("\n") if l.strip()][4000:6200]
    enc = Naibbe(seed=5, relabel_seed=21).encrypt(dante)
    analyse("Naibbe(Italian) relabelled", [[w for w, _, _ in ln] for ln in enc], out)
    try:
        from b2_power import NaibbeXL, voynich_inventories
        U, P, S = voynich_inventories("B")
        for T in (6, 20):
            enc = NaibbeXL(U, P, S, T, seed=T).encrypt(pl)
            analyse(f"Naibbe-XL T={T} (Latin, Voynich-B affixes)", [[w for w, _ in ln] for ln in enc], out)
    except Exception as e:
        print("XL skipped:", e)
    sc = [ln.split() for ln in (ROOT / "data/synthetic/selfcitation_timm.txt").read_text().splitlines() if ln.strip()]
    analyse("Self-citation generator", sc, out)
    loci = v.paragraph_loci(v.load())
    for nm, pred in (("Voynich A", lambda l: l.lang == "A"), ("Voynich B", lambda l: l.lang == "B")):
        lines = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and pred(l)]
        analyse(nm, [ln for ln in lines if ln], out)
    loci = v.paragraph_loci(v.load(uncertain_as_space=False))
    lines = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1") and l.lang == "B"]
    analyse("Voynich B (uncertain spaces joined)", [ln for ln in lines if ln], out)
    json.dump(out, open(v.OUT / "b3_affix_mi.json", "w"), indent=1)

if __name__ == "__main__":
    sys.exit(main())
