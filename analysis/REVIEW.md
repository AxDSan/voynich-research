# Independent correctness review: Voynich analysis scripts

Scope: the 8 areas in the assignment. Every item is backed by independent re-computation. Throwaway scripts and per-area reports are under `review/` (`parser.md`, `edge.md`, `gibberish.md`, `order.md`, `em.md`, `segment.md`, `naibbe.md`, `bifolio.md`). No existing file under `analysis/` or `data/` was edited; no background job was touched.

Format: (A) confirmed bugs, (B) methodological weaknesses/caveats, (C) verified-correct items with the independent numbers.

## Per-area verdicts

| # | Area | Verdict |
|---|------|---------|
| 1 | Parser (`voynich.py`) | Defects listed in (A) (one moderate, one interpretive) |
| 2 | Edge coupling (`a08`, `a13`, `gapdata`, `a16*`) | Defects listed in (A) (both immaterial numerically / hygiene); main caveat is B-E1 |
| 3 | Gibberish comparison (`a15`) | Defects listed in (A) (NOTES overstatement) |
| 4 | Word-order estimators (`a05`, `a09`) | Defects listed in (A) (oracle-dependent absolute bits; fold leakage) |
| 5 | EM / accuracy (`b1_em`, `b1_naibbe_blind`, `b4_multilang`) | Defects listed in (A) (emission normalisation; asymmetric restarts) |
| 6 | Segmenter (`b1_segment.py`) | **No defect found** (caveats in B) |
| 7 | Naibbe re-implementation (`naibbe_tools.py`) | Defects listed in (A) (deck persists across lines, medium) |
| 8 | Bifolio / plant (`a06`, `a11`) | Defects listed in (A) (one low-severity bug) |

## (A) Confirmed bugs

**A1. Apostrophe silently deleted** (`analysis/voynich.py:105`). The comment calls apostrophes "extremely rare", but 97 tokens in 95 loci contain one. Dropping it merges 41 types: 8,338 types kept vs 8,297 dropped. Token count unchanged at 39,026. Impacts type-count figures in NOTES.

**A2. Emission matrix not normalised** (`analysis/b1_em.py:63-81`). B-role rows sum to 3.0 over the vocabulary, not 1. Absolute bits/token inflated by about 1.55–1.6 (≈ −log₂3). Gain unaffected (offset identical for real and shuffled). Impacts any absolute bits/token claim.

**A3. Asymmetric restart budgets** (`analysis/b1_naibbe_blind.py:61` vs `:64`; `analysis/b4_multilang.py:101-102`). Real arm gets 8 (or 5) restarts; shuffled gets 4 (or 2). Biases gain upward. Measured effect on the synthetic run is 0.000 (best shuffled restart falls within the first four seeds), so no current number changes, but the design is asymmetric. b4 effect unmeasured.

**A4. Deck persists across lines in the Naibbe re-implementation** (`analysis/naibbe_tools.py`, `_card`). Deck never reset per line; reference `external/naibbe/naibbe_v2.py:138` builds a fresh deck per line. Replay diverges at line 4 (nathist) and line 1 (Dante). Across 10 seeds, lag-1 correlation of per-line alpha residual is −0.367 (reference −0.001). Marginal shares unchanged, so per-token point estimates hold; line-level variance, bootstraps and line-independent significance tests are affected. Medium severity.

**A5. Latent: `clean()` drops `ð þ ł ø` and uppercase `Æ Œ`** where the reference maps them. Six probes differ (e.g. `łódź` → `odz` vs `lodz`). Zero differing lines on nathist (1641) and Dante (38,492): no current effect. Low.

**A6. Unseen-type count is oracle-dependent in `cv_gain`** (`analysis/a05_word_order.py` L58/L64). `n_unseen_types` is computed from test+dev vocabulary, so absolute `H_unigram` (10.117 in JSON) depends on the oracle: 8.678 at K=1, 10.131 at K=1000, 10.615 at K=10000. The **gain** is unchanged (0.035427 for every K) because numerator and denominator share the term. Absolute-bit claims from this JSON are affected; gain claims are not.

**A7. Fold leakage in `a09` `cv_bits`** (`analysis/a09_charlm_order.py` L86–98). Folds by raw line index put sibling lines of one paragraph across train and test. Paragraph-grouped folds: H_real 15.221449 → 15.263983 (+0.0425); I_order 0.896 → 0.869 (−0.027), about 3% of the headline order effect.

