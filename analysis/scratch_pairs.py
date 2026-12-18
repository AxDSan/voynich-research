import voynich as v
from collections import Counter
loci = v.paragraph_loci(v.load(uncertain_as_space=False))
lines = [[w for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0","P1")]
W = Counter(w for ln in lines for w in ln)
B = Counter((a,b) for ln in lines for a,b in zip(ln, ln[1:]))
N = sum(W.values())
print("tokens", N, "types", len(W))
# most frequent word bigrams and whether the concatenation exists as a word
rows = []
for (a,b),c in B.most_common(400):
    exp = W[a]*W[b]/N
    rows.append((c, a, b, c/exp, W[a+b]))
print("top bigrams: count a b obs/exp count(a+b as one word)")
for c,a,b,r,j in rows[:70]:
    print(f"  {c:4d} {a:10s} {b:10s} x{r:5.1f}  joined={j}")
# how often is a frequent word type decomposable as two frequent words
dec = 0; tot = 0
for w,c in W.items():
    if c < 5 or len(w) < 5: continue
    tot += 1
    if any(W[w[:i]]>=20 and W[w[i:]]>=20 for i in range(1,len(w))):
        dec += 1
print(f"types (freq>=5,len>=5) decomposable into two frequent words: {dec}/{tot}")
# exact repeats
rep = sum(c for (a,b),c in B.items() if a==b)
print("immediate repeats:", rep, "of", sum(B.values()), "pairs; expected", sum((W[w]/N)**2 for w in W)*sum(B.values()))
tri = Counter((a,b,c) for ln in lines for a,b,c in zip(ln, ln[1:], ln[2:]) if a==b==c)
print("triple repeats:", sum(tri.values()), tri.most_common(10))
