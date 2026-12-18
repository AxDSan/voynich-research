"""A10 - is word similarity sequential (language-like) or two-dimensional (copying from the
line above)?

For every pair of words in the same paragraph at line offset dl = 0,1,2,3 and horizontal offset
dp (difference of word index counted from the line start; also from the line end), compute
   P(identical)  and  P(edit distance == 1)  and mean normalised similarity
A language or a sequential cipher has no notion of 'directly above': similarity can depend on
the distance in reading order, but the curve over dp at dl=1 must be smooth/flat around dp=0.
A scribe composing new words by modifying words he sees in the previous line produces a peak at
dl=1, dp=0 (and a weaker one at dl=2).

Controls: (a) natural-language and synthetic texts poured into the same line template,
(b) Voynich with the words of every line cyclically rotated by a random amount (keeps the
sequence up to rotation, breaks vertical alignment).
"""
import json
import random
import sys
from collections import defaultdict

import numpy as np

import voynich as v
from a01_basic_stats import lev1

random.seed(8)
DP = range(-6, 7)


def para_lines(loci, pred=lambda l: True):
    out = []
    for para in v.paragraphs(loci):
        if not pred(para[0]):
            continue
        lines = [[w for w in l.words if v.is_clean(w)] for l in para if l.ltype in ("P0", "P1")]
        lines = [ln for ln in lines if len(ln) >= 4]
        if len(lines) >= 2:
            out.append(lines)
    return out


def profile(paras, anchor="start"):
    """counts[dl][dp] = [n_pairs, n_identical, n_edit1]"""
    cnt = {dl: {dp: [0, 0, 0] for dp in DP} for dl in (1, 2, 3)}
    for lines in paras:
        for i, cur in enumerate(lines):
            for dl in (1, 2, 3):
                if i - dl < 0:
                    continue
                prev = lines[i - dl]
                for a, w in enumerate(cur):
                    for dp in DP:
                        if anchor == "start":
                            b = a + dp
                        else:  # align from the right edge
                            b = len(prev) - (len(cur) - a) + dp
                        if 0 <= b < len(prev):
                            c = cnt[dl][dp]
                            c[0] += 1
                            x = prev[b]
                            if x == w:
                                c[1] += 1
                            elif lev1(x, w):
                                c[2] += 1
    return cnt


def horizontal(paras, maxlag=12):
    """same-line similarity by lag (sequential neighbourhood)."""
    cnt = {k: [0, 0, 0] for k in range(1, maxlag + 1)}
    for lines in paras:
        for ln in lines:
            for i, w in enumerate(ln):
                for k in range(1, maxlag + 1):
                    if i - k >= 0:
                        c = cnt[k]
                        c[0] += 1
                        x = ln[i - k]
                        if x == w:
                            c[1] += 1
                        elif lev1(x, w):
                            c[2] += 1
    return cnt


def show(name, paras, out):
    cnt = profile(paras)
    hor = horizontal(paras)
    res = {"vertical": {}, "horizontal": {}}
    print(f"\n== {name}: paragraphs={len(paras)} lines={sum(len(p) for p in paras)}")
    for dl in (1, 2, 3):
        ident = [cnt[dl][dp][1] / max(1, cnt[dl][dp][0]) for dp in DP]
        near = [cnt[dl][dp][2] / max(1, cnt[dl][dp][0]) for dp in DP]
        res["vertical"][dl] = dict(identical=ident, edit1=near, n=[cnt[dl][dp][0] for dp in DP])
        print(f"  dl={dl} identical% " + " ".join(f"{100*x:5.2f}" for x in ident))
        print(f"  dl={dl} edit-1 %   " + " ".join(f"{100*x:5.2f}" for x in near))
    print("        dp:        " + " ".join(f"{dp:5d}" for dp in DP))
    ih = [hor[k][1] / max(1, hor[k][0]) for k in hor]
    nh = [hor[k][2] / max(1, hor[k][0]) for k in hor]
    res["horizontal"] = dict(identical=ih, edit1=nh)
    print("  same line, lag 1..12 identical% " + " ".join(f"{100*x:5.2f}" for x in ih))
    print("  same line, lag 1..12 edit-1 %   " + " ".join(f"{100*x:5.2f}" for x in nh))
    # peak statistic: (dl=1, dp=0) vs mean of |dp|>=3 at dl=1, for identical+edit1
    def tot(dl, dp):
        c = cnt[dl][dp]
        return (c[1] + c[2]) / max(1, c[0])
    base = np.mean([tot(1, dp) for dp in DP if abs(dp) >= 3])
    res["peak_ratio_dl1"] = tot(1, 0) / base
    res["peak_ratio_dl2"] = tot(2, 0) / np.mean([tot(2, dp) for dp in DP if abs(dp) >= 3])
    print(f"  vertical peak ratio (dp=0 vs |dp|>=3): dl=1 {res['peak_ratio_dl1']:.3f}  dl=2 {res['peak_ratio_dl2']:.3f}")
    out[name] = res


def rotate(paras):
    out = []
    for lines in paras:
        new = []
        for ln in lines:
            k = random.randrange(len(ln))
            new.append(ln[k:] + ln[:k])
        out.append(new)
    return out


def pour(words, template):
    it = iter(words)
    out = []
    try:
        for lines in template:
            out.append([[next(it) for _ in ln] for ln in lines])
    except StopIteration:
        pass
    return out


def main():
    loci = v.paragraph_loci(v.load())
    out = {}
    tmpl = para_lines(loci)
    show("VMS-all", tmpl, out)
    show("VMS-A", para_lines(loci, lambda l: l.lang == "A"), out)
    show("VMS-B", para_lines(loci, lambda l: l.lang == "B"), out)
    show("VMS-B-bio", para_lines(loci, lambda l: l.section == "bio"), out)
    show("VMS-B-stars", para_lines(loci, lambda l: l.section == "stars"), out)
    show("VMS-all rotated lines (control)", rotate(tmpl), out)
    # right-edge alignment
    cnt = profile(tmpl, anchor="end")
    print("\n== VMS-all aligned from the line END")
    for dl in (1, 2):
        print(f"  dl={dl} ident+edit1% " + " ".join(f"{100*(cnt[dl][dp][1]+cnt[dl][dp][2])/max(1,cnt[dl][dp][0]):5.2f}" for dp in DP))
    for name, ws in v.reference_corpora(min_words=30000):
        if name == "SYN-selfcitation_timm":
            # keep the generator's own line structure: paragraphs = 29-line pages
            lines = [ln.split() for ln in (v.ROOT / "data/synthetic/selfcitation_timm.txt").read_text().splitlines() if ln.strip()]
            paras = [[l for l in lines[i:i + 29] if len(l) >= 4] for i in range(0, len(lines), 29)]
            show(name + " (own lines)", paras, out)
        show(name, pour(ws, tmpl), out)
    (v.OUT / "a10_vertical_copy.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