**A8. Docstring mismatch** (`analysis/a05_word_order.py` L3–7): says "by line" (code folds by paragraph) and "absolute-discount bigram" (model is Jelinek-Mercer). Documentation only.

**A9. Uncertain-space configuration undisclosed in the `a08` headline** (`analysis/a08_boundary.py:73`). `v.load()` defaults to `uncertain_as_space=True` (`voynich.py:88, 112, 164`), so uncertain commas score as word boundaries. Numerical effect in B-E1.

**A10. Across-line pairs skip a dropped short line** (`analysis/scratch_linebreak.py:12`, pairing `:17-18`). Lines filtered to `len≥4` before `zip`. Affects 22 of 1,189 A pairs and 4 of 1,876 B pairs. Consecutive-only MI: A .0014, B .0110 vs .0013 and .0115 with skips. Negligible numerically.

**A11. Gibberish: estimator correct, but NOTES overstates the null.** NOTES.md states human gibberish "does NOT show the edge coupling". The per-writer test is **positive**: mean excess +0.054 bits, pair-weighted +0.061, positive in 28/37 writers (sign-test p = 2.6e-3). Only the *pooled* figure (+0.011) looks null. The NOTES wording must be corrected.

**A12. Bifolio: unknown == unknown counted as same language** (`analysis/a06_bifolio_order.py:43`). `None == None`: 132 of 2,319 included pairs are unknown-vs-unknown. Excluding them, pooled ALL moves: same-bifolio 0.4316 → 0.4177; same-folio 0.4218 → 0.3989. Herbal/A numbers in NOTES unaffected. Low.

## (B) Methodological weaknesses / caveats

**Parser**
- B-P1. First-alternative choice for `[a:b]`: reversing changes 809 tokens, types to 8,313. No sensitivity figure published.
- B-P2. 13 unmarked P-loci (14 raw tokens on f68r1, f84v) grouped as paragraphs: 742 groups vs 740 markers. Effect 0.04%.
- B-P3. NOTES token definitions differ: 39,026 counts all tokens; paragraph figures (~34.9k; A 11.2k; B 23.1k) use the clean filter. Don't mix.
- B-P4. `?`/`*` filter drops 308 tokens (0.8%), leaving 8,048 types.
- B-P5. Comma convention: default maps 2,748 commas to breaks. Glued: 36,278 tokens, 9,378 types.
- B-P6. Uppercase `I` at ZL3b line 2521 lowercased (1 token). 30 pages lack `$L` → 755 loci with lang=`?`.
- B-P7. Unused `pending` variable; `folio_number`, `section_of` not checked against spec. Spec lines 677–1061 not read; "not in Table 10" apostrophe reading rests on lines 1–676.

**Edge coupling**
- B-E1. **Uncertain spaces pooled as word breaks in headline `a08`.** Pooling raises gap-pair MI B .212 → .234 (n 16981 → 17909), A .111 → .128 (n 7300 → 7705). Uncertain-space pairs alone: B .519 (n 928, P(q|y) .153 vs .016), A .349 (n 405). These look within-word-like, so published within-line B .25 and A .14 are probably slightly inflated (within-line shift not measured directly). Report certain-only beside pooled.
- B-E2. `a16_gap_coupling.py` doesn't trim gap range; `gapdata.py:58` does. Counts 26,013 vs 25,925; B Q1 .456 untrimmed vs .463 trimmed. Conclusion unaffected; quintiles differ slightly across `a16`/`a16b`/`a16f`.
- B-E3. `lines_of` removes unclean words before forming pairs (`a08_boundary.py:50-51`; `a13_edge_classes.py:107`). Pairs spanning an unclean word: A 56 of 9,582 (0.6%), B 54 of 20,158 (0.3%). MI A .1416 vs .1434, B .2527 vs .2535. Immaterial.
- B-E4. Additive residual model (`a16b`) low-R² (R² .262 B certain; .266 words≥3). Residual gradient conditional on this specification.
- B-E5. Collider null: independent glyphs, gap = α + β + residual yields at most .022 MI in narrowest quintile vs observed .463 (B). An additive collider does **not** explain the gradient; interaction models not ruled out.
- B-E6. Shuffle correction unbiased but noisy at small N: sd at N=150 .0499; N=500 .0188; N=2000 .0082; N=8000 .0022. Bins n≥1400 clearly positive; widest-5% A bin (n 366, MI −.009) consistent with zero.
- B-E7. Selection of gap-eligible pairs drops 1,283. Mean gap included .453 vs excluded .452; gap<0.2 fraction .088 vs .105 (excluded slightly enriched in narrow gaps, biasing narrow-gap MI downward). 532 spatial token texts not matching ZL words removed by `isalpha`, not quantified.
- B-E8. Overlapping adjacent gap pairs: effective N < nominal N; does not bias MI but inflates apparent significance of bin differences.
- B-E9. `a16e` ink-gap uses same tokens/boundary labels; reproduces pattern but does not validate boundary labels.
- B-E10. Unreconciled: NOTES B across-line .014; recompute .0115 (len≥4), .0100 (len≥3). `a08_boundary.json` `mi_first_to_nextlast` B .0119 is a different quantity. Gap .002–.004 within shuffle noise at n≈1876; source not pinned.
- B-E11. `a13_edge_classes.py` (`best_partition` coordinate ascent) NOT independently reproduced; no class-structure claim verified.
- B-E12. `a16f` split-word signal weak: 1.2% joinable vs 0.4–0.5% chance (2–3×).

