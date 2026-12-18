import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import importlib.util
import re
import sys
import collections
from pathlib import Path

ROOT = Path(_ROOT + '')
ZL = ROOT / 'data' / 'translit' / 'ZL3b-n.txt'
spec = importlib.util.spec_from_file_location('vz', ROOT / 'analysis' / 'voynich.py')
vz = importlib.util.module_from_spec(spec)
sys.modules['vz'] = vz
spec.loader.exec_module(vz)
C = collections.Counter

loci = vz.parse_ivtff(ZL)
lines = ZL.read_text(encoding='latin-1').splitlines()

for i, ln in enumerate(lines, 1):
    body = re.sub('<![^>]*>', '', ln)
    if re.search('[A-Z]', re.sub('<[^>]*>', '', body)) and not ln.startswith('#'):
        print('X1 uppercase in locus text line', i, ln[:140])
for i, ln in enumerate(lines, 1):
    if ln.rstrip().endswith('/'):
        print('X2 line ending with slash', i, ln[:140])
for i, ln in enumerate(lines, 1):
    if chr(39) in ln and ln.startswith('<f'):
        if re.search(chr(39), re.sub('<![^>]*>', '', ln)):
            pass

paras = vz.paragraphs(loci)
marked_ids = set()
for p in paras:
    if p[0].par_start and p[-1].par_end:
        for l in p:
            marked_ids.add((l.page, l.num))
unmarked = [l for l in loci if l.generic == 'P' and (l.page, l.num) not in marked_ids]
print('F9 P loci outside marker-delimited paragraphs', len(unmarked), 'pages', sorted({l.page for l in unmarked}))
for l in unmarked[:6]:
    print('F10 unmarked', l.page, l.num, l.par_start, l.par_end, l.raw[:80])
for p in paras:
    if not p[0].par_start or not p[-1].par_end:
        print('F11 fallback group', p[0].page, p[0].num, '->', p[-1].num, 'n loci', len(p), 'tokens', sum(len(l.words) for l in p), 'first par_start', p[0].par_start, 'last par_end', p[-1].par_end)

print('F12 paragraph tokens, raw parser (all tokens)', sum(len(l.words) for p in paras for l in p))
print('F13 paragraph tokens, clean (drop ? or *)', sum(len(vz.words_of(p, clean=True)) for p in paras if True))
clean_tot = 0
for p in paras:
    clean_tot += len(vz.words_of(p, clean=True))
print('F14 clean paragraph tokens via words_of', clean_tot)

lang_pages = sorted({l.page for l in loci if l.lang == '?'})
print('G10 pages with lang=?', len(lang_pages), lang_pages)
print('G11 locus rows with lang=? by generic', dict(C(l.generic for l in loci if l.lang == '?')))

list_cnt = C()
for l in loci:
    for w in l.words:
        if w.count('*') or w.count('?'):
            list_cnt['has ?/*'] += 1
print('A6 tokens with ? or * across corpus', list_cnt)
print('A7 tokens equal to ? or * only', sum(1 for l in loci for w in l.words if set(w) <= set('?*')))

for w in ['', None]:
    pass
print('A8 apostrophe loci examples', [l.raw[:70] for l in loci if chr(39) in l.raw][:3])
