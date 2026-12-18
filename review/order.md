# Review: order (a05 cv_gain, a09 WBModel)

Scope: analysis/a05_word_order.py cv_gain (deleted-interpolation bigram, 10-fold), analysis/a09_charlm_order.py WBModel (Witten-Bell char n-gram, order 9). Scratch code: review/order_cvgain.py, order_wb_norm.py (+ .log), order_charlm_group.py (+ .log). All runs OMP/OPENBLAS/MKL threads = 1. No file under analysis/ or data/ was modified or re-run.

## (A) Confirmed bugs

A1. analysis/a05_word_order.py:58 and :64 (unseen-type denominator uses test+dev vocabulary). n_unseen_types = max(1, |vocab(test+dev) minus train vocab|) is an oracle: it reads test and dev tokens to decide how the unseen unigram mass D*V/N is split across types. The unigram is therefore not a valid model of unseen types. Demonstration (review/order_cvgain.py, d=1, seed 0): the oracle gives H_unigram = 10.117188 (matches JSON), implied nU ~ 935. With a fixed K instead: K=1 -> 8.678441; K=1000 -> 10.130593; K=10000 -> 10.614644. The absolute H_unigram in analysis/out/a05_word_order.json therefore depends on an arbitrary choice (up to about 1.9 bits/word across K). Gain is unaffected: gain = 0.035427 for K=1, 100, 1000, 10000 (exact). Mechanism: for OOV tokens pml = 0, so the per-token term is log2(1-lambda) plus the same -log2 p1 in both models, which cancels in the difference. Impact: absolute bits only; any claim that quotes an absolute unigram or bigram entropy from this JSON is oracle-dependent. The gain claims stand.

A2. analysis/a05_word_order.py:3-7 (docstring) is wrong on two counts. (i) It says 10-fold by line; the code folds by paragraph (units from v.paragraphs, L150-158; fold by raw index, L41-47). (ii) It says interpolated absolute-discount bigram; the bigram is Jelinek-Mercer with MLE pml = big[a][w]/cn (L73, mixing L87-94). The absolute discount D = 0.75 (L28) is used only in the unigram (L60-64). Documentation defect; no numerical effect.

A3. analysis/a09_charlm_order.py:86-98 (cv_bits) and a09b_interior.py: the 5-fold split is i % folds on the raw line index. Sibling lines of the same paragraph (707 paragraphs, 3953 lines) therefore land in train and test folds. This leaks paragraph vocabulary and repeated-phrase content into the test fold. Measured with the same WBModel (review/order_charlm_group.py, log order_charlm_group.log): line folds H_real = 15.221449 (matches a09 JSON 15.221448697 to 1e-6); paragraph-grouped folds H_real = 15.263983 (+0.042535 bits/word). I_order (H_lineShuf minus H_real) drops from 0.896134 to 0.868851 (-0.027283). So the headline line-level I_order is inflated by about 3 percent by sibling leakage. The effect is small in size but it is a real split defect, and it biases H_real downward, so the reported order effect is slightly too large.

## (B) Methodological caveats

B1. a05 sibling leakage (same mechanism as A3, for the bigram): paragraph-grouped (page-grouped) folds reduce the VMS-all gain from 0.035427 to 0.033615 (about 5 percent; about 0.0018 bits/word). Reported gains are not a leakage artefact in sign but are inflated by this amount.

B2. Control noise and significance. Page-shuffle and global-shuffle controls (JSON) range from -0.003446 (VMS-B-bio page) to +0.001717 (english_kjv page). Subset gains are small: VMS-A-herbal gain 0.010642 vs page control -0.002878 and global -0.003139; VMS-B-bio gain 0.016749. Single seed for the page control, and the global control uses the unseeded global random. No significance test or CI is reported, so differences below about 0.005 bits/word between subsets should not be interpreted.

B3. Shuffled-control seeding (a09 analyse, L101-113): H_line_shuf averages 2 unseeded runs. Reproducing with seeds 7 and 8 gives H_lineShuf 16.117583 vs JSON 16.104063 (difference 0.0135 bits/word from shuffle draw). I_order therefore carries about +/-0.01 bits/word of run-to-run noise. Seed the control in the script for reproducibility.

