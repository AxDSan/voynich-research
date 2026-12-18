# Review: bifolio area (a06_bifolio_order.py, a11_plant_crossref.py)

Scripts run (read-only, own scripts only): `review/bifolio_headers.py`, `bifolio_categories.py`, `bifolio_a06.py`, `bifolio_plant.py`. All runs used `OMP/OPENBLAS/MKL_NUM_THREADS=1`. No file under `analysis/` or `data/` was modified; background jobs untouched.

## (A) Confirmed bugs

**A1. a06 treats two pages of unknown language as the same language (None == None).**
- `analysis/a06_bifolio_order.py:43`: `if a["sec"] != b["sec"] or a.get("lang") != b.get("lang"): continue`. Pages whose loci all carry `$L`-language `?` never get a `"lang"` key (line 35 sets it only when `l.lang != "?"`), so `a.get("lang")` is `None` for both pages and the pair is kept.
- Demonstration (`bifolio_a06.py`, section B): 132 of the 2319 included pairs have both pages of unknown language: same-folio 31, same-bifolio 26, other-quire 75, same-quire 0. 24 unknown-language pages have >= 80 clean words and enter the analysis: f57v, f67r1, f67r2, f68r2, f68r3, f68v1, f68v2, f68v3, f69r, f69v, f70r1, f70r2, f70v1, f70v2, f71r, f71v, f72r1, f72r2, f72r3, f72v1, f72v2, f72v3, f73r, f73v.
- Effect on the pooled ALL row of `analysis/out/a06_bifolio.json`:
  - as coded: same-folio 0.4218 (n=97), same-bifolio 0.4316 (n=148), same-quire 0.4139 (n=513), other-quire 0.5681 (n=1561)
  - known-language pairs only: same-folio 0.3989 (n=66), same-bifolio 0.4177 (n=122), same-quire 0.4139 (n=513), other-quire 0.5712 (n=1486)
- Impact: the pooled ALL row and the `('astro-cosmo', None)` / `('zodiac', None)` groups in the JSON are contaminated. The herbal/A numbers that NOTES.md cites contain no unknown-language pages, so the cited headline is unchanged. Severity: low for published numbers, but the code does not implement its stated same-language intent.
- Fix to consider (not applied): skip when `a.get("lang") is None or b.get("lang") is None`, or require equal non-None language.

## (B) Methodological weaknesses / caveats

**B1. Pair-level permutation p-value is pseudo-replicated (a06 lines 68-77).** The herbal/A same-bifolio (n=32) and same-quire (n=101) pairs involve only 51 pages, each page in many pairs; shuffling pair labels treats pairs as exchangeable.
- a06-style pair-label permutation (5000): obs +0.0853, p = 0.0002. Reproduced in `bifolio_a06.py` section I.
- Page-level jackknife of the difference (same-quire minus same-bifolio), 51 pages: +0.0853, SE = 0.0137, i.e. about 6.2 SE.
- Within-quire permutation of bifolio labels among herbal/A pages (2000 draws, keeps quire and folio fixed): null mean +0.0151, sd 0.0105, one-sided p = 0.0005 (resolution limit 1/2001).
- Conclusion: the herbal/A bifolio effect survives page-level inference. The reported p = 2e-4 is optimistic; the defensible figure is p ~ 5e-4.

**B2. The pooled "ALL" comparison reverses the herbal/A ordering (composition effect).** Pooled same-bifolio (0.4316) is higher than pooled same-quire (0.4139), i.e. conjugate leaves look *less* similar pooled. The herbal/A ordering is the opposite. 364 of the 513 pooled same-quire pairs come from bio/B (144 pairs) and stars/B (220 pairs), whose group means in the JSON are 0.343 and 0.369 (not independently recomputed); herbal/A same-quire (101 pairs) is 0.593. Pooled means across sections with different baselines are not interpretable as a bifolio effect. Do not cite the ALL row as support.

**B3. The bifolio effect is specific to herbal/A.** From the saved JSON (not independently recomputed): herbal/B same-bifolio 0.4694 (n=23) vs same-quire 0.4655 (n=24), i.e. no effect. pharma/A has same-bifolio n=20 and same-quire n=24, too few to test. The stars/bio same-bifolio vs same-quire gaps (JSON: 0.305 vs 0.369 with n=22/220; 0.308 vs 0.343 with n=18/144) are in the saved output without p-values. NOTES.md's wording should be scoped to herbal/A.

**B4. Scribe/hand confound.** All 51 herbal/A pages have hand `1` (`bifolio_a06.py` section E), so hand cannot explain the herbal/A contrast. Not checked for other groups.

