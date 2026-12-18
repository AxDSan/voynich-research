import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Witten-Bell (a09) normalisation check + independent cross-entropy re-implementation.

WBModel copied verbatim from analysis/a09_charlm_order.py (importing a09 pulls a05/a01 side effects).
Read-only w.r.t. analysis/ and data/.
"""
import math
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, _ROOT + "/analysis")
import voynich as v  # noqa: E402

ORDER = 9


# ---- verbatim copy of analysis/a09_charlm_order.py:WBModel ----
class WBModel:
    def __init__(self, order: int):
        self.order = order
        self.cnt = [defaultdict(dict) for _ in range(order + 1)]
        self.tot = [defaultdict(int) for _ in range(order + 1)]
        self.alphabet = set()

    def train(self, seqs):
        for s in seqs:
            s = "\x02" + s + "\x03"
            self.alphabet.update(s)
            for i in range(1, len(s)):
                ch = s[i]
                for k in range(0, self.order + 1):
                    if i - k < 0:
                        break
                    ctx = s[i - k:i]
                    d = self.cnt[k][ctx]
                    d[ch] = d.get(ch, 0) + 1
                    self.tot[k][ctx] += 1
        self.V = len(self.alphabet)

    def prob(self, hist: str, ch: str) -> float:
        p = 1.0 / self.V
        for k in range(0, self.order + 1):
            if k > len(hist):
                break
            ctx = hist[len(hist) - k:] if k else ""
            d = self.cnt[k].get(ctx)
            if not d:
                break
            n = self.tot[k][ctx]
            t = len(d)
            p = (d.get(ch, 0) + t * p) / (n + t)
        return p

    def bits(self, s: str) -> float:
        s = "\x02" + s + "\x03"
        return -sum(math.log2(self.prob(s[max(0, i - self.order):i], s[i])) for i in range(1, len(s)))
# ---- end verbatim copy ----


def lines_eva():
    loci = v.paragraph_loci(v.load())
    tmpl = [[v.recode(w, "eva") for w in l.words if v.is_clean(w)] for l in loci if l.ltype in ("P0", "P1")]
    return [s for s in tmpl if len(s) >= 2]


class IndepWB:
    """Independent Witten-Bell: explicit suffix counts, no early break.

    Base mass 1/Vb for every character (including characters unseen in training, as WBModel does);
    bos_mass=False removes the BOS symbol from the base distribution.
    """

    def __init__(self, strings, order, bos_mass=True):
        self.order = order
        self.c = defaultdict(Counter)
        self.alpha = set()
        for s in strings:
            t = "\x02" + s + "\x03"
            self.alpha.update(t)
            for i in range(1, len(t)):
                for k in range(0, order + 1):
                    if i - k < 0:
                        break
                    self.c[t[i - k:i]][t[i]] += 1
        self.Vb = len(self.alpha) if bos_mass else len(self.alpha) - 1
        self.bos_mass = bos_mass

    def p(self, hist, ch):
        base_ok = self.bos_mass or ch != "\x02"
        p = (1.0 / self.Vb) if base_ok else 0.0
        for k in range(0, self.order + 1):
            if k > len(hist):
                break
            cnt = self.c.get(hist[len(hist) - k:] if k else "")
            if not cnt:
                continue
            C = sum(cnt.values())
            T = len(cnt)
            p = (cnt.get(ch, 0) + T * p) / (C + T)
        return p

    def H_words(self, strings):
        """Returns (total bits, number of WORDS). Strings are space-joined words."""
        bits, nw = 0.0, 0
        for s in strings:
            t = "\x02" + s + "\x03"
            for i in range(1, len(t)):
                bits -= math.log2(self.p(t[max(0, i - self.order):i], t[i]))
            nw += len(s.split())
        return bits, nw


def cv_real_indep(seqs, order=ORDER, folds=5, bos_mass=True):
    bits, nw, unseen = 0.0, 0, 0
    for f in range(folds):
        train = [" ".join(seqs[i]) for i in range(len(seqs)) if i % folds != f]
        test = [" ".join(seqs[i]) for i in range(len(seqs)) if i % folds == f]
        m = IndepWB(train, order, bos_mass)
        unseen += sum(1 for s in test for ch in s if ch not in m.alpha)
        b, n = m.H_words(test)
        bits += b
        nw += n
    return bits / nw, unseen


def normalisation_check():
    rng = random.Random(123)
    strings = [" ".join(s) for s in lines_eva()]
    out = {}
    for label, train in (("full", strings), ("fold0-train", [strings[i] for i in range(len(strings)) if i % 5 != 0])):
        m = WBModel(ORDER)
        m.train(train)
        A = sorted(m.alphabet)
        ctxs = []
        for _ in range(400):
            s = "\x02" + rng.choice(strings) + "\x03"
            i = rng.randrange(1, len(s))
            ctxs.append(s[max(0, i - ORDER):i])
        for _ in range(100):
            s = "\x02" + rng.choice(strings) + "\x03"
            i = rng.randrange(1, len(s))
            ctxs.append(s[:i])
        for _ in range(400):
            ctxs.append("".join(rng.choice(A) for _ in range(rng.randrange(0, 13))))
        for _ in range(100):
            ctxs.append("".join(rng.choice(A + ["Q", "7", "\x01", "\x04"]) for _ in range(rng.randrange(0, 12))))
        ctxs.append("")
        worst, worst_ctx, neg, bos = 0.0, None, 0, []
        for h in ctxs:
            tot = 0.0
            for ch in A:
                pr = m.prob(h, ch)
                neg += pr < 0
                tot += pr
            bos.append(m.prob(h, "\x02"))
            if abs(tot - 1.0) > worst:
                worst, worst_ctx = abs(tot - 1.0), h
        out[label] = dict(n_ctx=len(ctxs), alphabet=len(A), max_abs_dev=worst, worst_ctx=worst_ctx,
                          neg=neg, bos_mass_mean=sum(bos) / len(bos), bos_mass_max=max(bos))
    return out


if __name__ == "__main__":
    for k, r in normalisation_check().items():
        print(k, r, flush=True)
    lines = lines_eva()
    print("lines(len>=2)=", len(lines), "words=", sum(len(s) for s in lines), flush=True)
    print("a09 json H_real VMS-all-eva = 15.221448697473697", flush=True)
    h, nun = cv_real_indep(lines, bos_mass=True)
    print(f"independent WB H_real bits/word (BOS in base mass) = {h:.12f} unseen-char test tokens={nun}", flush=True)
    hn, _ = cv_real_indep(lines, bos_mass=False)
    print(f"independent WB H_real bits/word (BOS base mass 0) = {hn:.12f} delta={h - hn:+.6f}", flush=True)
