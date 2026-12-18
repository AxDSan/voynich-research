"""A10b - vertical-copy test with a position-matched baseline.

ratio(dl, dp) = P(similar | line i vs line i-dl, word offsets dp)
              / P(similar | line i vs a random line of ANOTHER page in the same section, same offsets)
The denominator contains every position-in-line effect and section vocabulary, but no local
(page/paragraph) or vertical component.  A flat ratio > 1 = 'page-level' similarity (topic or
drift); a peak at dp=0 on top of it = geometric (vertical) copying.
"""
import json, random, sys
from collections import defaultdict
import numpy as np
import voynich as v
from a01_basic_stats import lev1

random.seed(9)
DP = list(range(-8, 9))

def sim(a, b):
    return a == b or lev1(a, b)

def collect(loci):
    """page -> list of paragraphs -> list of lines"""
    pages = defaultdict(list)
    sec = {}
    for para in v.paragraphs(loci):
        lines = [[w for w in l.words if v.is_clean(w)] for l in para if l.ltype in ("P0", "P1")]
        lines = [ln for ln in lines if len(ln) >= 4]
        if lines:
            pages[para[0].page].append(lines)
            sec[para[0].page] = (para[0].section, para[0].lang)
    return pages, sec

def run(pages, sec, nrep=6):
    by_sec = defaultdict(list)
    for pg, paras in pages.items():
        for lines in paras:
            for ln in lines:
                by_sec[sec[pg]].append((pg, ln))
    real = {dl: {dp: [0, 0] for dp in DP} for dl in (1, 2, 3, 4)}
    base = {dp: [0, 0] for dp in DP}
    samepage = {dp: [0, 0] for dp in DP}
    for pg, paras in pages.items():
        allpl = [ln for lines in paras for ln in lines]
        for pi, lines in enumerate(paras):
            for i, cur in enumerate(lines):
                for dl in (1, 2, 3, 4):
                    if i - dl < 0: continue
                    prev = lines[i - dl]
                    for a, w in enumerate(cur):
                        for dp in DP:
                            b = a + dp
                            if 0 <= b < len(prev):
                                c = real[dl][dp]; c[0] += 1; c[1] += sim(w, prev[b])
                # baseline: other page, same section
                pool = by_sec[sec[pg]]
                for _ in range(nrep):
                    opg, other = random.choice(pool)
                    if opg == pg: continue
                    for a, w in enumerate(cur):
                        for dp in DP:
                            b = a + dp
                            if 0 <= b < len(other):
                                c = base[dp]; c[0] += 1; c[1] += sim(w, other[b])
                # same page, different paragraph (page-level similarity without adjacency)
                others = [ln for pj, ls in enumerate(paras) if pj != pi for ln in ls]
                for _ in range(min(nrep, len(others))):
                    other = random.choice(others)
                    for a, w in enumerate(cur):
                        for dp in DP:
                            b = a + dp
                            if 0 <= b < len(other):
                                c = samepage[dp]; c[0] += 1; c[1] += sim(w, other[b])
    return real, base, samepage

def report(name, pages, sec, out):
    real, base, samepage = run(pages, sec)
    r = lambda c: c[1] / max(1, c[0])
    print(f"\n== {name}")
    print("   dp:                 " + " ".join(f"{dp:5d}" for dp in DP))
    print("   baseline % (other page) " + " ".join(f"{100*r(base[dp]):5.2f}" for dp in DP))
    res = {}
    for label, tab in [("same page, other paragraph", samepage)] + [(f"dl={dl}", real[dl]) for dl in (1, 2, 3, 4)]:
        ratios = [r(tab[dp]) / max(1e-9, r(base[dp])) for dp in DP]
        res[label] = ratios
        print(f"   ratio {label:27s}" + " ".join(f"{x:5.2f}" for x in ratios))
    out[name] = res

def main():
    loci = v.paragraph_loci(v.load())
    pages, sec = collect(loci)
    out = {}
    report("VMS-all", pages, sec, out)
    for nm, pred in (("VMS-A", lambda s: s[1] == "A"), ("VMS-B", lambda s: s[1] == "B"),
                     ("VMS-bio", lambda s: s[0] == "bio"), ("VMS-stars", lambda s: s[0] == "stars"),
                     ("VMS-herbal-A", lambda s: s == ("herbal", "A"))):
        sub = {p: x for p, x in pages.items() if pred(sec[p])}
        report(nm, sub, sec, out)
    # self-citation with its own geometry (29-line pages, no paragraph info -> one paragraph per page)
    lines = [ln.split() for ln in (v.ROOT / "data/synthetic/selfcitation_timm.txt").read_text().splitlines() if ln.strip()]
    sp = {f"p{i//29}": [[l for l in lines[i:i+29] if len(l) >= 4]] for i in range(0, len(lines), 29)}
    report("SYN-selfcitation (own lines)", sp, {p: ("x", "x") for p in sp}, out)
    # natural language poured into the Voynich geometry
    for name, ws in v.reference_corpora(min_words=30000, synthetic=False):
        it = iter(ws); np_ = {}
        try:
            for pg, paras in pages.items():
                np_[pg] = [[[next(it) for _ in ln] for ln in lines] for lines in paras]
        except StopIteration:
            pass
        report(name, np_, sec, out)
    (v.OUT / "a10b_vertical_control.json").write_text(json.dumps(out, indent=1))

if __name__ == "__main__":
    sys.exit(main())
