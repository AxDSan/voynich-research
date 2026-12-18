# Edge-coupling review (area: edge)

Scope: `analysis/a08_boundary.py`, `a13_edge_classes.py`, `gapdata.py`, `a16_gap_coupling.py`, `a16b_gap_residual.py`, `a16e_ink_gap.py`, `a16f_split_words.py`, `voynich.py` (loader), `scratch_linebreak.py`. All recomputation was done in `review/edge_*.py` (own code; `analysis/` not modified, no analysis job run). Shuffle-corrected MI (`mic`) uses 200 independent permutations of the second member unless stated.

## (A) Confirmed bugs

**A1. Across-line pairs skip a dropped line (`analysis/scratch_linebreak.py:12`, pairing at `:17-18`).**
Lines are filtered to `len(ln) >= 4` (line 12) and only then paired with `zip(lines, lines[1:])`. When a short line sits between two kept lines, the "across" pair joins words that are not physically adjacent across a line break. Demonstration (`review/edge_linebreak_skip.py`, `.out`): physically consecutive pairs vs. pairs that skip ≥1 line:
- A: 1167 consecutive, MI_corr = 0.0014; 22 skipping (1189 total, matching `edge_recompute` across n=1189).
- B: 1872 consecutive, MI_corr = 0.0110; 4 skipping (1876 total).
Impact on claims: negligible. Full across-line MI A .0013 vs consecutive-only .0014; B .0115 vs .0110. Severity: low (defect in code; no published number moves by more than about .0005). Fix: pair within the physical line sequence, then filter; or pair on the unfiltered list and drop pairs whose lines are too short.

**Not a bug, but the same family of problem — see B1 for the uncertain-space issue.**

## (B) Methodological weaknesses / caveats

**B1. Uncertain spaces are pooled as word breaks in the headline `a08` numbers.** `a08_boundary.py:73` calls `v.load()`, and `voynich.py:88, 112, 164` default `uncertain_as_space=True` (commas become word separators). So uncertain boundaries are scored as word boundaries. `a13_edge_classes.py:115-119` runs both settings, but `a08` does not. Demonstration (`review/edge_uncertain.py`, `edge_pool.py`):
- Gap-pair MI_corr, certain only vs. certain+uncertain: A .111 → .128 (n 7300 → 7705); B .212 → .234 (n 16981 → 17909).
- Uncertain-space pairs alone: B n=928 MI_corr .519 (null mean .178, P(q|y)=.153 vs P(q|~y)=.016, cvdiff .424); A n=405 MI_corr .349 (null .332, P(q|y)=.027 vs .006). Certain pairs: B .212 (null .018), A .111 (null .042).
- Uncertain pairs show strong within-word-like dependence and are about 5% of gap pairs. Their inclusion adds about +0.02 to the B and A pooled MI. The within-line headline numbers (`a08` B .25, A .14) include them; I estimate a similar shift but did not measure it directly at the within-line level, since my interior-pair recompute uses the same pooled loader.
- Interpretation caveat: if some "uncertain" spaces are really within-word joins, they contaminate the boundary statistics. Report the certain-only value alongside the pooled one.

**B2. `a16_gap_coupling.py` does not trim the gap range; `gapdata.py` does.** `gapdata.py:58` keeps `-0.5 < gap < 2.5`; `a16_gap_coupling.py:37-41` has no such check (quantile bins use all certain pairs). Counts differ: untrimmed 26,013 vs trimmed 25,925 (88 extra). Stored `a16` B Q1 (`analysis/out/a16_gap_coupling.json`, gap -5.97..0.32, n 3155) MI .456; my trimmed Q1 (n 3100) .463. The conclusion is unaffected, but `a16` and `a16b`/`a16f` report slightly different quintiles for the same data.

