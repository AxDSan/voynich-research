"""A15 - does HUMAN-WRITTEN GIBBERISH show the edge-glyph coupling that no mechanical generator
reproduces?  (Gaskell & Bowern 2022 volunteers: 38 transcribed samples, ~10k words.)

Statistics (identical estimators on every corpus):
  edge MI   : I(last letter of word i ; first letter of word i+1), same line, minus the mean of
              200 within-line shuffles (keeps writer, line composition; destroys adjacency)
  CV diff   : P(next starts with vowel | word ends in consonant) - P(... | ends in vowel)
  near1     : adjacent words within one edit of each other, observed / within-line-shuffled
  rep       : adjacent identical words, observed / shuffled
Voynich is run on matched-size chunks (same line-length template as each gibberish sample is not
possible, so: random contiguous chunks of the same number of lines) to show the estimator's
behaviour at this tiny sample size; natural-language prose likewise.
"""
import json, random, re, sys, unicodedata, zipfile
from collections import Counter
from pathlib import Path
import numpy as np
import voynich as v
from a01_basic_stats import lev1
from a08_boundary import mi_counts

random.seed(21)
VOW = set("aeiouy")

def norm_word(w):
    w = unicodedata.normalize("NFD", w.lower())
    return "".join(c for c in w if c.isalpha() and unicodedata.category(c) != "Mn")

def read_lines(text):
    out = []
    for ln in text.splitlines():
        ws = [norm_word(w) for w in ln.split()]
        ws = [w for w in ws if w]
        if len(ws) >= 3:
            out.append(ws)
    return out

def stats(docs, nshuf=200, vowel=lambda c: c in VOW):
    """docs: list of documents, each a list of lines (lists of words). Pooled, shuffle within line."""
    def measure(dd):
        pairs = Counter(); cv = Counter(); near = rep = n = 0
        for lines in dd:
            for ln in lines:
                for a, b in zip(ln, ln[1:]):
                    pairs[(a[-1], b[0])] += 1
                    cv[(vowel(a[-1]), vowel(b[0]))] += 1
                    rep += a == b
                    near += lev1(a, b)
                    n += 1
        f = lambda x: cv[(x, True)] / max(1, cv[(x, True)] + cv[(x, False)])
        return mi_counts(pairs), f(False) - f(True), near / n, rep / n, n
    m, d, nr, rp, n = measure(docs)
    sh = []
    for _ in range(nshuf):
        dd = [[random.sample(ln, len(ln)) for ln in lines] for lines in docs]
        sh.append(measure(dd)[:4])
    sh = np.array(sh)
    return dict(n_pairs=n, edge_mi=m, edge_mi_shuf=float(sh[:, 0].mean()), edge_mi_excess=m - float(sh[:, 0].mean()),
                edge_mi_z=(m - sh[:, 0].mean()) / sh[:, 0].std(),
                cv_diff=d, cv_diff_shuf=float(sh[:, 1].mean()), cv_z=(d - sh[:, 1].mean()) / sh[:, 1].std(),
                near1_ratio=nr / max(1e-9, sh[:, 2].mean()), near1_z=(nr - sh[:, 2].mean()) / max(1e-9, sh[:, 2].std()),
                rep_ratio=rp / max(1e-9, sh[:, 3].mean()), rep=rp)

def show(name, r):
    print(f"{name:42s} pairs={r['n_pairs']:6d} edgeMI excess={r['edge_mi_excess']:+.4f} (z={r['edge_mi_z']:+5.1f})  "
          f"CVdiff={r['cv_diff']:+.3f} (shuf {r['cv_diff_shuf']:+.3f}, z={r['cv_z']:+5.1f})  near1 x{r['near1_ratio']:.2f} (z={r['near1_z']:+.1f})  "
          f"rep x{r['rep_ratio']:.2f} ({100*r['rep']:.2f}%)", flush=True)

