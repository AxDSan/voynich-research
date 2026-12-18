# Review: IVTFF parser and tokeniser (analysis/voynich.py)

Scope: `analysis/voynich.py` lines 24-250 (regexes, `Locus`, `clean_text`, `parse_ivtff`, `words_of`, `is_clean`, `paragraphs`), checked against `data/translit/ZL3b-n.txt` and `data/translit/IVTFF_format.pdf`. Method: an independent raw reader (`review/parser_raw_scan.py`) that re-implements tokenisation, breaks, page and locus variables, and tags without importing the parser logic; a cross-check harness (`review/parser_check.py`); targeted checks (`review/parser_extra.py`); and perturbation runs (`review/parser_perturb.py`) on copies of the transliteration in `review/`. No file under `analysis/` or `data/` was touched.

## (A) Confirmed bugs

### A1. Apostrophe silently deleted; the code comment is factually wrong and the deletion changes the reported type count
- Location: `analysis/voynich.py:105` `text = text.replace("'", "")  # EVA apostrophe = plume modifier, extremely rare`.
- Problem: the character is not in the transliteration grammar as I read it in IVTFF Table 10 (spec lines I read, 1-676). The parser drops it without a warning, and the comment says it is "extremely rare". The corpus contradicts that.
- Demonstration (`parser_raw_scan.py` S6, `parser_perturb.py` K0-K7):
  - 104 apostrophe characters in the cleaned locus text (S6); 106 raw in the file (C4).
  - 97 tokens contain an apostrophe, in 95 loci (K2). Examples: `e'a'iin`, `{c'y}`, `qo'ky`.
  - Replacing `'` with `#` and parsing: the token stream is identical to the base stream once `#` is removed (K3 = True), and the loci structure matches (K1 = True).
  - Types with the apostrophe kept: 8,338. Types after deletion (base, the published figure): 8,297 (K4, K5). So 41 types merge, and all 41 collide with an existing apostrophe-free type (K6).
- Impact: the published type count 8,297 (NOTES.md line 6, and the ZL3b corpus line) depends on this silent deletion. The 39,026 token count is unaffected. The comment's "extremely rare" claim is contradicted (97 tokens, 2.5 per thousand tokens, 95 loci).
- Fix direction (not applied, read-only task): either keep `'` as a glyph under its own symbol, or raise on unknown characters and record the decision. Either way, the comment must be corrected and the 8,297 figure should be qualified.

## (B) Methodological weaknesses and caveats

### B1. First-alternative convention for `[a:b]` readings changes tokens and types
- Location: `analysis/voynich.py:29` `ALT_RE`, applied in `clean_text` (lines 88-109). The parser keeps the first alternative.
- Demonstration (`parser_perturb.py` L1-L5): the file has 817 bracket groups in the cleaned text (C1; 838 groups in the raw file, the difference is inside comments/tags [INFERENCE]). Reversing the order of alternatives changes 809 of 39,026 tokens (L2). Types go from 8,297 to 8,313, with 381 base-only and 397 rev-only (L3). The token count is unchanged (L1).
- Impact: any type-level claim (types, hapax, type-token ratio, bench/CUVA class counts) depends on the choice. The choice is documented in the docstring, but no sensitivity figure is published. Recommend reporting both.

### B2. Unmarked P-loci are grouped as paragraphs
- Location: `analysis/voynich.py:229-243` `paragraphs()`. A group is opened on a page change (line 235) and closed only on `par_end` (line 240), so the tail group is kept whether or not it is marker-delimited.
- Demonstration (`parser_extra.py` F9-F11): 13 P-loci on two pages are not inside any `<%>`/`<$>` pair. They are f68r1 loci 5-7 (3 raw tokens) and f84v loci 42-51 (11 raw tokens). They are included in the paragraph set, which therefore has 742 groups, two more than the 740 `<%>` markers (F1, F3, F4).
- Impact: 14 raw tokens out of 35,075 (0.04%). Clean-filter effect not computed separately. Negligible for rounded claims, but the paragraph count (742) differs from the marker count (740).

### B3. Two token definitions in NOTES.md
- NOTES.md line 6 gives corpus tokens 39,026 (all tokens, including those with `?` or `*`). Its paragraph figure (~34.9k; A 11.2k; B 23.1k) excludes `?`/`*` tokens. Measured: 34,863 paragraph tokens after the clean filter (A 11,231; B 23,084; `?` 548). Without the clean filter: 35,075 (A 11,337; B 23,188; `?` 550). The two definitions are mixed in one paragraph of NOTES without labelling. Reproduces NOTES, but the label should say "clean".

### B4. Unknown-glyph filter drops 308 tokens and high-ASCII placeholders are counted as content
- `words_of(clean=True)` / `is_clean` (`analysis/voynich.py:213-214, 225-226`) drop any token with `?` or `*`. Measured: 308 tokens dropped of 39,026 (0.8%), leaving 38,718 tokens and 8,048 types (`parser_check.py` A3). Of the 308, 43 tokens are made only of `?`/`*`.
- `*` comes from `@ddd;` high-ASCII glyphs (`HIGH_RE`, line 28), mapped to `RARE`. The 174 `*` characters in tokens are therefore glyph placeholders that the unclean view counts as content.

