# Review: `analysis/a15_gibberish_edge.py` (gibberish edge-MI control)

Scope: whether the pooled within-line-shuffle edge-MI estimator does what its code says, whether pooling the 38 gibberish writers hides or creates MI, per-writer vs pooled excess with the same null, and comparison to the Voynich matched edge excess. Everything below was recomputed with copies of the estimators in `review/gibberish_recompute.py`, `gibberish_decomp.py`, `gibberish_voynich.py`. Nothing under `analysis/` or `data/` was modified; the script itself was not run (its `main()` rewrites `analysis/out/a15_gibberish_edge.json`).

## (A) Confirmed bugs

1. **Interpretive overstatement in `analysis/NOTES.md` (a15 section).** The note says "human gibberish does NOT show the edge coupling". The script's own per-writer test contradicts that:
   - Per-writer edge-MI excess (own within-line shuffles, 200 per writer, n = 37 writers with >= 80 adjacent pairs): mean +0.0544, median +0.0626, pair-weighted +0.0605; positive in 28/37 writers; two-sided sign test p = 2.6e-3.
   - Script's own JSON: `per_writer` gives `mi_pos` = 28 of 37 (the script prints it at line ~80-81 but the NOTES sentence ignores it).
   - Largest per-writer excesses: DC_16 +0.295 (z 6.95), DC_32 +0.189 (z 3.86), DA_02 +0.148 (z 4.24), DC_42 +0.125 (z 3.28), DC_37 +0.123 (z 3.03). Negative: DC_10 -0.136 (z -2.47), DC_12 -0.106.
   - The pooled excess +0.011 (z 2.78, `a15_gibberish_edge.py` `gibberish_pooled`) is itself nonzero at the script's own threshold.
   Impacted claim: "gibberish does not show edge coupling" (NOTES.md a15). Correct wording: human gibberish shows a small but consistent within-writer positive excess (about 0.05-0.06 bits per writer), about a third to two-thirds of the per-unit Voynich values below, and is much larger than the pooled figure of 0.011 suggests.

   Note on `analysis/figs.py:68-81` (`fig_edge_controls`): it plots only the pooled gibberish excess (0.011) next to pooled Voynich values; a reader comparing bars sees a 10x gap that the per-unit comparison does not support. This is presentation, not a computation error.

## (B) Methodological weaknesses / caveats

