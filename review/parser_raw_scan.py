import os as _os; _ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import importlib.util
import re
import sys
import collections
from pathlib import Path

ROOT = Path(_ROOT + '')
ZL = ROOT / 'data' / 'translit' / 'ZL3b-n.txt'
APOS = chr(39)
SOH = chr(1)
C = collections.Counter

spec = importlib.util.spec_from_file_location('vz', ROOT / 'analysis' / 'voynich.py')
vz = importlib.util.module_from_spec(spec)
sys.modules['vz'] = vz
spec.loader.exec_module(vz)

raw_lines = ZL.read_text(encoding='latin-1').splitlines()
header = raw_lines[0]
print('S0 header', repr(header), 'alphabet[8:12]', repr(header[8:12]), 'version[13:16]', repr(header[13:16]), 'type[17]', repr(header[17]))

logical = []
for ln in raw_lines:
    if logical and ln.startswith('/'):
        logical[-1] = logical[-1].rstrip('/') + ln[1:]
    else:
        logical.append(ln)
print('S1 physical lines', len(raw_lines), 'logical lines', len(logical), 'continuations joined', len(raw_lines) - len(logical))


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


pv, tg = {}, {}
pages_hdr = {}
loci = []
unknown = []
tag_log = []
dup_conflict = []
page_first = {}
for ln in logical:
    if not ln or ln.startswith('#'):
        continue
    mh = re.match('^<(f[A-Za-z0-9]+)>', ln)
    if mh:
        hdr = re.search('<![^>]*>', ln)
        pv = dict(re.findall('[$]([A-Za-z0-9_])=([^ >])', hdr.group(0))) if hdr else {}
        tg = {}
        pages_hdr[mh.group(1)] = dict(pv)
        continue
    ml = re.match('^<(f[A-Za-z0-9]+)[.]([0-9]+),(.)([A-Za-z0-9_][A-Za-z0-9_])(?:;[A-Za-z0-9_])?>[ ]*(.*)$', ln)
    if not ml:
        unknown.append(ln[:60])
        continue
    page, num, loc, typ, text = ml.group(1), int(ml.group(2)), ml.group(3), ml.group(4), ml.group(5)
    page_first.setdefault(page, loc)
    lineset = {}
    for k, v in re.findall('<@([A-Za-z0-9_])=([^>])>', text):
        if k in lineset and lineset[k] != v:
            dup_conflict.append((page, num, k))
        lineset[k] = v
        tag_log.append((page, num, k, v, pages_hdr.get(page, {}).get(k)))
        tg[k] = v
    vals = {}
    for k in 'LHC':
        v = tg.get(k, pv.get(k, '?'))
        vals[k] = '?' if v == '@' else v
    words, breaks, lost = indep(text)
    loci.append(dict(page=page, num=num, loc=loc, typ=typ, text=text, L=vals['L'], H=vals['H'],
                     C=vals['C'], words=words, breaks=breaks, lost=lost))

print('P0 loci independent', len(loci), 'pages', len({a['page'] for a in loci}))
parsed = vz.parse_ivtff(ZL)
print('P1 loci parser', len(parsed), 'pages', len({b.page for b in parsed}))
mis_tok = [(a['page'], a['num']) for a, b in zip(loci, parsed) if a['words'] != b.words or a['breaks'] != b.breaks]
mis_meta = [(a['page'], a['num']) for a, b in zip(loci, parsed)
            if (a['page'], a['num'], a['L'], a['H'], a['C']) != (b.page, b.num, b.lang, b.hand, b.chand)]
print('P2 tokenisation/break mismatches', len(mis_tok), mis_tok[:5])
print('P3 page/num/lang/hand/chand mismatches', len(mis_meta), mis_meta[:5])
print('P4 tokens independent', sum(len(a['words']) for a in loci), 'types', len({w for a in loci for w in a['words']}))
print('P5 lang', dict(C(a['L'] for a in loci)), 'hand', dict(C(a['H'] for a in loci)), 'chand', dict(C(a['C'] for a in loci)))
print('P6 page-header L values', dict(C(h.get('L', 'MISSING') for h in pages_hdr.values())))
print('P7 page-header H values', dict(C(h.get('H', 'MISSING') for h in pages_hdr.values())))
print('P8 page-header C values', dict(C(h.get('C', 'MISSING') for h in pages_hdr.values())))
print('P9 pages with $H=@', sorted(p for p, h in pages_hdr.items() if h.get('H') == '@'))