### B5. Uppercase letter silently lowercased
- `analysis/voynich.py:108` `text = text.lower()`. The comment says uppercase marks ligature connection. The only uppercase letter in locus text is `I` at ZL3b-n.txt line 2521 (`<f57v.3,+Cc>` ... `y.I.@172;`), outside any `{}` ligature (raw scan C2: 0 inside braces). It becomes a standalone token `i`. Impact: 1 token. The spec reading for uppercase is not verified here.

### B6. Comma convention
- `clean_text` maps `,` to a word break by default (`uncertain_as_space=True`, lines 106 and 112). Measured: 2,748 commas. With commas glued (`uncertain_as_space=False`): 36,278 tokens and 9,378 types (`parser_check.py` A4), versus 39,026 and 8,297 for the default. The default is what NOTES.md states ("commas as spaces"). Every token-count claim should carry this qualifier.

### B7. Lang=? and chand=? loci
- 30 pages have no `$L` in the page header (raw scan P6 MISSING 30). They yield 755 loci with lang=`?` and 3,336 tokens (G1, G6, G7). The lang-split claims exclude them. `chand=?` has 2,087 loci (P5). Caveat for any scribe/hand or language split.

### B8. Dead code
- `parse_ivtff` contains an unused `pending` variable (`analysis/voynich.py`, `parse_ivtff`, lines 112-161). No numerical effect.

### B9. Not examined
- `folio_number` (line 64-66) returns 86 for `fRos`, and `section_of` (lines 69-86) uses `n >= 103` for the star section. Neither was checked against the spec folio ranges. Claims that depend on section labels should be checked separately.

## (C) Verified-correct items (independent re-computation)

- Locus count 5,385 and page count 227: raw scan P0/P1 and parser agree (A1 in `parser_check.py`).
- Token count 39,026, types 8,297 under default settings: raw scan P4 and parser (A2).
- Tokenisation: independent reimplementation mismatches 0 of 5,385 loci (B1); 0 mismatches for the comma-glued variant (B2).
- Break markers: 764 raw = 764 recorded = 764 independent; 0 lost (S13, B3).
- Page, number, lang, hand, chand per locus: 0 mismatches of 5,385 (G1). Distributions: lang A 1,821 / B 2,809 / ? 755; hand 1 1,754 / 2 1,371 / 3 1,221 / 4 894 / 5 145; chand 1 1,149 / 2 1,221 / 3 348 / 4 161 / 5 61 / X 283 / Y 75 / ? 2,087 (P5, G2).
- Locus/page structure: 8,510 physical lines = 8,510 logical lines; 0 continuation lines joined; 0 unrecognised data lines (S0-S2). 0 separator adjacent to `<->` or `<~>` (S3); 0 double separators (S4); 0 edge separators (S5).
- Tags: 2 in the file (`H=2`, `H=3`, both on f115r, T1); 0 violations of the spec rules I checked (T2-T4); 0 overrides and 0 tags for absent variables (G4, G5). The `$H=@` page f115r yields 45 loci with hands 2 (12) and 3 (33) and no hand=`?`.
- Character inventory after removing comments and tags: `,` 2,748; `.` 30,129; `:` 820; `?` 308; `[` 817; `]` 817; `{` 446; `}` 446; no digits in tokens (D3); no alias characters in tokens (D2). ALIAS: 20 keys, 20 distinct outputs (D1).
- Cuva round trip: decode(recode(w)) equals w for all 8,297 types (E1). Glyph segmentation covering failures: 0 (E2).
- Paragraph markers: 740 `<%>` and 740 `<$>`, all on P-loci (F2); markers balanced, 0 nested, 0 orphan, 0 open at page end (F8); 0 paragraphs span pages (F5). P-loci: 4,130 loci, all assigned to paragraphs (F1). Paragraph tokens raw 35,075 (F6, F12); clean 34,863 (F13, F14, M1).
- Paragraph language split: clean A 11,231 / B 23,084 / ? 548 (M1); raw A 11,337 / B 23,188 / ? 550 (M2). These reproduce NOTES.md (~34.9k; A 11.2k; B 23.1k) under the clean filter.
- Apostrophe-free tokenisation: apostrophe removal is identical in structure to the hash-substitution run (K1, K3 = True).
- Locator counts: `@` 1,001; `+` 3,913; `=` 78; `*` 57; `&` 325; `~` 10; `/` 1 (S11). Every page's first locus is `@` (S12).
- Bracket convention: of 838 raw `[..]` groups, 817 have first and last alternatives differing (L5). The parser keeps the first alternative, consistent with the code comment at `clean_text`. The 21 non-differing groups are not separately listed; I did not verify them against the spec.

## Limits of this review
- The reading of the spec's Table 10 and the status of the apostrophe and uppercase `I` rest on the spec lines I read (1-676 of 1061). Lines 677-1061 were not read.
- NOTES.md was checked only for the corpus and paragraph figures, not for claims derived from them.

VERDICT: defects listed in (A)