**B3. `lines_of` removes unclean words before forming within-line and across-line pairs** (`a08_boundary.py:50-51`; `a13_edge_classes.py:107`). Two words are then paired even when an unclean word lay between them. Demonstration (`edge_recompute.out`): pairs separated by an unclean word A 56 of 9582 (0.6%), B 54 of 20158 (0.3%). MI on all clean-neighbour pairs: A .1416 (n 6602) vs raw-adjacent-only .1434 (n 6564); B .2527 vs .2535. Immaterial.

**B4. Additive model for residual coupling is low-R² and specification-dependent.** `a16b` (`a16b_gap_residual.py:43`) fits gap ~ final-glyph + initial-glyph + page dummies with no interactions. R² = .262 on all B certain (n 16981); .266 on the words≥3 subset (n 14142). The residual gradient is conditional on this specification. It is not a test of the full gap-glyph structure.

**B5. Collider-null magnitude.** The simulation in `edge_gap.py` (independent glyphs, gap = α + β + bootstrap residual) produces at most .022 MI in the narrowest quintile, against an observed .463 (B). Reproduced across replicates (Q1 .020 / .011 / .023). This means an additive collider does not explain the gap gradient. It does not rule out a model with interactions.

**B6. Shuffle correction is unbiased but noisy at small N.** `edge_gap2.py`: with independent glyphs drawn from B marginals, corrected MI at N=150 averages −.0104 (sd .0499); N=500 +.0034 (sd .0188); N=2000 .0000 (sd .0082); N=8000 −.0003 (sd .0022). The widest-5% A bin (n 366) has MI −.009 (`a16` stored, consistent with zero given sd ~.015 at that N). Bins with n≥1400 have sd ~.008 and are clearly positive.

**B7. Selection of gap-eligible pairs.** Exclusions by `strict`, alpha-only text (`gapdata.py:48`, `isalpha`), null box and same-line test drop 1283 pairs (`edge_gap2.out`). Mean gap of included vs excluded: .453 vs .452. Fraction with gap<0.2: .088 vs .105. The excluded pairs are slightly enriched in narrow gaps (1.7 points), which if anything biases the narrow-gap MI downward. The 532 spatial token texts not matching ZL words (brace/ligature markup) fall under the `isalpha` exclusion. They were not separately quantified.

**B8. Overlapping pairs.** A word participates in adjacent gap pairs, so the effective N is smaller than the nominal N. This does not bias MI but inflates apparent significance of bin differences.

**B9. Ink-gap cross-check is not independent of the spatial tokenisation.** `a16e` uses the same tokens and boundary labels; it only changes the gap measure. It reproduces the pattern (below), but it does not validate the boundary labels.

**B10. Unreconciled small discrepancy: B across-line MI.** NOTES reports .014; my recompute gives .0115 (len≥4, 200 perms) and .0100 (len≥3). `a08_boundary.json` stores `mi_first_to_nextlast` B .0119, a different quantity. The gap of about .002–.004 is within the expected shuffle noise at n≈1876 (sd roughly .003–.004 by scaling from the n=15474 sd .0013), so I did not pin its source. The stored `a08` within-line values reproduce (see C1).

**B11. `a13_edge_classes.py` (partition / `best_partition` coordinate ascent) was NOT independently reproduced.** I did not re-run the partition search, so no claim about the class structure is verified here.

**B12. `a16f_split_words.py` signal is weak.** The "attested concatenation" test (`vocab[a+b] >= 2`) gives 1.2% joinable overall vs 0.4–0.5% under random re-pairing (2–3x chance). The non-joinable regime carries nearly all of the gap gradient (see C7), so regime (i) is not the driver; but regime (i) itself is a very small, weakly enriched class.

## (C) Verified-correct items (independent numbers)

C1. **Within-line interior MI reproduces `a08_boundary.json`.** A: mine .1416 (n 6602; raw .1926, null .0510±.0025) vs stored `mi_d1` .14059 (n 6602). B: mine .2527 (n 15474; raw .2740, null .0213±.0013) vs stored .25275 (n 15474). Agreement within .001.

C2. **Across-line MI** (len≥4 lines, as in scratch_linebreak): A .0013 (n 1189), B .0115 (n 1876). Consistent with NOTES .001 / .014 (see B10).

