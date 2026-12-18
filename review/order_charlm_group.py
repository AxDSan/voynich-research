import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Sibling-leakage test for a09 cv_bits: line-index folds vs paragraph-grouped folds.

a09 cv_bits (analysis/a09_charlm_order.py:88-96) shuffles only iteration order; fold membership
is i % folds on the RAW unit index. This mirrors that rule for both unit types.
Uses the independent Witten-Bell implementation from order_wb_norm.py.
Read-only w.r.t. analysis/ and data/.
"""
import random
import sys

sys.path.insert(0, _ROOT + '/review')
sys.path.insert(0, _ROOT + '/analysis')
import voynich as v  # noqa: E402
from order_wb_norm import IndepWB, ORDER  # noqa: E402


def build():
    loci = v.paragraph_loci(v.load())
    paras = []
    for para in v.paragraphs(loci):
        ls = []
        for l in para:
            if l.ltype not in ('P0', 'P1'):
                continue
            s = [v.recode(w, 'eva') for w in l.words if v.is_clean(w)]
            if len(s) >= 2:
                ls.append(s)
        if ls:
            paras.append(ls)
    return paras


def cv(units, folds=5):
    bits, nw = 0.0, 0
    for f in range(folds):
        train = [' '.join(w) for g, u in enumerate(units) if g % folds != f for w in u]
        test = [' '.join(w) for g, u in enumerate(units) if g % folds == f for w in u]
        m = IndepWB(train, ORDER)
        b, n = m.H_words(test)
        bits += b
        nw += n
    return bits / nw


def line_units(paras):
    return [[ln] for p in paras for ln in p]


def shuffle_lines(paras, seed):
    rng = random.Random(seed)
    out = []
    for p in paras:
        q = []
        for ln in p:
            ln = ln[:]
            rng.shuffle(ln)
            q.append(ln)
        out.append(q)
    return out


if __name__ == '__main__':
    paras = build()
    lines = [ln for p in paras for ln in p]
    print('paragraphs=', len(paras), 'lines=', len(lines), 'words=', sum(len(l) for l in lines), flush=True)
    Hr_line = cv(line_units(paras))
    Hs_line = sum(cv(line_units(shuffle_lines(paras, s))) for s in (7, 8)) / 2
    print(f'LINE folds: H_real={Hr_line:.6f} H_lineShuf={Hs_line:.6f} I_order={Hs_line - Hr_line:.6f}', flush=True)
    Hr_par = cv(paras)
    Hs_par = sum(cv(shuffle_lines(paras, s)) for s in (7, 8)) / 2
    print(f'PARA folds: H_real={Hr_par:.6f} H_lineShuf={Hs_par:.6f} I_order={Hs_par - Hr_par:.6f}', flush=True)
    print(f'leakage delta (para - line): H_real {Hr_par - Hr_line:+.6f} I_order {(Hs_par - Hr_par) - (Hs_line - Hr_line):+.6f}', flush=True)
