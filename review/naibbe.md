# Review: `analysis/naibbe_tools.py` vs `external/naibbe/naibbe_v2.py`

Scripts (all new, under `review/`): `naibbe_static.py` (weights, tables, constants, clean probes, relabel invariance), `naibbe_replay.py` (seeded token-for-token replay), `naibbe_stats.py` (independent-seed distributional checks). All runs used `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`. No repo file was modified; no background job was touched.

## (A) Confirmed bugs / divergences

### A1. Deck persists across lines in `naibbe_tools`; the reference resets it per line (medium)
- Location: `analysis/naibbe_tools.py`, `Naibbe._card` (refills `self.deck` only when empty) together with `encrypt_line` and `encrypt`, which never reset `self.deck`. Reference: `external/naibbe/naibbe_v2.py:138` runs `deck = create_card_deck(use_78)` at the start of every `encrypt_naibbe` call, i.e. once per line (`__main__` block, `for line in fin:` loop, lines ~263-292).
- Effect: a 78-card deck spans about 2.3 lines (mean 33.8 cards per line on this corpus), so consecutive lines are not independent. The per-token marginal is unchanged; cross-line dependence and composition variance are changed.
- Replay (`naibbe_replay.py`, identical A/B RNG streams; `naibbe_tools` deck reset per line to match the reference): 0 mismatched lines in 12 configurations (2 corpora x relabel {None, 11} x 3 seed pairs), identical ciphertext and plaintext chunks. With the real persistent deck (`reset=False`, seeds 1/2): mismatch from line 4 on nathist (1061 of 1063 nonempty lines differ) and from line 1 on Dante (4500 of 4501). The two implementations are therefore not equivalent as shipped.
- Distributional evidence (`naibbe_stats.py`, 10 independent seeds, 55,640 lines and about 1.88M cards per implementation):
  - Lag-1 correlation of per-line alpha-count residual: **-0.367** (per seed -0.349 to -0.385) for `naibbe_tools` as shipped; **+0.0003** for `naibbe_tools` with per-line reset; **-0.0011** for the reference.
  - Corpus-level alpha share SD across seeds: **0.00001** (persistent) vs 0.00071 (reset) and 0.00067 (reference). The persistent deck pins corpus composition almost exactly to the weights.
  - Pooled per-table shares match 28/78, 14/78, 11/78, 11/78, 7/78, 7/78 to within 0.00001 (persistent) and within 0.00047 (reset / reference).
- Impact on published claims: point estimates of per-token quantities are unaffected in expectation (identical marginal). Anything that treats lines as i.i.d. (per-line bootstraps, line-level variance, significance tests, seed-to-seed spread of accuracies or gains) is affected. Which NOTES.md numbers are computed that way is [INFERENCE]: the scripts producing them were not checked. The module does not document whether persistence is intended; I report it as a divergence from the reference it is meant to reproduce.

