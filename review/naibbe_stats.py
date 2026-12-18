import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Distributional checks, independent seeds (no replay coupling).

1. Respacing: long single line (200k letters) -> unigram-token fraction for naibbe_tools and reference.
2. Deck: per-table card shares, per-line alpha-count residual lag-1 correlation, corpus-level alpha share.
   naibbe_tools deck persists across lines (real behaviour); reference resets per line.
   Each implementation: 10 independent seeds over nathist_book16 + first 6000 lines of divina_commedia.
"""
import math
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
TABLES = list(nt.TABLES)
W = dict(nt.WEIGHTS)
N_CARDS = sum(W.values())


class RecNT(nt.Naibbe):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.log = []

    def _card(self):
        t = super()._card()
        self.log.append(t)
        return t


class RecTables:
    def __init__(self, log):
        self.log = log

    def __getitem__(self, t):
        self.log.append(t)
        return ref.naibbe_tables[t]


def respacing_check():
    rng = random.Random(7)
    text = "".join(rng.choice(nt.LETTERS) for _ in range(200_000))
    p = 17 / 36
    nb = nt.Naibbe(seed=3)
    enc = nb.encrypt_line(text)
    U_nt = sum(1 for _, c, _ in enc if len(c) == 1)
    T_nt = len(enc)
    random.seed(3)
    toks = ref.respace_plaintext(text)
    U_ref = sum(1 for t in toks if len(t) == 1)
    T_ref = len(toks)
    se = math.sqrt(p * (1 - p) / T_nt)
    print("== 1. respacing on 200k-letter line")
    print(f"nt : tokens={T_nt} unigram_frac={U_nt / T_nt:.5f} (17/36={p:.5f}, se~{se:.5f}) "
          f"chars_in_unigrams={sum(1 for _, c, _ in enc if len(c) == 1) / len(text):.5f}")
    print(f"ref: tokens={T_ref} unigram_frac={U_ref / T_ref:.5f}")
    print(f"expected chars-in-unigram share p/(2-p)={p / (2 - p):.5f}; observed nt={sum(len(c) for _, c, _ in enc if len(c)==1)/len(text):.5f}")


def run_nt_lines(lines, seed, reset):
    nb = RecNT(seed=seed)
    per_line = []
    for ln in lines:
        if not nt.clean(ln):
            continue
        if reset:
            nb.deck = []
        nb.log = []
        nb.encrypt_line(ln)
        per_line.append(list(nb.log))
    return per_line


def run_ref_lines(lines, seed):
    random.seed(seed)
    per_line = []
    for ln in lines:
        cl = ref.clean_line(ln)
        if not cl:
            continue
        log = []
        ref.encrypt_naibbe(cl, RecTables(log), ref.placeholder_to_glyph, use_78=True)
        per_line.append(log)
    return per_line


def lag1_corr(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / n
    vx = sum((x - mx) ** 2 for x in xs) / n
    vy = sum((y - my) ** 2 for y in ys) / n
    return cov / math.sqrt(vx * vy)


def summarize(name, runs):
    tot_cards = 0
    shares = {t: 0 for t in TABLES}
    corrs = []
    alpha_shares = []
    lines_total = 0
    for per_line in runs:
        cards = sum(len(l) for l in per_line)
        tot_cards += cards
        lines_total += len(per_line)
        cnt = {t: 0 for t in TABLES}
        for l in per_line:
            for t in l:
                cnt[t] += 1
        for t in TABLES:
            shares[t] += cnt[t]
        alpha_shares.append(cnt["alpha"] / cards)
        res = [sum(1 for t in l if t == "alpha") - len(l) * W["alpha"] / N_CARDS for l in per_line]
        corrs.append(lag1_corr(res[:-1], res[1:]))
    print(f"-- {name}: seeds={len(runs)} lines={lines_total} cards={tot_cards}")
    print("   pooled share vs weight/78:")
    for t in TABLES:
        print(f"     {t:7} observed={shares[t] / tot_cards:.5f} expected={W[t] / N_CARDS:.5f} "
              f"diff={shares[t] / tot_cards - W[t] / N_CARDS:+.5f}")
    m = sum(alpha_shares) / len(alpha_shares)
    sd = math.sqrt(sum((a - m) ** 2 for a in alpha_shares) / (len(alpha_shares) - 1))
    print(f"   per-seed corpus alpha share: mean={m:.5f} sd_across_seeds={sd:.5f}")
    mc = sum(corrs) / len(corrs)
    print(f"   lag-1 corr of per-line alpha-count residual: mean over seeds={mc:+.4f} per-seed={[round(c, 3) for c in corrs]}")


def main():
    respacing_check()
    corpus = (EX / "nathist_book16.txt").read_text(encoding="utf-8").split("\n") + \
        (EX / "divina_commedia.txt").read_text(encoding="utf-8").split("\n")[:6000]
    seeds = range(1, 11)
    print("== 2. deck statistics (independent seeds 1..10)")
    print("corpus nonempty lines per seed:", sum(1 for ln in corpus if nt.clean(ln)))
    summarize("naibbe_tools (deck persists across lines; real behaviour)",
              [run_nt_lines(corpus, s, reset=False) for s in seeds])
    summarize("naibbe_tools (deck reset per line; matches reference)",
              [run_nt_lines(corpus, s, reset=True) for s in seeds])
    summarize("reference naibbe_v2 (fresh deck per line)",
              [run_ref_lines(corpus, s) for s in seeds])
    print("done")


if __name__ == "__main__":
    main()
