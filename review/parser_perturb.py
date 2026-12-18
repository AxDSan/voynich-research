import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import importlib.util
import re
import sys
import collections
from pathlib import Path

ROOT = Path(_ROOT + '')
ZL = ROOT / 'data' / 'translit' / 'ZL3b-n.txt'
HASH = ROOT / 'scratch' / 'review' / '_zl_hash.txt'
REV = ROOT / 'scratch' / 'review' / '_zl_altrev.txt'
APOS = chr(39)
spec = importlib.util.spec_from_file_location('vz', ROOT / 'analysis' / 'voynich.py')
vz = importlib.util.module_from_spec(spec)
sys.modules['vz'] = vz
spec.loader.exec_module(vz)
C = collections.Counter

raw = ZL.read_text(encoding='latin-1')
HASH.write_text(raw.replace(APOS, '#'), encoding='latin-1')


def rev(m):
    return '[' + ':'.join(reversed(m.group(1).split(':'))) + ']'


REV.write_text(re.sub('[[]([^]]*)[]]', rev, raw), encoding='latin-1')

base = vz.parse_ivtff(ZL)
hp = vz.parse_ivtff(HASH)
rp = vz.parse_ivtff(REV)
print('K0 loci base/hash/rev', len(base), len(hp), len(rp))
print('K1 structure equal (page,num,breaks,token count)', all((a.page, a.num, a.breaks, len(a.words)) == (b.page, b.num, b.breaks, len(b.words)) == (c.page, c.num, c.breaks, len(c.words)) for a, b, c in zip(base, hp, rp)))

b_tok = [w for l in base for w in l.words]
h_tok = [w for l in hp for w in l.words]
print('K2 apostrophe-bearing tokens (raw token count)', sum('#' in w for w in h_tok), 'loci', sum(1 for l in hp if any('#' in w for w in l.words)))
print('K3 apostrophe equivalence: hash tokens with # removed == base tokens', [w.replace('#', '') for w in h_tok] == b_tok)
h_types = set(h_tok)
b_types = set(b_tok)
apos_types = {w for w in h_types if '#' in w}
print('K4 types with apostrophe (kept)', len(apos_types), '| total types kept', len(h_types), '| types after deletion (base)', len(b_types))
print('K5 types merged by deleting apostrophe', len(h_types) - len(b_types))
print('K6 apostrophe types colliding with an existing apostrophe-free type', sum(1 for w in apos_types if w.replace('#', '') in (h_types - apos_types)))
print('K7 sample apostrophe types', sorted(apos_types)[:12])

b_alt = [w for l in base for w in l.words]
r_alt = [w for l in rp for w in l.words]
print('L1 tokens total base/rev', len(b_alt), len(r_alt))
print('L2 tokens changed by reversing alternatives', sum(1 for a, b in zip(b_alt, r_alt) if a != b))
print('L3 types base/rev', len(set(b_alt)), len(set(r_alt)), '| base-only', len(set(b_alt) - set(r_alt)), '| rev-only', len(set(r_alt) - set(b_alt)))
alt_groups = sum(len(re.findall('[[]([^]]*)[]]', open_text)) for open_text in [raw])
print('L4 bracket groups in file', alt_groups, '| groups with >1 colon', sum(1 for g in re.findall('[[]([^]]*)[]]', raw) if g.count(':') > 1))
print('L5 single-letter alternatives where first and last differ', sum(1 for g in re.findall('[[]([^]]*)[]]', raw) if g.split(':')[0] != g.split(':')[-1]))

paras = vz.paragraphs(base)
lang_clean = C()
for p in paras:
    for l in p:
        lang_clean[l.lang] += sum(1 for w in l.words if vz.is_clean(w))
print('M1 paragraph clean tokens by lang', dict(lang_clean), 'total', sum(lang_clean.values()))
print('M2 paragraph tokens raw by lang', dict(C(l.lang for p in paras for l in p for _ in l.words)))
print('M3 paragraph clean tokens for lang A+B only', lang_clean['A'] + lang_clean['B'])