B4. a09 unseen test characters: one test token contains a character outside the training alphabet (unseen-char count = 1 in the independent run). It is scored with base mass 1/V where V = |alphabet| including BOS and EOS. This is a single token and a negligible effect, but the convention should be stated.

B5. a09 base mass on BOS (WBModel L53-65): the base mass 1/V includes BOS, which is never a target. Measured: bos_mass_mean 4.78e-07 (full), 5.69e-07 (fold0), max 5.89e-06. Excluding it changes H_real by +3.2e-6 bits/word. Negligible.

B6. NOTES.md:29 cites .47 (A .41, B .59). Those numbers are the a09b I_interior values (analysis/out/a09b_interior.json: VMS-all 0.474113, VMS-A 0.411822, VMS-B 0.594423), not the a09 I_order values (VMS-all 0.882615, VMS-A 0.650, VMS-B 1.004). NOTES.md:29 does not name the measure. The a09b measure is interior-only (first and last words fixed) and uses different n (32892 vs 34165). Naibbe: NOTES.md says .42, JSON a09b gives 0.414533, which rounds to .41. The other a09b-quoted values match (self-cit .18 from 0.176978; German .95 from 0.947716; Italian 1.17 from 1.168521; Latin 1.35 from 1.351843; Spanish 1.55 from 1.554112; French 1.87 from 1.873787; English 2.8 from 2.798675). Note also that a09 I_order (0.88) and a09b I_interior (0.47) differ by a factor of about 2 for VMS-all; NOTES must name which is used.

B7. a05 unigram floor: a model that assigns D*V/N to all unseen types is not normalised over the true type set. Normalisation holds only over the training vocabulary plus the oracle set, so H_unigram is not a true entropy. Covered by A1.

## (C) Verified-correct

C1. WBModel normalisation (review/order_wb_norm.py, verbatim copy of a09 WBModel): over 1001 contexts x 28 symbols (alphabet incl. BOS and EOS), max |sum(prob) - 1| = 5.551e-16 (full training set, worst context 'fyzooyrn') and 4.441e-16 (fold0 train, worst context 'edy lkedy'). Zero negative probabilities. Requirement (1e-9) met by about 7 orders of magnitude.

C2. Independent Witten-Bell cross-entropy (IndepWB, BOS in base mass, same line folds): H_real = 15.221448697474 bits/word, matching a09 JSON 15.221448697473697 to about 1e-12.

C3. Paragraph rebuild check (order_charlm_group.py): 707 paragraphs, 3953 lines (len>=2), 34165 words, matching a09 line set exactly.

C4. a05 replication: seed-0 page-level 10-fold d=1 gain 0.035427 (hu 10.117188, hb 10.081761) matches JSON 0.0354267. Seeds 1 and 2 give 0.036049 and 0.036443 (fold-assignment noise ~0.001).

C5. Gain K-invariance: for K = 1, 100, 1000, 10000 the d=1 gain is 0.035427 exactly (see A1).

C6. Unigram normalisation: seen mass (c-D)/N plus unseen mass D*V/N sums to 1 for any split of unseen mass across types (a05 L58-64 logic).

C7. Lambda: EM over 13 buckets with dev disjoint from train and test (a05 L41-47, L78-91); fold0 lambda = [0.0, 0.021, 0.014, 0.008, 0.058, 0.114, 0.099, 0.266, 0.168, 0.5, 0.5]. Bucket-0 lambda stays at 0 as set by L78-80. The EM does not see test data.

C8. NOTES.md:28 gains match analysis/out/a05_word_order.json to two decimals for every corpus listed (VMS .035, A .014, B .027, Naibbe .015, self-cit .027, Latin .51, Italian .54, German .32, French .96, KJV 1.5).

C9. a09 line control preserves line lengths (within-line permutation), so its denominator is valid.

VERDICT: defects listed in (A)
