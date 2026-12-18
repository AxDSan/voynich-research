# EM decipherment review (area em)

Scope: analysis/b1_em.py, analysis/b1_naibbe_blind.py (attack, main), analysis/b4_multilang.py (run_attack), with analysis/b1_segment.py read for token construction. All checks ran from review/em_*.py with logs em_*.log. Nothing under analysis/ or data/ was edited; no analysis job was killed or re-run.

## (A) Confirmed bugs

**A1. Emission matrix is not normalised (b1_em.py:63-72 init_B, 74-81 normalise).**
- normalise() normalises each role block over that role's columns separately, so the rows of B sum over the full vocabulary to the number of roles (3.0 for U, P, S), not 1. init_B has the same property.
- Demonstration: tiny model (seed 0): every row of B sums to 3.0. The LL printed by estep is offset by -1.5486 bits/token relative to a normalised model. K=23 model (|V|=119, 566 tokens): offset -1.5835 bits/token. The offsets are close to -log2 3 = -1.585 but are not exactly equal; I did not isolate the source of the residual.
- Impact on claims: every absolute bits/token value written by EMDecipher (ll, ll_shuffled fields in b1_naibbe_blind.json and b4_multilang.json, and any NOTES.md number quoted as bits/token) is high by about 1.55 to 1.6 bits/token. gain = ll - ll_shuffled is unaffected: real and shuffled streams have identical role counts (C3), so the offset is the same constant in both arms and cancels. Decoded letters are also unaffected by construction, since the scale is the same for every state row and so cancels in gamma (derived from the formula, not separately run).

