import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Reproduce a15 Voynich A/B matched edge excess with the same estimator (copied from gibberish_recompute),
plus pooled-vs-per-chunk decomposition and chunk-overlap accounting. Reads voynich.py only (no main run).
"""
import random, sys
from collections import Counter
sys.path.insert(0, _ROOT + "/analysis")
sys.path.insert(0, _ROOT + "/review")
import numpy as np
import voynich as v
from gibberish_recompute import doc_counts, measure_from, mi_counts, stats
from gibberish_decomp import mix_terms

isv = lambda c: c in "oayeCSEU"
NSH = 200


def build(lang):
    loci = [l for l in v.paragraph_loci(v.load()) if l.ltype in ("P0", "P1") and l.lang == lang]
    lines = [[v.recode(w, "cuva") for w in l.words if v.is_clean(w)][:6] for l in loci]
    lines = [l for l in lines if len(l) >= 3]
    step = len(lines) // 38
    starts = list(range(0, len(lines) - 45, step))
    chunks = [lines[i:i + 45] for i in starts][:38]
    return lines, step, len(starts), chunks


if __name__ == "__main__":
    rng_seed = 99
    random.seed(rng_seed)
    for lang in "AB":
        lines, step, nstarts, chunks = build(lang)
        n_tokens = sum(len(l) for l in lines)
        pairs_total = sum(len(l) - 1 for c in chunks for l in c)
        covered = len({i for s in range(0, len(lines) - 45, step)[:38] for i in range(s, s + 45)})
        print(f"== Voynich {lang}: lines={len(lines)} words_in_lines={n_tokens} step={step} candidate_starts={nstarts} chunks_used={len(chunks)}")
        print(f"   chunk size 45 lines, step {step} -> consecutive chunks share {45 - step} lines ({(45-step)/45:.0%}); distinct lines covered by the 38 chunks = {covered}/{len(lines)}; pairs pooled={pairs_total}")
        pooled = stats(chunks, vowel=isv)
        print("   REPLAY-style pooled:", {k: round(float(val), 6) for k, val in pooled.items()})

        # per-chunk observed and shuffled MI (same within-line null), decomposition
        rng = random.Random(7)
        obs = [doc_counts(c, isv)[0] for c in chunks]
        shufs = []
        for _ in range(NSH):
            sd = [[rng.sample(ln, len(ln)) for ln in c] for c in chunks]
            shufs.append([doc_counts(c, isv)[0] for c in sd])
        keep = [i for i in range(len(chunks)) if sum(obs[i].values()) >= 80]
        exc_k = []
        for i in keep:
            mo = mi_counts(obs[i])
            ms = np.array([mi_counts(s[i]) for s in shufs])
            exc_k.append(mo - ms.mean())
        exc_k = np.array(exc_k)
        mo_pool = mi_counts(sum((obs[i] for i in keep), Counter()))
        ms_pool = np.array([mi_counts(sum((s[i] for i in keep), Counter())) for s in shufs])
        mo = mix_terms([obs[i] for i in keep])
        mixes = [mix_terms([s[i] for i in keep]) for s in shufs]
        print(f"   pooled (rng 7) excess = {mo_pool - ms_pool.mean():.6f}  (shuf sd {ms_pool.std():.6f})")
        print(f"   per-chunk excess: n={len(exc_k)} mean={exc_k.mean():.4f} median={np.median(exc_k):.4f} pos={int((exc_k>0).sum())}/{len(exc_k)}")
        print(f"   pair-weighted per-chunk excess = {np.average(exc_k, weights=[sum(obs[i].values()) for i in keep]):.4f}")
        print(f"   decomposition: obs gap(pooled - wmean)={mo['gap']:.4f}; shuf gap mean={np.mean([m['gap'] for m in mixes]):.4f}; gap difference (pooled excess - wmean excess)={mo['gap'] - np.mean([m['gap'] for m in mixes]):.4f}")