C3. **Certain-gap quintile MI_corr (trimmed, `gapdata`-based), B:** .463 / .319 / .208 / .130 / .071 (n 3100 / 3679 / 3129 / 3624 / 3449). Stored `a16` (untrimmed) .456 / .322 / .207 / .129 / .072; the difference is the untrimmed tail (B2). A: trimmed .264 / .166 / .063 / .054 / .048; stored `a16` .265 / .163 / .063 / .057 / .046. The monotone decline is confirmed.

C4. **Ink-gap quintiles (a16e logic copied exactly; 19,240 pairs; B certain 12,939, A certain 5,288).** A: mine .231 / .100 / .125 / .069 / .069; stored `a16e_ink_gap.json` (A min1) .233 / .101 / .125 / .073 / .072. B: mine .402 / .254 / .204 / .138 / .113; stored (B min1) .405 / .255 / .204 / .138 / .112. Agreement within .003–.004 (shuffle noise). The ink-gap pattern matches the box-gap pattern, so the decline is not an artefact of box alignment or merged boxes. Index handling in `a16e` (per-row `rec` arrays, `token_ids`, `first/last` as canonical indices) checked: consistent; no bug.

C5. **Residual sextiles reproduce `a16b`.** Fit on all B certain (n 16981): R² = .262; residual sextiles (words≥3) .321 / .215 / .190 / .167 / .113 / .093. Words≥3 subset fit (n 14142): R² = .266; residual sextiles .327 / .215 / .190 / .171 / .114 / .098. NOTES `a16b`: .327 / .215 / .191 / .170 / .115 / .098. Match.

C6. **Unbiasedness of the shuffle correction** at unequal N (see B6). Corrected MI has mean |bias| ≤ .01 at N ≥ 150 and falls to ≤ .003 at N ≥ 2000.

C7. **Split-word regime does not drive the gradient** (`review/edge_split.py`, `.out`). Joinable fraction and non-joinable MI, B certain: Q1 joinable 2.5%, MI all .463, non-joinable .457 (n 3021); Q2 1.5%, .319 vs .314; Q3 0.8%, .208 vs .203; Q4 0.4%, .130 vs .130; Q5 0.6%, .071 vs .071. A certain: Q1 2.9%, .264 vs .249 (n 1412); Q5 0.5%, .048 vs .049. Chance joinable (random re-pairing) 0.5% (B), 0.4% (A). Dropping joinable pairs leaves the quintile pattern intact.

C8. **Collider null does not produce the gradient** (B5): at most .022 at Q1 vs observed .463.

C9. **Selection effects are small** (B7): mean gap .453 included vs .452 excluded.

C10. **Index and boundary logic in `a08` pair construction** (`a08_boundary.py:87, 89, 91, 94, 103`; `a13_edge_classes.py:108`): the interior pair ranges `range(1, len(ln)-d-1)` and `zip(ws[1:-1], ws[2:-1])` exclude line-initial and line-final words as intended. The n values match (C1), so there is no off-by-one.

## Items reproduced with no bug found

- `a08_boundary.py` interior-pair construction and MI correction (C1, C10).
- `a16e_ink_gap.py` indexing and gap formula (C4).
- `a16b_gap_residual.py` additive fit and sextiles (C5).
- `a16f_split_words.py` logic (C7; my copy uses the same vocabulary test and random re-pairing baseline; I did not run the file itself because it writes to `analysis/out/`).

## Summary of severity

- A1 (across-line skip): code defect, numerically immaterial.
- B1 (uncertain spaces pooled in `a08` headline): largest numerical effect in this area, about +0.02 on pooled gap MI (B .212 → .234; A .111 → .128) and substantially stronger dependence for uncertain pairs (B .519 vs .212). Relevant to the published within-line figures (B .25, A .14).
- B2, B10: small reconciliation issues (a16 trimming; NOTES .014).
- B11: `a13` not reproduced.

VERDICT: defects listed in (A)