**Gibberish**
- B-G1. Pooling moves excess by roughly the effect size, in opposite directions. Gibberish: pooled 0.012 vs per-writer 0.061. Voynich A: pooled 0.127 vs per-chunk 0.084. Voynich B: pooled 0.217 vs per-chunk 0.165. Gap is the writer/chunk mixing term (verified to 2.7e-15). Pooled MI is not a reliable cross-unit summary; report per unit.
- B-G2. Voynich A chunks overlap 6 lines (13%); B chunks non-overlapping with gaps. Inflates z-values only.
- B-G3. `read_lines` silently drops 172 words in 115 short lines. Raw tokens 10,095 vs manifest 10,045; non-empty lines 1,617 vs manifest 1,802 do not reconcile.
- B-G4. Writer identity unverified: README 42 volunteers, manifest 38 files; one-file-per-writer assumed. DC_24 in pooled but not per-writer estimate.
- B-G5. Line shape and alphabet mismatch: gibberish lines unbounded, Latin; Voynich lines ≤6 words, CUVA-recoded. Bit values not directly comparable.

**Word order**
- B-O1. Paragraph/page-grouped folds reduce VMS-all gain 0.035427 → 0.033615.
- B-O2. Control noise ≈ ±0.003 bits/word; no significance test reported. Subset differences (e.g. VMS-A-herbal 0.0106) only a few times noise.
- B-O3. a09 shuffled controls unseeded; re-run gives I_order ±0.01.
- B-O4. NOTES.md:29 ".47 (A .41, B .59)" is the a09b interior-only measure (0.474/0.412/0.594), not a09 I_order (0.88/0.65/1.00). Naibbe quoted .42; JSON gives 0.4145.
- B-O5. Base-mass and BOS effects negligible (+3e-6 bits/word).

**EM / accuracy**
- B-M1. Dante overlap (`b1_naibbe_blind.py:98-99, 113`): 64% of cipher plaintext lines appear verbatim in LM. Overlap arm acc 0.9612, gain 0.4213; disjoint arm acc 0.9609, gain 0.4196. **Not materially inflated.**
- B-M2. Accuracy bimodal across restarts: best-LL restart ~95–96%; others 0.4–5% (label-permutation optima). Selection by LL is legitimate; low restart counts can report misleadingly low numbers.
- B-M3. Zip alignment depends on empty-line filtering; pseudocount floor 1e-3; b4 alphabet built from full text (`b4_multilang.py:90`, not re-run); b4 truth accuracy only for true language.

**Segmenter**
- B-S1. Log-odds grow roughly linearly with token count (5.4 nats at c=1; 188 at c=300). Sampler is **token-weighted**, not type-level as docstring implies. Affects interpretation, not correctness.
- B-S2. Annealing targets `exp(logpost/T)`, T<1; final steps greedy argmax. Mode-seeking point, not posterior sample.
- B-S3. Minor: `run()` divides by `sweeps-6` (fails at 6); random init ignores `max_affix`; `lgamma`-difference precision drifts to 2.4e-9 at n=1e6; `_score` omits route denominator kept in `logpost`; `searchsorted` edge at probability ~1e-16.

