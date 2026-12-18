import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""edge review: ink-array indexing and token/unit alignment (read-only)."""
import gzip, json
from collections import Counter
BASE = _ROOT + "/external/voynich-spatial/vms-spatial/data/manuscript/"
ink = json.load(gzip.open(BASE + "ink_measures.json.gz"))
u = ink["units"]
ids = ink["token_ids"]
print("n token_ids", len(ids), "unit array lengths", {k: len(v) for k, v in u.items()})
print("line_keys", len(ink["line_keys"]), "lines arrays", {k: len(v) for k, v in ink["lines"].items()})
first, last = u["first"], u["last"]
span = Counter(l - f for f, l in zip(first, last))
print("unit span (last-first) histogram:", span.most_common(10))
# does unit index equal token index? check whether first/last are token indices
max_first = max(first); max_last = max(last)
print("max first/last", max_first, max_last)
idx_match = sum(1 for i, (f, l) in enumerate(zip(first, last)) if f <= i <= l)
print("units where index i lies within [first,last]:", idx_match, "of", len(first))
print("flags distribution:", Counter(f for f in u["flags"]).most_common(12))
print("x0 None count:", sum(1 for x in u["x0"] if x is None))
# token-level view: is first/last a token index? Compare token_ids count to len(first)
print("first values sample (multi-token units):", [(i, first[i], last[i]) for i in range(len(first)) if first[i] != last[i]][:10])
print("first values sample (unit idx where first==i not):", [(i, first[i], last[i]) for i in range(0, 40) if first[i] != i][:10])
