import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import importlib.util
import re
import sys
import collections
from pathlib import Path

ROOT = Path(_ROOT + '')
spec = importlib.util.spec_from_file_location('vz', ROOT / 'analysis' / 'voynich.py')
vz = importlib.util.module_from_spec(spec)
sys.modules['vz'] = vz
spec.loader.exec_module(vz)
ZL = ROOT / 'data' / 'translit' / 'ZL3b-n.txt'
SOH = chr(1)
APOS = chr(39)
C = collections.Counter

loci = vz.parse_ivtff(ZL)
tok_all = [w for l in loci for w in l.words]
print('A1 loci', len(loci), 'pages', len({l.page for l in loci}))
print('A2 tokens(commas=space)', len(tok_all), 'types', len(set(tok_all)))
clean = vz.words_of(loci, clean=True)
print('A3 clean tokens', len(clean), 'clean types', len(set(clean)), 'dropped(? or *)', len(tok_all) - len(clean))
nc = vz.parse_ivtff(ZL, uncertain_as_space=False)
print('A4 tokens(commas glued)', sum(len(l.words) for l in nc), 'types', len({w for l in nc for w in l.words}))
print('A5 loci with zero tokens', sum(1 for l in loci if not l.words))

def indep(raw, comma_space=True):
    t = raw.replace('<%>', '').replace('<$>', '')
    t = re.sub('<![^>]*>', '', t)
    t = re.sub('<@[A-Za-z0-9_]=[^>]>', '', t)
    t = t.replace('<->', '.' + SOH).replace('<~>', '.' + SOH)
    t = re.sub('[[]([^]]*)[]]', lambda m: m.group(1).split(':')[0], t)
    t = re.sub('[{}]', '', t)
    t = re.sub('@[0-9][0-9][0-9];', '*', t)
    t = t.replace(APOS, '')
    t = t.replace(',', '.' if comma_space else '')
    t = ''.join(t.split()).lower()
    words, breaks, lost = [], [], 0
    for part in t.split('.'):
        brk = part.startswith(SOH)
        part = part.replace(SOH, '')
        if not part:
            lost += 1 if brk else 0
            continue
        if brk:
            breaks.append(len(words))
        words.append(part)
    return words, breaks, lost

mism, brk_ind, lost_total = [], 0, 0
for l in loci:
    w, b, lost = indep(l.raw)
    brk_ind += len(b)
    lost_total += lost
    if w != l.words or b != l.breaks:
        mism.append((l.page, l.num, l.raw[:70], w[:4], l.words[:4]))
print('B1 tokenisation mismatches (comma=space)', len(mism), mism[:4])
mism2 = sum(1 for l in nc if indep(l.raw, comma_space=False)[0] != l.words)
print('B2 tokenisation mismatches (comma=glued)', mism2)
raw_brk = sum(l.raw.count('<->') + l.raw.count('<~>') for l in loci)
print('B3 break markers in raw', raw_brk, 'recorded by parser', sum(len(l.breaks) for l in loci), 'independent', brk_ind, 'lost (empty after split)', lost_total)

chars = C()
up_out, up_in, digits_out = C(), C(), C()
for l in loci:
    s = re.sub('<[^>]*>', '', l.raw)
    s = re.sub('@[0-9][0-9][0-9];', '', s)
    chars.update(s)
    depth = 0
    for ch in s:
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
        elif ch.isupper():
            (up_in if depth else up_out)[ch] += 1
        elif ch.isdigit():
            digits_out[ch] += 1
print('C1 chars in locus text (tags/comments/high-ascii removed)', sorted(chars.items()))
print('C2 uppercase outside braces', dict(up_out), '| inside braces total', sum(up_in.values()))
print('C3 digits in locus text', dict(digits_out))
sp = {k: sum(l.raw.count(k) for l in loci) for k in ['[', ']', '{', '}', ':', ',', '.', '?', '*', APOS, '<->', '<~>', '<%>', '<$>', '<!', '<@', '/', ' ']}
print('C4 special-character counts in raw locus text', sp)
print('C5 chars in parsed tokens', sorted(C(''.join(tok_all)).items()), 'tokens containing |', sum('|' in w for w in tok_all))

ALIAS_OUT = set(vz.ALIAS.values())
print('D1 ALIAS keys', len(vz.ALIAS), 'distinct outputs', len(ALIAS_OUT))
print('D2 alias-output chars present in parsed tokens', dict(C(c for w in set(tok_all) for c in w if c in ALIAS_OUT)))
dig_types = sorted({w for w in set(tok_all) if any(c.isdigit() for c in w)})
print('D3 types containing digits', len(dig_types), dig_types[:10])
bad, seg_bad = [], []
for w in set(tok_all):
    r = vz.recode(w, 'cuva')
    if vz.decode(r) != w:
        bad.append((w, r, vz.decode(r)))
    if ''.join(vz.glyphs(w, 'cuva')) != w:
        seg_bad.append(w)