**Naibbe**
- B-N1. Forced final unigram per line lifts line-based unigram fraction to 0.484–0.490.
- B-N2. Relabel-seed sensitivity of published gains not analysed.
- B-N3. Unambiguity-rejection exhaustion not instrumented.
- B-N4. Which NOTES numbers depend on line independence not checked (interacts with A4).

**Bifolio / plant**
- B-B1. Pooled ALL row reverses herbal/A ordering: pooled same-bifolio (0.432) above same-quire (0.414), but pooled same-quire is dominated by bio/B and stars/B. Pooled row is not evidence for a bifolio effect.
- B-B2. Herbal/A holds under page-level inference: jackknife SE 0.0137 on difference 0.0853; within-quire label permutation p ≈ 5e-4. NOTES p = 2e-4 is pair-level and optimistic.
- B-B3. Bifolio effect specific to herbal/A. Herbal/B 0.469 vs 0.466. Scope NOTES claim to herbal/A.
- B-B4. a11 "p=.98" is one-sided. Mean percentile 0.334 ≈ 2.1 SD below chance; two-sided p ≈ 0.037 under both nulls. Same-plant pages rank below chance on average.
- B-B5. a11 treats 13 percentiles as independent; reference pages reused (f102r2 ×4). Pool-redraw null gives same p.
- B-B6. fRos has no `$F`; bifolio inferred. "Certain" identifications rely on unverified ZL comments; certain-only subset n = 3.

## (C) Verified-correct items (independent numbers)

**Parser**
- C-P1. 5,385 loci, 227 pages, 39,026 tokens, 8,297 types, 764 breaks match an independent reimplementation; zero mismatches on tokenisation, page/lang/hand/chand, tags.
- C-P2. Paragraph markers balance (740 / 740).
- C-P3. Clean paragraph totals A 11,231 / B 23,084 (total 34,863), reproducing NOTES ~34.9k / 11.2k / 23.1k.
- C-P4. `recode`/`decode` round-trip on ZL3b tokens; no collision with EVA characters present (A1 is a deletion, not a collision).

**Edge coupling**
- C-E1. Within-line interior MI reproduces `a08_boundary.json`. A: mine .1416 (n 6602; null .0510 ± .0025) vs stored .14059. B: mine .2527 (n 15474; null .0213 ± .0013) vs stored .25275. Confirms ~0.14 (A) and ~0.25 (B).
- C-E2. Across-line MI A .0013 (n 1189), B .0115 (n 1876); consistent with NOTES .001/.014 (B-E10). Line-break MI ≈ 0.
- C-E3. Certain-gap quintile MI (trimmed), B: .463 / .319 / .208 / .130 / .071 (n 3100 / 3679 / 3129 / 3624 / 3449); stored `a16` .456 / .322 / .207 / .129 / .072. A trimmed .264 / .166 / .063 / .054 / .048; stored .265 / .163 / .063 / .057 / .046. **Monotone decline confirmed.**
- C-E4. Ink-gap quintiles (19,240 pairs): A mine .231 / .100 / .125 / .069 / .069 vs stored .233 / .101 / .125 / .073 / .072; B mine .402 / .254 / .204 / .138 / .113 vs stored .405 / .255 / .204 / .138 / .112. Within .003–.004. Decline not a box-alignment artefact.
- C-E5. Residual sextiles reproduce `a16b`: B (words≥3, n 14142, R² .266) .327 / .215 / .190 / .171 / .114 / .098 vs NOTES .327 / .215 / .191 / .170 / .115 / .098.
- C-E6. Shuffle correction unbiased at unequal N: mean |bias| ≤ .01 at N ≥ 150; ≤ .003 at N ≥ 2000.
- C-E7. Split-word regime does not drive the gradient: B Q1 joinable 2.5%, MI all .463 vs non-joinable .457; Q5 .071 vs .071. Dropping joinable pairs leaves quintile pattern intact.
- C-E8. Collider null does not produce the gradient (≤ .022 at Q1 vs .463).
- C-E9. Selection effects small: mean gap .453 included vs .452 excluded.
- C-E10. Pair-index logic (`a08_boundary.py:87, 89, 91, 94, 103`; `a13_edge_classes.py:108`): interior ranges exclude line-initial/final words as intended; no off-by-one (n matches C-E1).

