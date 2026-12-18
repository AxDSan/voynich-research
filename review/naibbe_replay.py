import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Seeded token-for-token replay: analysis/naibbe_tools.py vs external/naibbe/naibbe_v2.py.

Both implementations draw from two RNG streams with identical seeds:
  A -> deck shuffles, B -> respacing draws (random()).
Reference: global random.random <- B.random, random.shuffle <- A.shuffle.
naibbe_tools: self.rng <- Proxy(A, B); shuffle reversed so pop() yields the same card order as the
reference's deck[index]. The naibbe_tools deck is reset per line to match the reference's per-line deck.
A second pass runs naibbe_tools WITHOUT per-line reset (its real behaviour) to quantify the divergence.
"""
import io
import os
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(_ROOT + "")
sys.path.insert(0, str(ROOT / "analysis"))
import naibbe_tools as nt  # noqa: E402

os.chdir(ROOT / "external/naibbe")
sys.path.insert(0, str(ROOT / "external/naibbe"))
import naibbe_v2 as ref  # noqa: E402

EX = ROOT / "external/naibbe/input/examples"


class Proxy:
    def __init__(self, A, B):
        self.A, self.B = A, B

    def random(self):
        return self.B.random()

    def shuffle(self, x):
        self.A.shuffle(x)
        x.reverse()


class Counting(nt.Naibbe):
    ncards = 0

    def _card(self):
        self.ncards += 1
        return super()._card()


def glyph_map_for(relabel_seed):
    """code 'role_table_letter' -> glyph, plus unigram glyph set and bigram catalog (reference's own builders)."""
    if relabel_seed is None:
        gm = dict(ref.placeholder_to_glyph)
    else:
        gm = {}
        for (role, table), col in nt.load_tables(relabel_seed).items():
            for L, g in col.items():
                gm[f"{role}_{table}_{L}"] = g
    uni = set()
    for t in ref.TABLES:
        for L in ref.ALPHABET:
            code = ref.naibbe_tables[t][("unigram", L)]
            uni.add(gm.get(code, code))
    cat = ref.build_bigram_catalog(ref.ALPHABET, ref.TABLES, gm)
    return gm, uni, cat


def independent_catalog(relabel_seed):
    """Own catalog from the CSV (no naibbe_tools / reference code): glyph string -> set of (t1,L1,t2,L2)."""
    import csv
    tabs = {}
    with open(ROOT / "external/naibbe/references/naibbe_tables.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            role, t, L = r["code"].split("_")
            tabs.setdefault((role, t), {})[L] = r["glyphs"]
    if relabel_seed is not None:
        tabs = {k: dict(v) for k, v in nt.load_tables(relabel_seed).items()}
    uni = {g for (role, _), col in tabs.items() if role == "unigram" for g in col.values()}
    cat = {}
    for t1 in nt.TABLES:
        for L1, p in tabs[("prefix", t1)].items():
            for t2 in nt.TABLES:
                for L2, s in tabs[("suffix", t2)].items():
                    cat.setdefault(p + s, set()).add((t1, L1, t2, L2))
    return uni, cat


def run_ref(lines, relabel_seed, A_seed, B_seed):
    gm, uni, cat = glyph_map_for(relabel_seed)
    saved = (ref.unigram_glyphs, ref.bigram_catalog, random.random, random.shuffle)
    ref.unigram_glyphs, ref.bigram_catalog = uni, cat
    A, B = random.Random(A_seed), random.Random(B_seed)
    random.random, random.shuffle = B.random, A.shuffle
    out = []
    r0 = ref.ambiguity_retries
    try:
        for ln in lines:
            cl = ref.clean_line(ln)
            if not cl:
                out.append(None)
                continue
            buf = io.StringIO()
            toks = ref.encrypt_naibbe(cl, ref.naibbe_tables, gm, use_78=True, pre_plaintext_file=buf)
            out.append((toks, buf.getvalue().strip()))
    finally:
        ref.unigram_glyphs, ref.bigram_catalog, random.random, random.shuffle = saved
    return out, ref.ambiguity_retries - r0


def run_nt(lines, relabel_seed, A_seed, B_seed, reset):
    nb = Counting(seed=0, relabel_seed=relabel_seed)
    nb.rng = Proxy(random.Random(A_seed), random.Random(B_seed))
    out = []
    for ln in lines:
        if not nt.clean(ln):
            out.append(None)
            continue
        if reset:
            nb.deck = []
        enc = nb.encrypt_line(ln)
        out.append(([w for w, _, _ in enc], " ".join(c for _, c, _ in enc)))
    U = G = 0
    for rec in out:
        if rec is None:
            continue
        for c in rec[1].split(" "):
            if len(c) == 1:
                U += 1
            else:
                G += 1
    retries = (nb.ncards - U) // 2 - G
    return out, retries, U, G


def check_unambiguity(out, relabel_seed):
    uni, cat = independent_catalog(relabel_seed)
    bad = total = 0
    for rec in out:
        if rec is None:
            continue
        for w, chunk in zip(rec[0], rec[1].split(" ")):
            if len(chunk) == 2:
                total += 1
                if w in uni or len(cat.get(w, ())) != 1:
                    bad += 1
    return total, bad


def compare(name, a, b):
    mism_lines = 0
    first = None
    tokens = 0
    for i, (x, y) in enumerate(zip(a, b)):
        if x is None and y is None:
            continue
        if x is None or y is None or x[0] != y[0] or x[1] != y[1]:
            mism_lines += 1
            if first is None:
                first = i
        else:
            tokens += len(x[0])
    nonempty = sum(1 for x in a if x is not None)
    print(f"  {name}: nonempty_lines={nonempty} mismatched_lines={mism_lines} "
          f"matched_tokens={tokens} first_mismatch_line={first}")
    return mism_lines


def main():
    nathist = (EX / "nathist_book16.txt").read_text(encoding="utf-8").split("\n")
    italian = (EX / "divina_commedia.txt").read_text(encoding="utf-8").split("\n")[:6000]
    seeds = [(1, 2), (3, 4), (5, 6)]
    for corpus_name, lines in (("nathist_book16 (all)", nathist), ("divina_commedia (first 6000)", italian)):
        for relabel in (None, 11):
            print(f"== {corpus_name} relabel={relabel}")
            for A, B in seeds:
                r_out, r_ret = run_ref(lines, relabel, A, B)
                n_out, n_ret, U, G = run_nt(lines, relabel, A, B, reset=True)
                mism = compare(f"seeds A={A} B={B} reset=True", r_out, n_out)
                tot, bad = check_unambiguity(r_out, relabel)
                print(f"    retries ref={r_ret} nt={n_ret} | unigrams={U} bigrams={G} unigram_frac={U/(U+G):.4f} "
                      f"| ref bigram ambiguity violations={bad}/{tot}")
            # real naibbe_tools behaviour: deck persists across lines
            r_out, _ = run_ref(lines, relabel, 1, 2)
            n_out, n_ret, U, G = run_nt(lines, relabel, 1, 2, reset=False)
            compare("seeds A=1 B=2 reset=False (naibbe_tools real)", r_out, n_out)
    print("done")


if __name__ == "__main__":
    main()
