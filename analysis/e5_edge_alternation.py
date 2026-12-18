"""E5 - does the edge coupling choose the next word, or only its optional first glyphs?

If the link between a word's last glyph x and the next word's start were a sound rule of a
language (elision or liaison between words), the next word itself would be chosen freely and
only a detachable prefix would adjust to x.  Split every word into prefix + stem, prefix in
{qo, q, o, none} (the 'q' / 'o' alternation of the qok- / ok- / k- families), s1 = first glyph
of the stem.  Chain rule:  I(x; prefix, s1) = I(x; s1) + I(x; prefix | s1).
  prefix alternation predicts   I(x; s1) ~ 0,  I(x; prefix | s1) ~ everything;
  whole-word choice predicts    I(x; s1) > 0.
All estimates are shuffle-corrected (x permuted within the conditioning stratum)."""
import json
import random
from collections import Counter, defaultdict

import numpy as np

import voynich as v
from a08_boundary import mi_counts
from gapdata import pairs

random.seed(5)


def split(w):
    if w[:2] == "qo":
        return "qo", w[2:]
    if w[0] in "qo" and len(w) > 1:
        return w[0], w[1:]
    return "", w


def mi(xs, ys, strata=None, nshuf=60):
    """I(x; y) or, with strata, I(x; y | stratum), minus the mean over shuffles of x within stratum."""
    strata = strata or [0] * len(xs)
    groups = defaultdict(list)
    for i, s in enumerate(strata):
        groups[s].append(i)
    n = len(xs)

    def val(xx):
        return sum(len(ii) / n * mi_counts(Counter((xx[i], ys[i]) for i in ii)) for ii in groups.values())
    raw = val(xs)
    b = []
    for _ in range(nshuf):
        xx = list(xs)
        for ii in groups.values():
            perm = [xs[i] for i in ii]
            random.shuffle(perm)
            for i, p in zip(ii, perm):
                xx[i] = p
        b.append(val(xx))
    return raw - float(np.mean(b)), float(np.std(b))


if __name__ == "__main__":
    out = {}
    for lang in "BA":
        P = [p for p in pairs() if p.lang == lang and p.boundary == "certain" and len(p.b) >= 2]
        gaps = np.array([p.gap for p in P])
        for label, sel in (("closest 40% of gaps", gaps <= np.quantile(gaps, 0.4)), ("all gaps", gaps > -9)):
            S = [p for p, k in zip(P, sel) if k]
            x = [p.a[-1] for p in S]
            pre, stem = zip(*(split(p.b) for p in S))
            s1 = [s[0] if s else "-" for s in stem]
            g1 = [p.b[0] for p in S]
            g2 = [p.b[1] for p in S]
            r = dict(n=len(S), first_glyph=mi(x, g1), prefix=mi(x, list(pre)), stem_start=mi(x, s1), prefix_given_stem_start=mi(x, list(pre), s1),
                     stem_start_given_prefix=mi(x, s1, list(pre)), second_glyph=mi(x, g2), second_given_first=mi(x, g2, g1))
            out[f"{lang}|{label}"] = r
            print(f"[{lang}] {label}: n={r['n']}")
            for k, lab in (("first_glyph", "I(x; first glyph of next word)"), ("second_glyph", "I(x; second glyph)"), ("second_given_first", "I(x; second glyph | first)"),
                           ("prefix", "I(x; prefix qo/q/o/none)"), ("stem_start", "I(x; first glyph of the stem)"),
                           ("prefix_given_stem_start", "I(x; prefix | stem start)"), ("stem_start_given_prefix", "I(x; stem start | prefix)")):
                print(f"      {lab:34s} {r[k][0]:+.4f}  (shuffle sd {r[k][1]:.4f})")
            if label.startswith("closest"):
                cls = lambda g: "y,l,d,o" if g in "yldo" else "other"
                tab = defaultdict(Counter)
                for xx, p_, s_ in zip(x, pre, s1):
                    tab[cls(xx)][p_ or "none"] += 1
                    tab[cls(xx) + " | stem"][v.decode(s_)] += 1
                for k_, c in tab.items():
                    tot = sum(c.values())
                    print(f"      after a word ending in {k_:16s}: " + "  ".join(f"{g}:{100 * n_ / tot:.0f}%" for g, n_ in c.most_common(8)))
                out[f"{lang}|tables"] = {k_: {g: n_ / sum(c.values()) for g, n_ in c.most_common(10)} for k_, c in tab.items()}
    json.dump(out, open(v.OUT / "e5_edge_alternation.json", "w"), indent=1)