print('E1 cuva round-trip decode(recode(w))!=w over types', len(bad), 'of', len(set(tok_all)), bad[:6])
print('E2 glyph segmentation not covering word', len(seg_bad), seg_bad[:5])

paras = vz.paragraphs(loci)
pl = [l for l in loci if l.generic == 'P']
print('F1 P loci', len(pl), 'paragraphs', len(paras), 'loci in paragraphs', sum(len(p) for p in paras))
print('F2 <%> by generic', dict(C(l.generic for l in loci if l.par_start)), '| <$> by generic', dict(C(l.generic for l in loci if l.par_end)))
print('F3 paragraphs not opening with <%>', sum(1 for p in paras if not p[0].par_start))
print('F4 paragraphs not closing with <$>', sum(1 for p in paras if not p[-1].par_end))
print('F5 paragraphs spanning >1 page', sum(1 for p in paras if len({l.page for l in p}) > 1))
print('F6 paragraph token total', sum(len(l.words) for p in paras for l in p))
bylang = C()
for p in paras:
    for l in p:
        bylang[l.lang] += len(l.words)
print('F7 paragraph tokens by lang', dict(bylang))
open_, nested, orphan, unclosed, cur_page = False, 0, 0, 0, None
for l in loci:
    if l.page != cur_page:
        if open_:
            unclosed += 1
            open_ = False
        cur_page = l.page
    if l.par_start:
        if open_:
            nested += 1
        open_ = True
    if l.par_end:
        if open_:
            open_ = False
        else:
            orphan += 1
print('F8 marker balance: <%> while open', nested, 'orphan <$>', orphan, 'open at page end', unclosed)

joined = (ROOT / 'scratch' / 'review' / '_zl_joined.txt').read_text(encoding='latin-1').splitlines()
pv, tg = {}, {}
ind, tagcount, override, missing_override, pages_noL, at_pages = [], C(), [], [], set(), set()
for ln in joined:
    if re.match('^<f[A-Za-z0-9]+>', ln):
        pv = dict(re.findall('[$]([A-Za-z0-9_])=([^ >])', ln))
        tg = {}
        if 'L' not in pv:
            pages_noL.add(re.match('^<(f[A-Za-z0-9]+)>', ln).group(1))
        if pv.get('H') == '@':
            at_pages.add(re.match('^<(f[A-Za-z0-9]+)>', ln).group(1))
        continue
    m = re.match('^<(f[A-Za-z0-9]+)[.]([0-9]+),.[A-Za-z0-9_][A-Za-z0-9_](?:;[A-Za-z0-9_])?>(.*)$', ln)
    if not m:
        continue
    page, num, text = m.group(1), int(m.group(2)), m.group(3)
    for k, v in re.findall('<@([A-Za-z0-9_])=([^>])>', text):
        tg[k] = v
        tagcount[(k, v)] += 1
    vals = {}
    for k in 'LHC':
        v = tg.get(k, pv.get(k, '?'))
        vals[k] = '?' if v == '@' else v
        if k in tg and k in pv and pv[k] != '@' and tg[k] != pv[k]:
            override.append((page, num, k, tg[k], pv[k]))
        if k in tg and k not in pv:
            missing_override.append((page, num, k, tg[k]))
    ind.append((page, num, vals['L'], vals['H'], vals['C']))
pl_t = [(l.page, l.num, l.lang, l.hand, l.chand) for l in loci]
print('G1 independent vs parser (page,num,lang,hand,chand) mismatches', sum(1 for a, b in zip(ind, pl_t) if a != b), 'of', len(ind), len(pl_t))
print('G2 lang counts', dict(C(l.lang for l in loci)), '| hand counts', dict(C(l.hand for l in loci)), '| chand counts', dict(C(l.chand for l in loci)))
print('G3 tags (var,value) counts', dict(tagcount))
print('G4 tags overriding a non-@ page var: loci', len(override), 'sample', override[:4])
print('G5 tags supplying a var absent from page header: loci', len(missing_override), 'sample', missing_override[:4])
q_lang = [l for l in loci if l.lang == '?']
print('G6 lang=? loci', len(q_lang), 'pages', len({l.page for l in q_lang}), 'tokens', sum(len(l.words) for l in q_lang))
print('G7 pages without $L in header', len(pages_noL), 'lang=? loci on those pages', sum(1 for l in loci if l.page in pages_noL))
print('G8 pages with $H=@', sorted(at_pages), 'loci there', sum(1 for l in loci if l.page in at_pages), 'hand values there', dict(C(l.hand for l in loci if l.page in at_pages)))
print('G9 hand=? loci', sum(1 for l in loci if l.hand == '?'), 'chand=? loci', sum(1 for l in loci if l.chand == '?'))
