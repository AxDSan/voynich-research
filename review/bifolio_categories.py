import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Independent recount of a06 pair categories from ZL3b page headers.
Mirrors a06: pages with >=80 clean words; pairs in same section and same lang (None==None allowed as in a06);
precedence other-quire > same-folio > same-bifolio > same-quire.
"""
import re
from collections import Counter, defaultdict
from pathlib import Path

P = Path(_ROOT + "/data/translit/ZL3b-n.txt")
HDR = re.compile(r"^<(f\w+)>\s*(?:<!(.*?)>)?")
LOC = re.compile(r"^<(f\w+)\.(\d+),(.)(\w\w)(?:;(\w))?>\s*(.*)$")
VAR = re.compile(r"\$(\w)=(\S)")
TAG = re.compile(r"<@(\w)=(\S)>")
FOL = re.compile(r"f(\d+|Ros)")


def clean_text(s):
    s = s.replace("<->", ".|").replace("<~>", ".|")
    s = re.sub(r"<%>|<\$>", "", s)
    s = re.sub(r"<![^>]*>", "", s)
    s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", s)
    s = re.sub(r"\{([^}]*)\}", r"\1", s)
    s = re.sub(r"@\d+;", "*", s)
    s = s.replace("'", "").replace(",", ".")
    return s.lower()


def section_of(page, illus):
    if illus == "H":
        return "herbal"
    if illus == "P":
        return "pharma"
    if illus == "B":
        return "bio"
    if illus == "Z":
        return "zodiac"
    if illus in ("A", "C"):
        return "astro-cosmo"
    if illus == "S":
        return "stars"
    m = FOL.match(page)
    if m and m.group(1) != "Ros" and int(m.group(1)) >= 103:
        return "stars"
    return "text"


pages = {}
for ln in P.read_text(encoding="latin-1").splitlines():
    if ln.startswith("#"):
        continue
    m = HDR.match(ln)
    if m:
        pages.setdefault(m.group(1), {"hdr": dict(VAR.findall(m.group(2) or "")), "loci": []})
        continue
    m = LOC.match(ln)
    if m:
        pg = m.group(1)
        hv = pages[pg]["hdr"]
        tags = dict(TAG.findall(m.group(6)))
        pages[pg]["loci"].append({
            "lang": tags.get("L", hv.get("L", "?")),
            "illus": tags.get("I", hv.get("I", "?")),
            "quire": hv.get("Q", "?"),
            "bif": hv.get("B", "?"),
            "text": clean_text(m.group(6)),
        })

rec = {}
for pg, d in pages.items():
    if not d["loci"]:
        continue
    words, lang, sec, q, b = [], None, None, None, None
    for l in d["loci"]:
        words.extend(w for w in l["text"].split() if w != ".")
        if l["lang"] != "?":
            lang = l["lang"]
        sec = section_of(pg, l["illus"])
        q, b = l["quire"], l["bif"]
    m = FOL.match(pg)
    rec[pg] = {"words": words, "lang": lang, "sec": sec, "quire": q, "bif": b,
               "folio": m.group(1) if m else None, "F": d["hdr"].get("F", "?"), "hdr": d["hdr"]}

if __name__ == "__main__":
    print("pages with loci:", len(rec), "loci:", sum(len(d["loci"]) for d in pages.values()))
    print("pages with inconsistent Q/B across loci:", [pg for pg, d in pages.items() if any(l["quire"] != d["hdr"].get("Q", "?") or l["bif"] != d["hdr"].get("B", "?") for l in d["loci"])])
    print("missing Q/B/F in header:", [pg for pg, r in rec.items() if "Q" not in r["hdr"] or "B" not in r["hdr"] or "F" not in r["hdr"]])
    qb_f = defaultdict(set)
    f_qb = defaultdict(set)
    nf = defaultdict(set)
    for pg, r in rec.items():
        qb_f[(r["quire"], r["bif"])].add(r["F"])
        f_qb[(r["quire"], r["F"])].add(r["bif"])
        if r["folio"]:
            nf[(r["quire"], r["folio"])].add(r["F"])
    print("(Q,B)->F letters:")
    for k in sorted(qb_f):
        print(" ", k, sorted(qb_f[k]))
    print("(Q,F) with >1 B:", {k: v for k, v in f_qb.items() if len(v) > 1})
    print("name-folio groups with >1 F:", {k: v for k, v in nf.items() if len(v) > 1})
    print("lang None pages:", sorted(pg for pg, r in rec.items() if r["lang"] is None))
    print("sections of lang None:", Counter(r["sec"] for r in rec.values() if r["lang"] is None))
