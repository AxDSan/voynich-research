import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Independent parse of page headers ($Q/$B/$F/$I/$L) and locus counts from ZL3b-n.txt."""
import re
from collections import Counter
from pathlib import Path

P = Path(_ROOT + "/data/translit/ZL3b-n.txt")
HDR = re.compile(r"^<(f\w+)>\s*(?:<!(.*?)>)?")
LOC = re.compile(r"^<(f\w+)\.(\d+),(.)(\w\w)(?:;(\w))?>")
VAR = re.compile(r"\$(\w)=(\S)")

headers = {}
order = []
loc_count = Counter()
lines = P.read_text(encoding="latin-1").splitlines()
for ln in lines:
    m = HDR.match(ln)
    if m:
        cur = m.group(1)
        vars_ = dict(VAR.findall(m.group(2) or ""))
        if cur in headers:
            print("DUPLICATE HEADER", cur)
        headers[cur] = vars_
        order.append(cur)
        continue
    m = LOC.match(ln)
    if m:
        loc_count[m.group(1)] += 1
        if m.group(1) not in headers:
            print("LOCUS WITHOUT HEADER", m.group(1))

print("pages with header:", len(headers), "pages with loci:", len(loc_count))
print("loci total:", sum(loc_count.values()))
print("headers with no loci:", [p for p in headers if p not in loc_count])
print("loci pages without header:", [p for p in loc_count if p not in headers])
keys = Counter(tuple(sorted(d)) for d in headers.values())
print("variable key sets:", keys)
for k in ("Q", "B", "F", "I", "L", "H", "C"):
    print(k, Counter(d.get(k, "<absent>") for d in headers.values()))
print("\npage Q B F loci | I L H C")
for p in order:
    d = headers[p]
    print(f"{p:8s} {d.get('Q','-')} {d.get('B','-')} {d.get('F','-')} {loc_count.get(p,0):3d} | {d.get('I','-')} {d.get('L','-')} {d.get('H','-')} {d.get('C','-')}")
