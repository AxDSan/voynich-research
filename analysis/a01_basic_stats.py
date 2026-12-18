"""A01 - character & word level statistics of the Voynich text vs. comparison corpora.

Outputs analysis/out/a01_basic_stats.json and a text table on stdout.
Metrics (all on running paragraph text, words separated by a single space):
  h0,h1,h2,h3   character entropies (bits/char) incl. space as a symbol
  h2w           conditional char entropy *within* words only (no space symbol)
  wlen_mean/sd  token word length;  type length mean
  ttr@N         type/token ratio at fixed N tokens; hapax share
  zipf_s        Zipf exponent (OLS on log rank/log freq, ranks 1..1000)
  rep1          P(word_i == word_{i-1})  (immediate repetition)
  near1         P(edit distance(word_i, word_{i-1}) == 1)
  Hw            unigram word entropy (bits/word)  -> bits per char of word info
"""
import json
import math
import sys
from collections import Counter

import numpy as np

import voynich as v

N_TOK = 30000  # fixed sample size for size-dependent metrics


def lev1(a: str, b: str) -> bool:
    """True if Levenshtein distance is exactly 1."""
    if a == b:
        return False
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(x != y for x, y in zip(a, b)) == 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = 0
    while i < la and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def metrics(words: list[str]) -> dict:
    words = words[:N_TOK]
    text = " ".join(words)
    h1, h2, h3 = v.char_entropies(text, 3)
    alpha = set(text)
    # within-word conditional entropy: bigrams that do not cross spaces
    big = Counter()
    uni = Counter()
    for w in words:
        for a, b in zip(w, w[1:]):
            big[a + b] += 1
            uni[a] += 1
    h2w = v.entropy(big) - v.entropy(uni)
    lens = np.array([len(w) for w in words])
    freq = Counter(words)
    types = list(freq)
    fr = np.array(sorted(freq.values(), reverse=True), dtype=float)
    k = min(1000, len(fr))
    slope = np.polyfit(np.log(np.arange(1, k + 1)), np.log(fr[:k]), 1)[0]
    Hw = v.entropy(freq)
    rep1 = sum(a == b for a, b in zip(words, words[1:])) / (len(words) - 1)
    near1 = sum(lev1(a, b) for a, b in zip(words, words[1:])) / (len(words) - 1)
    return dict(
        n_tok=len(words), alphabet=len(alpha) - 1, h0=math.log2(len(alpha)),
        h1=h1, h2=h2, h3=h3, h2w=h2w,
        wlen_mean=float(lens.mean()), wlen_sd=float(lens.std()),
        tlen_mean=float(np.mean([len(t) for t in types])),
        ttr=len(types) / len(words), hapax=sum(1 for c in freq.values() if c == 1) / len(types),
        zipf_s=float(-slope), Hw=Hw, Hw_per_char=Hw / (lens.mean() + 1),
        rep1=rep1, near1=near1,
    )


def main() -> None:
    loci = v.paragraph_loci(v.load())
    rows = {}
    for scheme in ("eva", "bench", "cuva"):
        for lang in ("all", "A", "B"):
            ws = [v.recode(w, scheme) for l in loci if lang in ("all", l.lang)
                  for w in l.words if v.is_clean(w)]
            rows[f"VMS-{scheme}-{lang}"] = metrics(ws)
    # other transliterations (EVA only) as robustness check
    for name in ("IT2a-n.txt", "RF1b-er.txt"):
        ws = v.words_of(v.paragraph_loci(v.load(name)))
        rows[f"VMS-eva-{name[:2]}"] = metrics(ws)
    for name, ws in v.reference_corpora(min_words=20000):
        rows[name] = metrics(ws)
    cols = ["n_tok", "alphabet", "h1", "h2", "h3", "h2w", "wlen_mean", "wlen_sd", "tlen_mean",
            "ttr", "hapax", "zipf_s", "Hw", "Hw_per_char", "rep1", "near1"]
    print(f"{'corpus':34s}" + "".join(f"{c:>10s}" for c in cols))
    for k, r in rows.items():
        print(f"{k:34s}" + "".join(
            f"{r[c]:10d}" if isinstance(r[c], int) else f"{r[c]:10.3f}" for c in cols))
    (v.OUT / "a01_basic_stats.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    sys.exit(main())