**A2. Restart budgets are asymmetric; the real arm gets more search (inflates gain upward).**
- b1_naibbe_blind.py:61 real arm restarts(n=n_restarts) (n_restarts=8); b1_naibbe_blind.py:64 shuffled arm n=max(2, n_restarts//2) (=4).
- b4_multilang.py:101 real arm n=n_restarts (5); b4_multilang.py:102 shuffled arm n=2.
- gain = best(real) - best(shuffled). More restarts on the real arm can only raise its best, so the gain is biased upward by the search-budget difference, not by structure.
- Demonstration (review/em_controls.log, synthetic Dante-plaintext cipher): real best-of-8 = -5.7567; shuffled best-of-8 = best-of-4 = -6.1207. Gain 8v8 = 8v4 = 4v4 = 0.3641. On this instance the bias is 0.000 because the best shuffled restart lies in the first four seeds. The shuffled spread here is small (about 0.05 bits/token), so the bias is small; a shuffled arm with a wider restart spread would show a nonzero effect. Effect for b4 (n=5 vs 2) was not measured.

## (B) Methodological caveats

**B1. Dante LM / cipher-plaintext overlap (b1_naibbe_blind.py:98-99 LM = dante[:half]; :113 cipher = raw[4000:6200]).**
- 1416 of 2200 cipher plaintext lines (64%) occur verbatim in the LM training half; 39,680 of 61,985 plaintext characters (64%).
- Measured effect (review/em_dante_effect.py, log em_dante_effect.log, same cipher, seed 0, 8 restarts): overlap LM: LL -5.85543, gain 0.42129, letter accuracy 0.961175. Disjoint LM (first 5406 of the 8536 Dante lines that share no line with the cipher plaintext, zero overlap): LL -5.85727, gain 0.41964, accuracy 0.960933.
- The published 96.1% and gain .42 are not materially inflated by the overlap (differences -0.00024 accuracy, -0.00165 gain). The overlap still means the Italian LM is not an independent model for this cipher, and the claim should be stated with the disjoint figure.

**B2. Reported accuracy is the accuracy of the best-LL restart, and the accuracy landscape is bimodal (review/em_acc2.py, log em_acc2.log).** Truth is not used for selection (attack selects by ll only), so the reported number is legitimate. But a low restart count can land in a bad basin and report a misleadingly low number.
- Oracle segmentation, 8 restarts (LL / acc): r0 -6.0361/0.0523; r1 -6.0215/0.0039; r2 -6.0225/0.0209; r3 -6.0208/0.0072; r4 -5.7650/0.9614; r5 -6.0236/0.0219; r6 -6.0167/0.0074; r7 -6.0188/0.0077. Selected by LL: r4, accuracy 0.9614. The earlier 0.0039 (2-restart run) is the bad basin.
- Segmenter, 8 restarts: r0 -5.7567/0.9479; r1 -5.7583/0.9446; r2 -5.9999/0.0225; r3 -5.9966/0.0056; r4 -5.9939/0.0079; r5 -5.7596/0.9472; r6 -5.9949/0.0094; r7 -5.7601/0.9427. Selected: r0, accuracy 0.9479.
- Good optima are 94 to 96%; bad optima are 0.4 to 5%, consistent with a permuted letter labelling at a worse optimum. Accuracy measures the labelling optimum as much as the segmentation. Note that LL values from oracle (16852 tokens) and Segmenter (16977 tokens) are per-token over different token counts and are not directly comparable.

**B3. Alignment by zip (b1_naibbe_blind.py attack, approx. lines 50-60).** attack zips lines, truth and decoded output positionally. tokens_from_words drops empty lines (`if seq:`), so the zip is correct only while every producer filters empty lines in the same way. Currently true; a silent misalignment would follow from any future change.

**B4. Pseudocount floor (b1_em.py:74-77, normalise floor=1e-3).** Every role column gets 1e-3 added before normalising; rare types receive a floor of mass regardless of evidence. Not quantified here.

**B5. b4 alphabet (b4_multilang.py:90, lm_for).** The alphabet comes from langs.alphabet(name), while the LM uses only the first half (lines 88-89). The alphabet is therefore computed from the full text, including the half used as plaintext in part 1. Earlier reading reported 99.9% letter coverage; not re-run here.

**B6. b4 design notes.** Truth accuracy is reported only for name == truth_lang (b4_multilang.py:104), so wrong-language gains are reported without accuracy. In the T=12 branch the LM set is restricted to the single language, so the wrong-language comparison is not run there.

## (C) Verified-correct items

**C1. Forward-backward and log-likelihood (review/em_fb_reference.py).** Independent log-space forward-backward plus brute-force path enumeration vs EMDecipher.estep.
- Tiny K=3, 5 seeds, 12 padded lines (Tpad=6, 39 to 48 tokens), with and without allowed mask, beta in {1.0, 0.5}: max |dLL| <= 4.4e-16 bits; max |dgamma| <= 3.0e-15; max |dlogP_brute| <= 3.6e-15.
- K=23, 30 lines, Tpad=40, 566 tokens, |V|=119: |dLL| <= 1.8e-15; max |dgamma| <= 1.2e-14.
- Tempering at beta=0.5 is included in these checks.

**C2. restarts selection (b1_em.py:148-159; review/em_restarts.py).** 3 synthetic seeds, K=4, n=6, iters=60: returned ll equals max(lls) (|diff| < 1e-12, argmax matches). ll equals estep(B).ll of the returned B exactly (diff 0.0); gamma equals estep gamma (max diff 0.0). Each restart's fit ll equals estep of its own B.

**C3. Shuffled control uses the same segmentation and equal token counts (b1_naibbe_blind.py:60-63; review/em_controls.py).** seg is built once and reused for both arms. Synthetic Dante cipher: ntok real 16977 = shuffled 16977; role counts equal (P 5802, S 5802, U 5373); type multiset equal.

**C4. Letter-accuracy scorer cannot be inflated by segmentation disagreement (reading + review/em_acc.py, em_acc2.py).** k = 1 if seg.analysis(w) is None else 2; zip clips the numerator to the shorter string; the denominator uses max(len(got), len(chunk)). Any segment-length mismatch therefore adds to the denominator without adding a match. Synthetic (600 lines, 11175 words, LM disjoint from the enciphered lines): Segmenter 0.9479 (best-LL), oracle 0.9614, constant 'e' on Segmenter tokens 0.1195 (floor), all-unigram 0.0252.

**C5. Segmenter type agreement with truth (em_acc.py).** 3174 of 3201 word types agree: 0.9916.

**C6. Reproduction of NOTES.md Dante claim (em_dante_effect.py).** Overlap arm: accuracy 0.961, gain 0.4213, matching the claimed 96.1% and .42.

VERDICT: defects listed in (A)
