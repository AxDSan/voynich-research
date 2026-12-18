"""A09 - word-order information measured with a character-level language model.

A word-identity bigram model cannot generalise over word *shapes*; if adjacent words depend on
each other through their affixes (sandhi, agreement, or a verbose cipher in which word halves
encode plaintext letters) the information is visible only to a model that reads glyphs across
the space.  We therefore train an interpolated Witten-Bell character n-gram model (order N,
spaces included, one sequence per line/paragraph) and evaluate held-out bits per WORD on

   real order   vs   the same test lines with words shuffled (within line / page / corpus).

order information  I_N = H(shuffled within line) - H(real)      [bits per word]

Because the training data for the shuffled condition is shuffled the same way, the model is
never penalised for a train/test mismatch.
"""
import json
import math
import random
import sys
from collections import defaultdict

import voynich as v
from a05_word_order import text_pages, voynich_pages

random.seed(4)
ORDER = 9


class WBModel:
    """Interpolated Witten-Bell n-gram over characters."""

    def __init__(self, order: int):
        self.order = order
        self.cnt = [defaultdict(dict) for _ in range(order + 1)]  # cnt[k][ctx][ch]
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


def shuffled(seqs, level, pages=None):
    if level == "line":
        out = []
        for s in seqs:
            s = s[:]
            random.shuffle(s)
            out.append(s)
        return out
    pool = [w for s in seqs for w in s]
    random.shuffle(pool)
    it = iter(pool)
    return [[next(it) for _ in s] for s in seqs]


def cv_bits(seqs: list[list[str]], order=ORDER, folds=5):
    """bits per word, held-out."""
    idx = list(range(len(seqs)))
    random.Random(1).shuffle(idx)
    bits = n = 0
    for f in range(folds):
        m = WBModel(order)
        m.train(" ".join(seqs[i]) for i in idx if i % folds != f)
        for i in idx:
            if i % folds == f:
                bits += m.bits(" ".join(seqs[i]))
                n += len(seqs[i])
    return bits / n


def analyse(name, seqs, out):
    seqs = [s for s in seqs if len(s) >= 2]
    res = {"n": sum(len(s) for s in seqs)}
    res["H_real"] = cv_bits(seqs)
    res["H_line_shuf"] = sum(cv_bits(shuffled(seqs, "line")) for _ in range(2)) / 2
    res["H_global_shuf"] = cv_bits(shuffled(seqs, "global"))
    # word-internal only model: order information is exactly zero by construction
    res["I_order"] = res["H_line_shuf"] - res["H_real"]
    res["I_topic"] = res["H_global_shuf"] - res["H_line_shuf"]
    out[name] = res
    print(f"{name:32s} n={res['n']:6d} H_real={res['H_real']:7.3f} H_lineShuf={res['H_line_shuf']:7.3f} "
          f"H_globShuf={res['H_global_shuf']:7.3f}  I_order={res['I_order']:6.3f} bits/word  I_topic={res['I_topic']:6.3f}",
          flush=True)


def voynich_lines(loci, pred, scheme="eva"):
    return [[v.recode(w, scheme) for w in l.words if v.is_clean(w)] for l in loci
            if l.ltype in ("P0", "P1") and pred(l)]


def rewrap_lines(words, template):
    it = iter(words)
    out = []
    try:
        for s in template:
            out.append([next(it) for _ in s])
    except StopIteration:
        pass
    return out


def main():
    loci = v.paragraph_loci(v.load())
    out = {}
    tmpl = voynich_lines(loci, lambda l: True)
    analyse("VMS-all-eva", tmpl, out)
    analyse("VMS-all-cuva", voynich_lines(loci, lambda l: True, "cuva"), out)
    analyse("VMS-A", voynich_lines(loci, lambda l: l.lang == "A"), out)
    analyse("VMS-B", voynich_lines(loci, lambda l: l.lang == "B"), out)
    analyse("VMS-B-bio", voynich_lines(loci, lambda l: l.section == "bio"), out)
    analyse("VMS-B-stars", voynich_lines(loci, lambda l: l.section == "stars" and l.lang == "B"), out)
    for name, ws in v.reference_corpora(min_words=30000):
        analyse(name, rewrap_lines(ws, tmpl), out)
    (v.OUT / "a09_charlm_order.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