**B5. fRos bifolio assignment is an assumption.** The fRos header lacks `$F` (verified: only `fRos` among 227 pages), so a06 gives it folio `"Ros"` (line 34 regex) and bifolio `(N,1)` from `$B`. Its physical leaf relation to f85/f86 is inferred, not read from the header. [INFERENCE] It can enter same-bifolio pairs with f85/f86 pages.

**B6. a11 one-sided p hides a nominal below-chance result.** NOTES.md reports "mean percentile .33, p=.98". The one-sided p is correct for the stated direction (null >= obs). But the observed mean 0.334 is about 2.1 SD below 0.5 (SD of the mean of 13 uniforms = 0.080). Two-sided p = 0.037 under both nulls (independent uniform, and pool-redraw). True same-plant herbal pages rank lower than chance on average, which the one-sided statement does not convey.

**B7. a11 headline depends on 3 'certain' pairs and on external identifications.** The certain-only mean is 0.2088 (n=3: f1v, f23r, f47v). It rests on identifications recorded in the ZL comments (Petersen/FSG/Stolfi/Landini), which I did not verify. The highest percentiles (0.92 for f90v1, 0.78 for f90v2) both use the same reference page f100r, and both pairs are tentative.

**B8. Shared reference pages.** Reference pages are reused: f102r2 4x, f102r1 2x, f100r 2x; f102v1, f95r2, f89v2, f89v1, f99r once each (8 distinct). a11 treats the 13 percentiles as independent. The pool-redraw null, which keeps the per-reference pool structure, gives the same p, so the effect on p is small. The cluster mean over the 8 distinct references is 0.3297.

**B9. Ties and resolution.** No ties occur at the observed scores (each pair's score is unique in its pool; ties_incl_self = 1 for all 13), so the first-occurrence rank convention in the a11 pair loop does not bias the rank here. Pool sizes differ: lang A pools have 95 candidates, lang B pools 31-32 (f39r 31; f48r, f48v 32), so percentiles for B pairs are coarser (steps of about 1/31).

## (C) Verified-correct items (with my numbers)

- **Header categories (`bifolio_categories.py`)**: 227 pages with loci, 5385 loci, 0 pages with inconsistent `$Q`/`$B` across loci. Only `fRos` lacks a header variable (`$F`). Each `(Q,B)` holds a consistent letter pair (a/z, b/y, c/x, d/w, e/v, f/u); `(Q,F)` never maps to >1 bifolio. Category precedence (other-quire > same-folio > same-bifolio > same-quire) makes the four classes mutually exclusive by construction (a06 lines 46-52).
- **a06 pair counts and means (`bifolio_a06.py` A, reproduces `a06_bifolio.json` exactly)**: same-folio 97 / 0.4218; same-bifolio 148 / 0.4316; same-quire 513 / 0.4139; other-quire 1561 / 0.5681. Pair bookkeeping: 14706 total page pairs; 10911 excluded for section mismatch; 1476 for language mismatch; 2319 included.
- **a06 herbal/A group (`bifolio_a06.py` E-G)**: same-folio 16 / 0.4930; same-bifolio 32 / 0.5075; same-quire 101 / 0.5928; other-quire 1126 / 0.5869. Matches NOTES.md line 25 and the JSON.
- **Hellinger-style features**: my copy (cuva bigrams with ^/$, global count >= 40 key filter, row-normalised over kept keys, sqrt) gives the same means to 4 dp as a06; 188 keys kept; 172 pages with >= 80 clean words.
- **a11 percentiles (`bifolio_plant.py`)**: all 13 values reproduced exactly with the a11 convention pct = 1 - (rank - 0.5)/n: f1v .27895; f18v .10000; f19r .02632; f23r .11053; f32v .30000; f37v .31053; f39r .40323; f47v .23684; f48r .29688; f48v .17188; f90v2 .78421; f90v1 .92105; f96v .40526. Ranks 69, 86, 93, 85, 67, 66, 19, 73, 23, 27, 21, 8, 57 of n = 95, 95, 95, 95, 95, 95, 31, 95, 32, 32, 95, 95, 95.
- **a11 mean**: 0.33428 (matches JSON `mean_percentile` 0.33428153976753294). Certain-only mean 0.20877 (n=3); NOTES.md's ".21" is correct.
- **a11 p-value**: JSON p = 0.98172; my independent-uniform null (200k draws, seed 1) gives 0.9811, my pool-redraw null (100k) gives 0.9814. The 0.0006 gap is Monte-Carlo noise. Direction of the one-sided test is as coded (`null >= obs`).
- **a11 scoring**: idf = log(N/df) with N = 227 pages and vocabulary 7948 types; cosine-style normalisation identical to a11; candidate pool = herbal pages, same Currier language as h, excluding q, >= 30 words (verified by reproducing ranks).
- **Herbal/A jackknife SE** (`bifolio_a06.py` G): page-jackknife SE 0.0137 on difference +0.0853.

VERDICT: defects listed in (A)