print('S2 unrecognised data lines', len(unknown), unknown[:5])

sep_adj = sep_double = sep_edge = apos = malformed_at = nocolon = unbal_sq = unbal_curly = unbal_angle = 0
bad_dedicated = C()
for a in loci:
    t = a['text']
    t2 = re.sub('<![^>]*>', '', re.sub('<@[^>]*>', '', t))
    t3 = t2.replace('<%>', '').replace('<$>', '').strip()
    sep_adj += len(re.findall('[.,]<[-~]>|<[-~]>[.,]', t2))
    sep_double += len(re.findall('(?:<[-~]>|[.,])(?:<[-~]>|[.,])', t2))
    if t3.startswith(('.', ',', '<-', '<~')) or t3.endswith(('.', ',', '>')):
        sep_edge += 1
    apos += t2.count(APOS)
    malformed_at += len(re.findall('@(?![0-9][0-9][0-9];)', t2))
    groups = re.findall('[[]([^]]*)[]]', t2)
    nocolon += sum(1 for g in groups if ':' not in g)
    unbal_sq += 1 if t2.count('[') != t2.count(']') else 0
    unbal_curly += 1 if t2.count('{') != t2.count('}') else 0
    unbal_angle += 1 if t.count('<') != t.count('>') else 0
    for tok in re.findall('<[^>]*>', t):
        if tok in ('<%>', '<$>', '<->', '<~>') or tok.startswith('<!') or tok.startswith('<@'):
            continue
        bad_dedicated[tok] += 1
print('S3 separators adjacent to <-> or <~> (spec 6.7 forbids)', sep_adj)
print('S4 two separators in sequence (spec 6.7 forbids)', sep_double)
print('S5 loci whose text starts/ends with a separator or break', sep_edge)
print('S6 apostrophe characters (not in spec Table 10; parser deletes silently)', apos)
print('S7 @ not followed by 3 digits and semicolon (spec Table 10)', malformed_at)
print('S8 [..] groups without colon (spec: mandatory between alternatives)', nocolon)
print('S9 unbalanced [ ] loci', unbal_sq, '| unbalanced { } loci', unbal_curly, '| unbalanced < > loci', unbal_angle)
print('S10 unknown dedicated comments', dict(bad_dedicated))
print('S11 locator counts', dict(C(a['loc'] for a in loci)))
print('S12 pages whose first locus locator is not @ (spec 6.4)', sum(1 for l in page_first.values() if l != '@'), [p for p, l in page_first.items() if l != '@'][:5])
print('S13 raw break markers', sum(a['text'].count('<->') + a['text'].count('<~>') for a in loci),
      'recorded breaks', sum(len(a['breaks']) for a in loci), 'lost (empty token after break)', sum(a['lost'] for a in loci))

print('T1 tags total', len(tag_log), 'by (var,value)', dict(C((x[2], x[3]) for x in tag_log)))
viol = [x for x in tag_log if x[4] is not None and x[4] != '@']
missing = [x for x in tag_log if x[4] is None]
print('T2 tags on pages whose header var is not @ (spec 6.8 rule 6)', len(viol), viol[:5])
print('T3 tags for a var absent from page header', len(missing), missing[:5])
print('T4 same tag set to two values on one line (spec 6.8 rule 5)', len(dup_conflict), dup_conflict[:5])

q = [a for a in loci if a['L'] == '?']
print('G1 lang=? loci', len(q), 'pages', len({a['page'] for a in q}), 'tokens', sum(len(a['words']) for a in q))
print('G2 hand=? loci', sum(1 for a in loci if a['H'] == '?'), 'chand=? loci', sum(1 for a in loci if a['C'] == '?'))
