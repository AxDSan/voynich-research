"""Corpus sanity overview: counts per transliteration, section, language, hand; char inventory."""
from collections import Counter, defaultdict

import voynich as v

for name in ["ZL3b-n.txt", "IT2a-n.txt", "RF1b-er.txt", "VT0e-n.txt"]:
    loci = v.load(name)
    P = v.paragraph_loci(loci)
    L = v.label_loci(loci)
    allw = [w for l in loci for w in l.words]
    print(f"== {name}: loci={len(loci)} P-loci={len(P)} label-loci={len(L)} "
          f"words={len(allw)} types={len(set(allw))} pages={len({l.page for l in loci})}")
    chars = Counter("".join(allw))
    print("   chars:", " ".join(f"{c}:{n}" for c, n in chars.most_common()))

loci = v.load()
print("\nlocus types:", Counter(l.ltype for l in loci).most_common())
by = defaultdict(lambda: [0, 0, set()])
for l in loci:
    k = (l.section, l.lang, l.hand)
    by[k][0] += len(l.words)
    by[k][1] += 1
    by[k][2].add(l.page)
print("\nsection lang hand  words loci pages")
for k in sorted(by):
    print(f"{k[0]:12s} {k[1]} {k[2]}  {by[k][0]:6d} {by[k][1]:5d} {len(by[k][2]):4d}")
pages = defaultdict(set)
for l in loci:
    pages[(l.quire, l.illus, l.lang, l.hand)].add(l.page)
print("\nquire illus lang hand -> pages")
for k in sorted(pages):
    print(k, " ".join(sorted(pages[k], key=lambda p: (v.folio_number(p), p))))
unc = sum(l.raw.count(",") for l in loci)
dots = sum(l.raw.count(".") for l in loci)
print(f"\nuncertain spaces (commas) {unc} vs certain {dots}")
print("paragraphs:", len(v.paragraphs(loci)))