B1. **Pooling changes the excess by about as much as the effect itself (Simpson-type mixing).** Identity (exact, verified to 2.7e-15): pooled MI - sum_k w_k MI_k = I(X;W) + I(Y;W) - I(XY;W), with W = writer/chunk label, X = last letter, Y = first letter of the next word. The same shuffle baseline is pooled, so the excess of the pooled estimate differs from the weighted mean of per-unit excesses by the difference of this mixing term between observed and shuffled data.
   - Gibberish (writer = file): pooled excess 0.0122 (own run, 37 writers, RNG 12345; script's 38-file run gives 0.0114); pair-weighted per-writer excess 0.0605. Difference 0.048 = -(gap_obs - gap_shuf) = -(-0.8812 - (-0.8330)); the identity check gives 0.0483. So pooling reduces the excess by ~5x here.
   - Voynich A (chunk = unit): pooled excess 0.1270 (own, RNG 7; script 0.1276), per-chunk mean 0.0838 (36/38 positive); difference 0.0433 (identity match). Voynich B: pooled 0.2167 (script 0.2165), per-chunk mean 0.1654 (38/38 positive); difference 0.0510.
   - So pooling inflates Voynich relative to per-unit (about a third of the A headline and a quarter of B) and deflates gibberish relative to per-writer. The pooled z-scores rest on a shuffle baseline with the same pooling, so they do not remove this term. Recommend reporting per-unit excess (mean/median, sign count) alongside the pooled figure.

B2. **Raw per-unit MI is dominated by small-sample plug-in bias.** Raw per-writer observed MI averages 1.035 bits (about 200 pairs, 2-3 letter-class alphabets per position), vs pooled 0.089 bits. The excess is the usable quantity; raw per-writer values in any table should not be shown without the shuffle baseline.

B3. **Line-shape mismatch between gibberish and Voynich.** `read_lines` keeps lines of any length (1502 kept lines, 6.6 words average); Voynich lines are truncated to `[:6]` words (A: 5.5 words/line average). Within-line shuffle null depends on line length. The interior-only null (below) shows position effects are small (per-writer pair-weighted 0.068 vs 0.061), so this is a caveat, not a bug, but the Voynich/gibberish comparison is not line-shape matched.

B4. **Alphabet mismatch.** Gibberish is Latin-letter text (`norm_word`, NFD alpha) while Voynich is recoded to CUVA units (`recode(w,"cuva")`); the vowel sets differ (`"oayeCSEU"` for Voynich, the `VOW` set for others). Excess values in bits are not directly comparable across alphabets.

B5. **Voynich chunk structure (corrects my earlier reading).** A: chunks of 45 lines at step 39 overlap by 6 lines (13%); the 38 chunks cover 1488 of 1505 lines. B: step 62 > 45, so chunks do not overlap; 17-line gaps; the 38 chunks cover 1710 of 2365 lines. Overlap inflates z only; it does not change the excess point estimates. The chunk-based Voynich z-values (39, 73) are therefore somewhat optimistic in A.

B6. **One document dropped from per-writer, kept in pooled.** Per-writer loop (`a15_gibberish_edge.py` ~line 78-82) skips files with < 80 adjacent pairs; DC_24 (79 words) is excluded from per-writer (37 writers) but included in the pooled estimate (38 files, 8358 pairs). Effect on the pooled number is small (own pooled excess with 37 files: 0.0122 vs 0.0114 with 38), but the "38 samples" label in `figs.py` and the "37" in JSON refer to different sets.

B7. **Silent token loss in `read_lines`.** The manifest counts 10,045 tokens; raw whitespace split gives 10,095; after normalisation and the >= 3-word line filter, 9,860 words remain. 172 words in 115 short lines (< 3 words) are dropped without a log line. Manifest line count (1,802) also does not reconcile with my 1,617 non-empty lines (+135 empty = 1,752). Not a bias in the estimator, but the reported word and line counts in `figs.py` / NOTES are not the manifest's.

B8. **One file = one writer is not verified.** `external/gaskell_bowern_2022/README.md` says 42 volunteers; manifest lists 38 files; `results/metadata.csv` has group labels but the README states full metadata is not provided per participant. The per-writer analysis treats files as writers; the true writer count and any file-to-writer mapping are unknown from repo sources.

B9. **Sign tests and z-values use Monte Carlo baselines.** Per-writer 60 shuffles in the script (200 in my run); pooled 200. The pooled excess z-value depends on the shuffle SD, which the script computes over 200 draws. Seeds differ across runs (script seed 21 vs my 12345 / 99 / 7); pooled excess differs by ~0.001 across seeds, which is sampling noise, not a bug.

## (C) Verified-correct items

C1. **Estimator matches the code.** `lev1` (from `a01_basic_stats.py`, lines 26-40) and `mi_counts` (from `a08_boundary.py`, lines 24-27, `sum c/n * log2(c*n/(a[x] b[y]))`) are correct as read. Pair counts `(a[-1], b[0])` per line and the per-line `random.sample(ln, len(ln))` shuffle are as described. Replaying the script's exact RNG sequence (seed 21) reproduces the saved JSON exactly:
   - gibberish pooled: n_pairs 8358, edge_mi 0.08799426, shuf 0.07662303, excess 0.01137123, z 2.778072, cv_diff 0.01713159.
   - per-writer (nshuf 60, script order): n = 37, cv_pos = 22, mi_pos = 28.

C2. **Voynich A/B matched excess reproduces.** `gibberish_voynich.py` (copied chunking, `recode(w,"cuva")`, `is_clean`, `[:6]`, 45-line chunks, 38 chunks):
   - A: n_pairs 7683 (= JSON), edge_mi 0.186836 (= JSON), shuffled 0.059275 (JSON 0.059204), excess 0.127561 (JSON 0.127632), z 40.6 (JSON 39.2); own-seed pooled excess 0.127038.
   - B: n_pairs 8338 (= JSON), edge_mi 0.264878 (= JSON), excess 0.216863 (JSON 0.216523), z 76.3 (JSON 73.1). Shuffle-SD over seeds ~0.003.
   - Differences from JSON are shuffle-seed noise only.

C3. **Decomposition identity holds numerically.** Pooled MI - writer-weighted MI equals I(X;W)+I(Y;W)-I(XY;W) (exact, |diff| 2.7e-15) for gibberish and Voynich.

C4. **Position-null robustness (gibberish).** Null keeping first and last word of each line fixed (interior-only shuffle): per-writer pair-weighted excess +0.0684 (within-line null +0.0605), positive 30/37; pooled excess +0.0100 (vs +0.0122). The composition mismatch between observed pairs and uniform-position shuffles does not drive the result.

C5. **Word counts (own parse).** 38 files, 10,095 raw tokens, 9,860 kept words (after line filter), 1,502 kept lines, 1,617 non-empty lines (see B7).

## Summary of severity

- A1 (NOTES.md interpretation) is the only confirmed defect; it is an overstatement of a numerical result, not a coding error.
- B1 (pooling mixing term) is the main methodological issue: it shifts the pooled excess by 0.04-0.05 bits in both corpora, in opposite directions.
- The estimator's arithmetic is correct and reproduces saved outputs exactly.

VERDICT: defects listed in (A)
