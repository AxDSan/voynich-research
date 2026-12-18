"""A12 - the 'layout layer': are line/paragraph-position glyphs ADDED to otherwise ordinary words?

(a) paragraph-initial gallows: W = g+R. Is R an attested ordinary word more often than for
    gallows-initial words elsewhere?  (gallows as decorated initial / pilcrow)
(b) line-initial s/d/y/o + R
(c) line-final  R + m/g  ->  which ending does the stem take elsewhere?
(d) smooth positional gradients inside the line (not only first/last word)
(e) top-line effect: p/f anywhere in the first line of a paragraph
"""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

import voynich as v


def main():
    loci = v.paragraph_loci(v.load())
    paras = []
    for para in v.paragraphs(loci):
        lines = [[w for w in l.words if v.is_clean(w)] for l in para if l.ltype in ("P0", "P1")]
        lines = [ln for ln in lines if ln]
        if lines:
            paras.append((para[0], lines))
    # interior words (not first/last of line, not in first line of paragraph) = 'ordinary' text
    interior = Counter()
    pos = defaultdict(list)  # category -> words
    for head, lines in paras:
        for li, ln in enumerate(lines):
            for wi, w in enumerate(ln):
                if li == 0 and wi == 0:
                    pos["par_init"].append(w)
                elif wi == 0:
                    pos["line_init"].append(w)
                elif wi == len(ln) - 1 and len(ln) > 2:
                    pos["line_final"].append(w)
                elif li == 0:
                    pos["top_line_mid"].append(w)
                else:
                    pos["interior"].append(w)
                    interior[w] += 1
    N = sum(interior.values())
    out = {k: len(x) for k, x in pos.items()}
    print("counts:", out)

    def attested(r, k=3):
        return interior[r] >= k

    def strip_test(words, glyphs, label):
        rows = {}
        for g in glyphs:
            ws = [w for w in words if w.startswith(g) and len(w) > len(g) + 1]
            if len(ws) < 25:
                continue
            ok = np.mean([attested(w[len(g):]) for w in ws])
            whole = np.mean([attested(w) for w in ws])
            # same test on interior words with this initial
            iw = [w for w in pos["interior"] if w.startswith(g) and len(w) > len(g) + 1]
            ok_i = np.mean([attested(w[len(g):]) for w in iw]) if iw else float("nan")
            whole_i = np.mean([interior[w] >= 4 for w in iw]) if iw else float("nan")  # itself counted once
            rows[g] = dict(n=len(ws), remainder_attested=float(ok), whole_attested=float(whole),
                           interior_n=len(iw), interior_remainder_attested=float(ok_i), interior_whole_attested=float(whole_i))
            print(f"  {label} '{g}': n={len(ws):4d} whole-word attested={whole:.2f} remainder attested={ok:.2f} | "
                  f"interior '{g}'-words n={len(iw):5d} whole={whole_i:.2f} remainder={ok_i:.2f}")
        return rows

    print("\n(a) paragraph-initial words: strip first glyph")
    out["par_init"] = strip_test(pos["par_init"], ["p", "t", "k", "f"], "par-init")
    print("\n(b) line-initial words: strip first glyph")
    out["line_init"] = strip_test(pos["line_init"], ["s", "d", "y", "o", "t", "p", "q", "ch", "sh"], "line-init")
    print("\n    top-line (non-initial) words with p/f")
    out["top_mid"] = strip_test(pos["top_line_mid"], ["p", "f", "t", "k", "op", "of", "qop"], "top-mid")

    # replacement of p/f by t/k in top-line words
    def repl_test(words, a, b):
        ws = [w for w in words if a in w]
        return len(ws), float(np.mean([attested(w.replace(a, b, 1)) for w in ws])) if ws else float("nan"), \
            float(np.mean([attested(w) for w in ws])) if ws else float("nan")
    print("\n    replace p->t / p->k / f->k / f->t in ALL first-line words containing p/f")
    first_line = pos["par_init"] + pos["top_line_mid"]
    for a, b in (("p", "t"), ("p", "k"), ("f", "k"), ("f", "t"), ("p", ""), ("f", "")):
        n, r, w = repl_test(first_line, a, b)
        print(f"      {a}->{b or 'del'}: n={n} as-is attested={w:.2f} after replacement={r:.2f}")
        out[f"repl_{a}_{b or 'del'}"] = dict(n=n, asis=w, replaced=r)

    print("\n(c) line-final m/g words: which ending does the stem take in interior text?")
    for end in ("m", "g"):
        ws = [w for w in pos["line_final"] if w.endswith(end) and len(w) > 2]
        cnt = Counter()
        for w in ws:
            stem = w[:-1]
            for alt in ("l", "r", "n", "in", "iin", "y", "s", "d", ""):
                if attested(stem + alt, 2):
                    cnt[alt or "(none)"] += interior[stem + alt]
        tot = sum(cnt.values())
        print(f"  final '{end}': n={len(ws)}  interior frequency mass of stem+X: " +
              " ".join(f"{a}:{c/tot:.2f}" for a, c in cnt.most_common()))
        # compare with the general distribution of what follows 'a' / 'o' at word end in interior text
    fin = Counter(w[-1] for w in pos["line_final"])
    intr = Counter(w[-1] for w in pos["interior"])
    nf, ni = sum(fin.values()), sum(intr.values())
    print("  final-glyph shares line-final vs interior: " + " ".join(
        f"{g}:{fin[g]/nf:.3f}/{intr[g]/ni:.3f}" for g in "ynlrmsdog"))
    # does 'm' replace r/l specifically after a?   a+{m,r,l,iin} share
    for lab, ws in (("line-final", pos["line_final"]), ("interior", pos["interior"])):
        c = Counter()
        for w in ws:
            for e in ("am", "ar", "al", "aiin", "ain", "om", "or", "ol"):
                if w.endswith(e):
                    c[e] += 1
                    break
        t = sum(c.values())
        print(f"  {lab:10s} a/o-endings: " + " ".join(f"{e}:{c[e]/t:.3f}" for e in ("am", "ar", "al", "aiin", "ain", "om", "or", "ol")))

    print("\n(d) positional gradients inside lines (lines with >= 8 words; first & last word excluded)")
    feats = {
        "q-initial": lambda w: w[0] == "q", "ch/sh-initial": lambda w: w[:2] in ("ch", "sh"),
        "o-initial": lambda w: w[0] == "o", "d-initial": lambda w: w[0] == "d", "a-initial": lambda w: w[0] == "a",
        "l-initial": lambda w: w[0] == "l", "k/t-initial": lambda w: w[0] in "kt", "y-final": lambda w: w[-1] == "y",
        "n-final": lambda w: w[-1] == "n", "r/l-final": lambda w: w[-1] in "rl", "len": len,
        "has p/f": lambda w: "p" in w or "f" in w,
    }
    bins = 6
    prof = {f: [[] for _ in range(bins)] for f in feats}
    for head, lines in paras:
        for li, ln in enumerate(lines):
            if len(ln) < 8 or li == 0:
                continue
            inner = ln[1:-1]
            for i, w in enumerate(inner):
                b = min(bins - 1, int(bins * i / len(inner)))
                for f, fn in feats.items():
                    prof[f][b].append(float(fn(w)))
    for f in feats:
        m = [np.mean(x) for x in prof[f]]
        se = [np.std(x) / np.sqrt(len(x)) for x in prof[f]]
        z = (m[-1] - m[0]) / np.hypot(se[0], se[-1])
        out["grad_" + f] = dict(mean=m, z_first_last=float(z))
        print(f"  {f:14s} " + " ".join(f"{x:6.3f}" for x in m) + f"   z(last-first)={z:+.1f}")

    print("\n(e) share of words containing p or f by line index within paragraph")
    byline = defaultdict(list)
    for head, lines in paras:
        for li, ln in enumerate(lines):
            for wi, w in enumerate(ln):
                if wi == 0:
                    continue
                byline[min(li, 5)].append(("p" in w) or ("f" in w))
    print("  line 1..6+: " + " ".join(f"{np.mean(byline[i]):.3f}" for i in range(6)))
    (v.OUT / "a12_layout_layer.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    sys.exit(main())