### A2. `clean()` drops letters that the reference maps; latent, zero current impact (low)
- Location: `analysis/naibbe_tools.py`, `clean()`. It applies NFD and strips `Mn` marks, replaces only lowercase `æ→ae, œ→oe, ß→ss` before `.upper()`, then keeps only characters in `LETTERS`. So `ð Ð þ Þ ł Ł ø Ø Æ Œ` are dropped (uppercase `Æ`/`Œ` survive `.upper()` unchanged, then `.lower()` yields `æ`/`œ`, which are not in `LETTERS`). Reference: `external/naibbe/naibbe_v2.py`, `clean_line` (defined just after the `# === Full normalization` comment, ~line 226), maps all of them: `æ/Æ→ae, œ/Œ→oe, ð/Ð→d, þ/Þ→th, ł/Ł→l, ø/Ø→o, ß→ss`.
- Demonstration (`naibbe_static.py` probes; nt vs ref): `ÆGYPTUS` -> `gyptus` vs `aegyptus`; `Œuvre` -> `uvre` vs `oeuvre`; `ðuð` -> `u` vs `dud`; `þorn` -> `orn` vs `thorn`; `łódź` -> `odz` vs `lodz`; `ØrsTED` -> `rsted` vs `orsted`. Lowercase `æther`, `œuvre`, `ßa` and `WJK` agree.
- Current impact: none measured. On `nathist_book16.txt` (1641 lines) and all 38,492 lines of `divina_commedia.txt`, `clean` and `clean_line` agree on every line (0 differing lines). Neither corpus contains the affected code points (Dante's non-ASCII set is é è ù ò à ì ï ó ë ü ö ä È Ë Ï and `’ “ ” « » — ‘`). The Dante lines used by `b3_affix_mi.py` (4000:6200) are inside this check. A future corpus containing those characters would diverge silently.
- Note on the reference: `clean_line` keeps any `isalpha()` character after its replacements, while `clean` silently drops non-Latin letters. Not exercised by any corpus here; not tested further.

## (B) Methodological weaknesses / caveats

### B1. Forced final unigram inflates unigram share on line-based runs (low)
- Respacing forces a unigram on the last character of every line (`encrypt_line`, `i == len(text)-1` short-circuit; the reference's `respace_plaintext` does the same). Measured unigram-token fraction: nathist (1063 nonempty lines, seeds 1/2) **0.4840**; Dante first 6000 lines **0.4900**. On one 200,000-letter line the fraction is **0.47355** (nt) and **0.47349** (ref) against 17/36 = 0.47222 (se 0.00138). Per-line composition statistics should expect 17/36 only for interior positions.

### B2. Relabelling: correct permutation, but relabel-seed sensitivity is not characterised
- Relabelling is a within-column permutation of glyph strings (`load_tables`, using its own `random.Random(relabel_seed)`, so it does not disturb `self.rng`). Invariance verified (C). The spread of published relabel gains across relabel seeds was not analysed here.

### B3. Unambiguity exhaustion fallback is not counted directly
- After 10000 failed attempts both implementations keep the last attempt (`naibbe_tools` `encrypt_line` bigram loop; reference `encrypt_naibbe` bigram branch). I did not instrument exhaustion events. The independent check (C) found 0 ambiguous or unigram-colliding bigram outputs in about 130k bigrams. That would catch an exhausted, still-ambiguous attempt, but not an exhausted attempt that happens to be unambiguous. Exhaustion is not directly excluded; it is strongly improbable given the retry counts (about 8% rejection rate).

### B4. `naibbe_tools` rejection count is derived, not read
- `naibbe_tools` has no retry counter; the count was derived as `(cards - unigrams)/2 - bigrams` from a subclass card counter. The reference's `ambiguity_retries` is read directly. They agree exactly (C).

## (C) Verified-correct items (with numbers)

- **Weights.** `naibbe_tools.WEIGHTS` equals the reference `CARD_WEIGHTS[True]` (`naibbe_v2.py`, `USE_78_CARD_DECK=True`): alpha 28, beta1 14, beta2 11, beta3 11, gamma1 7, gamma2 7; sum 78; same order. Pooled empirical shares match w/78 (A1).
- **Table shape.** `external/naibbe/references/naibbe_tables.csv`: 414 entries, 18 columns (3 roles x 6 tables), 23 letters each; letter set `abcdefghilmnopqrstuvxyz` equals `naibbe_tools.LETTERS`. The reference alphabet has extra placeholders `j, k, w`; `clean` maps `J→I, K→C, W→UU` (`clean('jkw') = 'icuu'`), and reference `clean_line` does the same (confirmed by replay).
- **Glyph tables.** `naibbe_tools.load_tables()` vs reference `placeholder_to_glyph`: 0 mismatches over 414 entries.
- **Respacing constant.** Reference `RESPACING/36 = 0.4722222222222222` equals `naibbe_tools.Naibbe().respacing` (17/36). Respacing draw order matches the reference (replay: 0 mismatches).
- **Unambiguity constants.** `UNAMBIGUOUS=True`, `MAX_BIGRAM_RETRIES=10000` (reference, lines 41-42), matching the 10000 loop bound in `naibbe_tools`.
- **Token-for-token equivalence under identical RNG streams (per-line deck reset).** 12 configurations (nathist: all 1063 nonempty lines; Dante: first 6000 lines, 4501 nonempty; relabel None / 11; seed pairs (1,2), (3,4), (5,6)): 0 mismatched lines; matched tokens 34724 / 34742 / 34740 (nathist) and 83679 / 83780 / 83669 (Dante); plaintext chunks identical.
- **Rejection counts.** Retries, reference vs `naibbe_tools`, exactly equal in all 12 configurations: nathist published 1589 / 1532 / 1490; nathist relabel 11: 834 / 850 / 837; Dante published 3041 / 3068 / 2993; Dante relabel 11: 1726 / 1737 / 1783.
- **Unambiguity of produced bigrams.** Independent recount (catalog built from the CSV, not reference code): 0 bigram outputs that are unigram glyphs or have a catalog size other than 1, out of 17917 / 17899 / 17901 (nathist) and 42679 / 42578 / 42689 (Dante), published and relabelled.
- **Relabelling.** `naibbe_static.py`: same glyph-string set per (role, table) column before and after relabel (seeds 1, 11, 21); letters whose glyph changed 393, 393, 394 of 414 (about 0.95; ideal 22/23 = 0.957). Catalog statistics identical to the published tables: unigram_glyphs 137, distinct_strings 18935, ambiguous_strings 105, combos_in_ambiguous_strings 214, combos_equal_unigram 131, combos_rejected_total 333. Relabelled replay (seed 11) equals the reference once the reference catalog and unigram set are rebuilt from the relabelled glyphs: 0 mismatches.
- **Respacing on a long line.** 200,000 random letters: nt 131,023 tokens, unigram fraction 0.47355 (17/36 = 0.47222; diff +0.00133 = 0.96 se); chars in unigrams 0.31023 vs expected p/(2-p) = 0.30909. Reference on the same text: 131,018 tokens, unigram fraction 0.47349.
- **Per-table card shares.** Max |share - w/78|: 0.00047 (alpha) for `naibbe_tools` with reset; 0.00028 (alpha) for the reference; both over about 1.88M cards.
- **`clean` on the two example corpora.** 0 differing lines (A2).

The replay with the real persistent deck diverges from line 1 (Dante) or line 4 (nathist), as expected from A1; this is the divergence being reported, not a verification failure.

VERDICT: defects listed in (A)
