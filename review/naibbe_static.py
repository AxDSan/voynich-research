import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Static equivalence checks: analysis/naibbe_tools.py vs external/naibbe/naibbe_v2.py.

Read-only. Reference is imported with cwd=external/naibbe (it reads its CSV relatively at import).
Bytecode writing disabled.
"""
import csv
import os
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(_ROOT + "")
sys.path.insert(0, str(ROOT / "analysis"))
import naibbe_tools as nt  # noqa: E402

os.chdir(ROOT / "external/naibbe")
sys.path.insert(0, str(ROOT / "external/naibbe"))
import naibbe_v2 as ref  # noqa: E402

CSV = ROOT / "external/naibbe/references/naibbe_tables.csv"
EX = ROOT / "external/naibbe/input/examples"


def read_csv_independent():
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            role, tab, let = r["code"].split("_")
            out.setdefault((role, tab), {})[let] = r["glyphs"]
    return out


def catalog_stats(tabs):
    uni = {g for (role, _), col in tabs.items() if role == "unigram" for g in col.values()}
    cat = defaultdict(set)
    for t1 in nt.TABLES:
        for L1, p in tabs[("prefix", t1)].items():
            for t2 in nt.TABLES:
                for L2, s in tabs[("suffix", t2)].items():
                    cat[p + s].add((t1, L1, t2, L2))
    return dict(
        unigram_glyphs=len(uni),
        distinct_strings=len(cat),
        ambiguous_strings=sum(1 for v in cat.values() if len(v) > 1),
        combos_in_ambiguous_strings=sum(len(v) for v in cat.values() if len(v) > 1),
        combos_equal_unigram=sum(len(v) for k, v in cat.items() if k in uni),
        combos_rejected_total=sum(len(v) for k, v in cat.items() if k in uni or len(v) > 1),
    )


def main():
    print("== 1. deck weights")
    print("nt.WEIGHTS", dict(nt.WEIGHTS), "sum", sum(nt.WEIGHTS.values()))
    print("ref.CARD_WEIGHTS[True]", ref.CARD_WEIGHTS[True], "sum", sum(ref.CARD_WEIGHTS[True].values()))
    print("equal:", dict(nt.WEIGHTS) == ref.CARD_WEIGHTS[True], "table order equal:", list(nt.TABLES) == list(ref.TABLES))

    print("== 2. alphabet / table shape")
    tabs = read_csv_independent()
    print("CSV columns:", len(tabs), "sizes:", sorted({len(c) for c in tabs.values()}))
    print("CSV letter set == nt.LETTERS for every column:", all(set(c) == set(nt.LETTERS) for c in tabs.values()), "len(LETTERS)=", len(nt.LETTERS))
    print("ref ALPHABET minus nt.LETTERS:", sorted(set(ref.ALPHABET) - set(nt.LETTERS)))
    print("clean('jkw') =", repr(nt.clean("jkw")))

    print("== 3. glyph tables vs independent CSV vs reference placeholder_to_glyph")
    ntt = nt.load_tables(None)
    mism_nt = sum(1 for (r, t), col in tabs.items() for L, g in col.items() if ntt[(r, t)][L] != g)
    mism_ref = 0
    n_ref = 0
    for (r, t), col in tabs.items():
        for L, g in col.items():
            n_ref += 1
            if ref.placeholder_to_glyph.get(f"{r}_{t}_{L}") != g:
                mism_ref += 1
    print("entries:", sum(len(c) for c in tabs.values()), "nt mismatches:", mism_nt, "ref mismatches:", mism_ref, "(ref checked", n_ref, ")")

    print("== 4. respacing")
    print("ref.RESPACING/36 =", repr(ref.RESPACING / 36), "nt default =", repr(nt.Naibbe().respacing), "equal:", ref.RESPACING / 36 == nt.Naibbe().respacing)
    print("ref.MAX_BIGRAM_RETRIES", ref.MAX_BIGRAM_RETRIES, "UNAMBIGUOUS", ref.UNAMBIGUOUS)

    print("== 5. cleaning: nt.clean vs ref.clean_line on example corpora")
    for name in ("nathist_book16.txt", "divina_commedia.txt"):
        lines = (EX / name).read_text(encoding="utf-8").split("\n")
        diff = [(ln, nt.clean(ln), ref.clean_line(ln)) for ln in lines if nt.clean(ln) != ref.clean_line(ln)]
        chars = defaultdict(int)
        for ln in lines:
            for c in ln:
                if not c.isascii():
                    chars[c] += 1
        print(name, "lines=", len(lines), "differing_lines=", len(diff), "non-ascii=", dict(chars))
        for ln, a, b in diff[:3]:
            print("   example:", repr(ln[:70]), "| nt:", repr(a[:50]), "| ref:", repr(b[:50]))
    for p in ["ÆGYPTUS", "Œuvre", "ðuð", "þorn", "łódź", "ØrsTED", "æther", "œuvre", "ßa", "WJK"]:
        print(f"   probe {p!r:12} nt={nt.clean(p)!r} ref={ref.clean_line(p)!r}")

    print("== 6. relabelling invariants")
    base = catalog_stats(tabs)
    print("published:", base)
    total = sum(len(c) for c in tabs.values())
    for seed in (1, 11, 21):
        rl = nt.load_tables(seed)
        same_set = all(sorted(rl[k].values()) == sorted(tabs[k].values()) for k in tabs)
        moved = sum(1 for k in tabs for L in tabs[k] if rl[k][L] != tabs[k][L])
        st = catalog_stats({k: rl[k] for k in tabs})
        print(f"seed {seed}: same string set per column={same_set} letters changed={moved}/{total}={moved/total:.3f}")
        print("   stats:", st, "| identical to published:", st == base)
    print("done")


if __name__ == "__main__":
    main()