**Gibberish**
- C-G1. Estimator arithmetic correct; replay of script RNG reproduces gibberish JSON exactly (pooled excess 0.01137; per-writer 22/28 signs). Voynich A/B copy: 0.1276 and 0.2169 vs saved 0.1276 and 0.2165.

**Word order**
- C-O1. WBModel normalisation: max deviation from 1 over 1,001 contexts × 28 symbols = 5.6e-16; zero negatives.
- C-O2. Independent Witten-Bell H_real = 15.221448697474, matching a09 JSON to ~1e-12.
- C-O3. a05 seed-0 gain 0.035427 matches JSON; NOTES.md:28 gains match a05 JSON to two decimals.
- C-O4. No train/dev/test leakage in the a05 *gain* beyond the unigram oracle term (A6), which cancels.

**EM / accuracy**
- C-M1. Forward-backward vs brute-force: |ΔLL| ≤ 1.8e-15 bits, |Δγ| ≤ 1.2e-14 (K=23, 566 tokens); padded/masked positions included. Well inside the 1e-8 tolerance.
- C-M2. `restarts` returns the max-LL restart exactly (diff 0.0).
- C-M3. Shuffled control: 16,977 = 16,977 tokens; equal role counts; identical type multiset.
- C-M4. Scorer cannot be inflated by mis-segmentation: segmenter type agreement 0.9916; accuracy on aligned ground-truth chunks.

**Segmenter — VERDICT: no defect found**
- C-S1. Moving one type changes `logpost` by exactly the change in `_score`: max |Δlogpost − Δscore| = 6.6e-14 over 52,532 pairs (small corpora); 4.9e-10 on a 300-type, ~30k-token corpus (under 1e-9 tolerance, ~2× margin).
- C-S2. Route prior / exchangeability: max spread over type orders 2.1e-14; token-level Pólya reference matches to 2.8e-14 over 1,226 configurations; Beta(1,1) route marginal matches closed form to 5.3e-15.
- C-S3. Stationarity: 120k Gibbs sweeps on a 12-configuration corpus, TV 0.0026 against enumerated target.

**Naibbe**
- C-N1. Weights match (sum 78); 414 glyph entries, 0 mismatches.
- C-N2. With per-line deck reset, token-for-token replay: 0 mismatched lines over 12 configurations.
- C-N3. Rejection retries match reference exactly (nathist 1589 / 1532 / 1490).
- C-N4. Produced bigrams: 0 ambiguous out of ~130k.
- C-N5. Relabelling permutes letters within (role, table) columns; catalog stats identical.
- C-N6. Respacing 0.47355 on 200k letters vs 17/36 = 0.47222.
- C-N7. Zero differing lines on nathist (1641) and Dante (38,492) for the `clean()` discrepancy (A5).

**Bifolio / plant**
- C-B1. All 13 `a11` percentiles and mean 0.33428 reproduce exactly; certain-only mean 0.2088 matches NOTES ".21"; no ties at observed scores.
- C-B2. `a06` pair counts (97 / 148 / 513 / 1561) and herbal/A means (0.4930 / 0.5075 / 0.5928 / 0.5869) reproduce exactly; header categories exclusive and consistent.

## Priority for the lead

1. **NOTES.md corrections**: A11 (gibberish "does not show" contradicted by per-writer test); B-O4 (a09b vs a09 numbers); B-B3 (scope bifolio to herbal/A).
2. **Absolute-bit claims**: A2 (EM emission normalisation, ~1.6 bit inflation) and A6 (unigram oracle) must be fixed or not reported as absolute values.
3. **Naibbe line variance**: A4 (deck persistence) affects any line-level significance statement.
4. **Uncertain spaces**: A9 / B-E1. Report certain-only gap MI beside pooled values; within-line B .25 and A .14 likely slightly inflated.
5. **Fold and restart symmetry**: A7 (a09 paragraph folds), A3 (asymmetric restarts). Small magnitude, directionally biased.
6. **Low-severity fixes**: A1 (apostrophe), A10 (across-line skip), A12 (unknown==unknown), A8 (docstrings).

Scratch scripts and logs: `review/`.