def main():
    out = {}
    gdir = v.ROOT / "data/controls/gibberish_gb2022"
    docs = {p.stem: read_lines(p.read_text(encoding="utf-8")) for p in sorted(gdir.glob("*.txt"))}
    docs = {k: d for k, d in docs.items() if sum(len(l) for l in d) >= 60}
    print(f"gibberish samples: {len(docs)}; words: {sum(len(l) for d in docs.values() for l in d)}; "
          f"lines: {sum(len(d) for d in docs.values())}")
    out["gibberish_pooled"] = stats(list(docs.values()))
    show("HUMAN GIBBERISH (38 writers pooled)", out["gibberish_pooled"])
    # per-writer sign test of the CV alternation and edge MI
    signs_cv = signs_mi = 0; used = 0
    for k, d in docs.items():
        if sum(len(l) - 1 for l in d) < 80: continue
        r = stats([d], nshuf=60)
        used += 1; signs_cv += r["cv_diff"] > r["cv_diff_shuf"]; signs_mi += r["edge_mi_excess"] > 0
    print(f"   per writer (n={used}): CVdiff above own shuffle in {signs_cv}; edge-MI excess > 0 in {signs_mi}")
    out["per_writer"] = dict(n=used, cv_pos=signs_cv, mi_pos=signs_mi)

    # meaningful texts written/collected by the same study (various languages)
    z = zipfile.ZipFile(v.ROOT / "external/gaskell_bowern_2022/data/meaningful.zip")
    mdocs = []
    for nm in z.namelist():
        if nm.endswith(".txt"):
            t = z.read(nm).decode("utf-8", "ignore")
            ws = [norm_word(w) for w in t.split()]
            ws = [w for w in ws if w][:300]
            lines = [ws[i:i + 6] for i in range(0, len(ws), 6)]
            lines = [l for l in lines if len(l) >= 3]
            if len(lines) > 20: mdocs.append(lines)
    if mdocs:
        latin = [d for d in mdocs if all(ord(c) < 0x250 for l in d[:5] for w in l for c in w)]
        out["meaningful_gb"] = stats(latin[:38])
        show(f"G&B meaningful texts ({len(latin[:38])} texts, 300w each)", out["meaningful_gb"])

    # Voynich at matched size: 38 chunks of ~47 lines? gibberish has ~1650 lines of ~5.6 words.
    isv = lambda c: c in "oayeCSEU"
    for lang in "AB":
        loci = [l for l in v.paragraph_loci(v.load()) if l.ltype in ("P0", "P1") and l.lang == lang]
        lines = [[v.recode(w, "cuva") for w in l.words if v.is_clean(w)][:6] for l in loci]
        lines = [l for l in lines if len(l) >= 3]
        chunks = [lines[i:i + 45] for i in range(0, len(lines) - 45, len(lines) // 38)][:38]
        out[f"voynich_{lang}_matched"] = stats(chunks, vowel=isv)
        show(f"Voynich {lang} (38 chunks x 45 lines x <=6 words)", out[f"voynich_{lang}_matched"])
    for name, ws in v.reference_corpora(min_words=30000):
        if name.startswith("SYN-naibbe"):
            vow = isv; ws = [v.recode(w, "cuva") for w in ws]
        elif name.startswith("SYN"):
            vow = isv; ws = [v.recode(w, "cuva") for w in ws]
        else:
            vow = lambda c: unicodedata.normalize("NFD", c)[0] in VOW
        step = len(ws) // 38
        chunks = []
        for i in range(38):
            seg = ws[i * step:i * step + 270]
            chunks.append([seg[j:j + 6] for j in range(0, len(seg), 6)])
        out[name] = stats(chunks, vowel=vow, nshuf=100)
        show(name + " (38 chunks x 270 words)", out[name])
    json.dump(out, open(v.OUT / "a15_gibberish_edge.json", "w"), indent=1, default=float)

if __name__ == "__main__":
    sys.exit(main())
