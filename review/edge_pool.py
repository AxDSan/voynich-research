import sys
sys.path.insert(0, 'scratch/review'); sys.path.insert(0, 'analysis')
import voynich as v
import edge_common as e
loci = v.load(); d = e.spatial_data(); P = e.gap_pairs(d, loci)
for lang in ('A','B'):
    cert = [r for r in P if r['lang']==lang and r['sep']=='certain']
    allp = [r for r in P if r['lang']==lang]
    for name, R in (('certain only', cert), ('certain+uncertain', allp)):
        c = e.mic([(r['a'][-1], r['b'][0]) for r in R])
        print(f'[{lang} {name}] n={len(R)} MI_corr={c["corr"]:.3f} null_mean={c["null_mean"]:.3f}')
