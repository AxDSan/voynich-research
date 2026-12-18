# Working notes (lead investigator) — key numbers so far

All numbers from scripts in `analysis/` on ZL3b (IVTFF 2.0), paragraph text unless stated. JSON in `analysis/out/`.

## Corpus
- ZL3b: 5,385 loci, 227 pages, 39,026 tokens (commas as spaces), 8,297 types; paragraph tokens ~34.9k; A 11.2k, B 23.1k.
- Scribes (Davis) from ZL `$H`: 1 = A herbal+pharma; 2 = herbal B, bio, text; 3 = stars(+f94-95 herbal B); 4 = astro/zodiac; 5 = few herbal B.

## a01 basic stats (30k tokens)
- h2 (cond. char entropy incl. space): VMS EVA 2.12, bench 2.25, cuva 2.39; natural langs 3.10-3.31; Naibbe 2.08; self-citation 2.06.
- Word unigram entropy 10.14 bits; TTR .21; hapax share .68 (Naibbe .43, self-cit .53; Latin .60, Italian .64).
- rep1 (immediate repeat) 0.9%; near1 3.5% (nat langs 0.2-1.8%).

## a03/a12 positional
- par-initial first glyph: p 47%, t 23%, k 11%, f 4% (gallows 85%).
- line-initial enriched: s x4.8, y x4.8, t x3.6, d x2.2; depleted ch x0.22, a x0.07.
- line-final enriched: g x26, m x18. p/f present in 18.5% of words of first lines vs 1% elsewhere.
- CAUTION: 'gallows stripped -> ordinary word' is NOT special to paragraph-initial words (57% vs 79% for interior p-words). No evidence of added-prefix on ordinary words (agrees w/ Schwartz 2026).
- position 2 in line: ch/sh-initial 0.38-0.40 vs 0.28 later; position 1: 0.07.

## a04/a06 sections, scribes, bifolio
- 2-means on glyph-bigram page vectors = Currier A/B 98%.
- PERMANOVA R2: language .24, scribe .26, section .25, scribe+section .39.
- PC1 continuum: herbal A (-.3) -> pharma A (-.1) -> astro/zodiac (0) -> herbal B (+.1/.18) -> stars (.1-.29) -> bio (+.27).
- Bifolio is the production unit: herbal A Hellinger dist same-folio .493, conjugate leaf .508, other bifolio same quire .593, other quire .587 (perm p=2e-4); stars .272/.305/.369; bio .301/.308/.343.

## a05/a09 word order
- held-out word-bigram gain (bits/word): VMS .035 (A .014, B .027); Naibbe .015; self-cit .027; Latin .51, Italian .54, German verse .32, French .96, English KJV 1.5.
- char-LM (order 9, WB) order info, interior words only: VMS .47 (A .41, B .59); Naibbe .42; self-cit .18; German .95, Italian 1.17, Latin 1.35, Spanish 1.55, French 1.87, English 2.8.

## a08/a13 edge coupling (last glyph of word i -> first glyph of word i+1, same line)
- MI (shuffle corrected): all .20; A .14; B .25; d=2 .011; d=3 .007 -> strictly adjacent.
- reverse (first glyph -> next last glyph) .012.
- does NOT cross line breaks: A .001, B .014. P(q | prev y) within line .335 vs .083; across line break .168 vs .141.
- both words >=3 glyphs & uncertain spaces joined: all .12, A .066, B .15.
- best 2x2 class partition keeps 60% (B): finals {y,l,d,o} vs {r,iin,in,s,ir,m}; initials {o,ch,sh,y,a} vs {q,l,d,k,t,r,s,p,f}. P(init in C-class | final in {y,l,d,o}) = .57 vs .17.
- CV-like alternation across spaces: within word P(V|C)=.92, P(V|V)=.30-.39; across spaces P(Vinit|Cfin)=.62 (A) / .75 (B), P(Vinit|Vfin)=.43/.41. Natural languages: diff -0.05..+0.11.

## a15 human gibberish (Gaskell & Bowern, 38 writers, 9.9k words)
- edge MI excess +0.011 bits (z 2.8); CV diff +0.017. Voynich at same size/estimator: A +0.128, B +0.217. Naibbe +0.006, self-cit +0.012; Latin .015-.04, German .05, Spanish .06, English .12, French .14, Italian .14.
=> human gibberish does NOT show the edge coupling.

## a16 gap dependence (vms-spatial boxes; certain spaces; gap / page median box height)
- B edge MI by raw gap quintile: .456, .322, .207, .129, .072; widest 5%: .040. A: .265, .163, .063, .057, .046; widest 5%: -.009.
- after removing additive final-glyph, initial-glyph and page effects on gap (R2 .26-.30), words>=3: B sextiles .327,.215,.191,.170,.115,.098; A .158,.121,.068,.048,.032,.017.
- P(q|y)/P(q|~y) in B: 10.6, 4.5, 3.6, 2.8, 2.2, 2.0.
- coupling is edge-glyph level, not lexical: B narrow tercile edge MI .34 vs word-identity (top250) .11.
- initial glyph vs preceding gap (B): after widest 5% gaps o- 48%; narrow: a/l/k continuations; line-initial is different again (y/d/s) -> line-start effect is not 'wide gap' effect (JSD .24-.27).
- CAVEAT: transcriber bias possible at the narrowest gaps; decline continues among clearly separated words.
- a17: re-tokenising by gap (merging narrow gaps) gives NO word-order gain (bigram gain ~0), hapax .8-.9.

## a10 vertical copying
- position-matched baseline: similarity ratio dl=1 ~1.5 flat over dp (no peak at dp=0); dl=2-4 ~1.4; same page other paragraph 1.2. Self-citation generator (own lines): 1.9 flat + small peak 2.2-2.3 at dp=-1..0. Natural prose 1.05-1.3; Kalevala ~3.

## a11 plant cross-reference
- 13 herbal<->pharma/herbal 'same plant' pairs (ZL comments): mean percentile of lexical overlap .33 (chance .5), p=.98; 3 certain pairs .21. No label hits above baseline. => no semantic link detected.

## B1/B2 blind Naibbe-family attack (segmenter + EM with fixed language bigram LM)
- stage-1 segmentation accuracy on Naibbe: 97.6% tokens.
- Naibbe (Latin, published tables) vs Latin LM: letter accuracy 92.3%, gain(real - line-shuffled) +.316 bits/token. Relabelled tables 92.7%, 93.0% (gain .33). Italian Dante relabelled 96.1% (gain .42). Wrong language LM: acc 34-48%, gain .24-.25.
- Naibbe-XL with Voynich-B's own affix strings, Latin: B-size (22.5k words) T=6: 89% (gain .30); T=12: 86% (.28); T=20: 82% (.29). A-size (11k): T=6 82% (.27); T=12 37% (.17); T=20 54% (.21).
- Self-citation text: gain .016.
- Voynich A: gain .0125 (Latin), .027 (Italian); Voynich B: .058 (Latin), .073 (Italian).
- b3 model-free affix MI is NOT discriminating (Voynich within-word prefix-suffix MI .23-.42 like Naibbe .36-.38).

## Literature anchors (2026 frontier)
- Rozanova & Temerev arXiv:2608.17096; Schwartz 2026 (bootloops.ai/voynich.pdf); Zhang & Sheng arXiv:2610.34499; Parisel 2026; Timm 2026.
- Open item named by all: edge-glyph coupling not reproduced by any generator; Schwartz: wide-table Naibbe-type ciphers 'no power' (1,370 trials). Our B1/B2 supplies that power.

## a16e/a16f/a18/a19 (added)
- a16e ink-to-ink gaps (Beinecke scans, vms-spatial ink product), words>=3: B quintiles .359,.199,.159,.106,.099; A .160,.104,.088,.074,.055. Same decline with an independent gap measurement.
- a16d page-bootstrap slope CIs (bits per box-height): A [-.60,-.37], B [-.87,-.70], scribe1 [-.60,-.35], scribe2 [-.89,-.60], scribe3 [-.98,-.79]. (bootstrap MI levels biased up; use point estimates + slope CI.) Among gaps >= 0.5 box heights: B terciles .134,.076,.060; A ~.03-.05 flat.
- a16f: 'split words' (concatenation attested as one word) are only 6-8% of pairs at narrowest gaps (chance 2%; uncertain spaces 20-25%). Excluding them: B non-joinable & >=3 glyphs .400,.279,.180,.109,.061; A .227,.126,.060,.034,.038. => gap dependence is NOT a split-word artefact.
- a18: local copy rate (word or edit-1 variant in previous 3 lines / same on other page) is flat across gap quartiles (A ~1.25, B exact 1.6-1.7). Wide gaps are not 'copy look-ups'.
- a19 DRAWING INTRUSIONS (<->): coupling across the drawing: A MI +.020 (z 1.0) vs ordinary same-n +.132±.038; B +.094 vs +.210±.057; pooled +.027 vs +.199±.025; CVdiff pooled +.080 vs +.350±.035. P(q|y) across intrusion .04 vs .29.
- a19b: post-intrusion words: y- 12.5% (A) / 19% (B) vs ordinary 3-4%; q- 1.5% / 7% vs 9-15%; k/t ~0; pre-intrusion words: y-final up (41.5% vs 30.5% A), r/l down, no line-final 'm' (2.5% vs 12-20% at line end). => intrusion = block boundary, distinct from line end.
- b4 partial: Latin Naibbe-XL attacked with WRONG language models still gains .16-.24 (Greek .198, English .161, German .17-.20); Voynich B vs Latin/Italian/French/German .055-.074.

## CORRECTIONS after independent review (analysis/REVIEW.md) -- these supersede statements above
- GIBBERISH: the pooled figure (+0.011) is NOT the right summary; pooling 38 writers cancels writer-specific habits. PER WRITER (a15b, 220 pairs/unit, 300 shuffles): human gibberish edge-MI excess +0.059 [.034,.085], 74% of writers positive; CV-alternation excess +0.015.
  Same unit size: Voynich scribe 1 +0.053 [.033,.077] (CV +0.167); scribe 2 +0.163 [.137,.193] (CV +0.368); scribe 3 +0.124 [.102,.145] (CV +0.310);
  Naibbe -0.000; self-citation +0.018; Latin .028-.031; German .041; Finnish .048; Spanish .054; Italian .085; French .097; English KJV .185 (CV: prose <= .125).
  => human gibberish DOES show edge coupling per writer, at scribe-1 level; mechanical generators do not. Voynich is distinctive in the strength of the CV-like class alternation and its tie to physical layout.
- a08 headline numbers include uncertain spaces as boundaries (A .141, B .253); with uncertain spaces joined: A .099, B .205; certain-only gap pairs: A .111, B .212.
- a09 I_order numbers: full-line shuffle .88 (A .65, B 1.00); interior-only (a09b) .47 (A .41, B .59). Paragraph-grouped folds lower I_order by ~.03.
- EM log-likelihoods are conditional on the observed role sequence (emissions normalised per role); only gains are reported.
- restart asymmetry (real arm 8 restarts vs 4 shuffled) can inflate Voynich gains by up to ~.01; fixed in code (symmetric) for later runs; conclusions conservative.
- Naibbe re-implementation now reshuffles the deck per line as the reference does (review A4).
- bifolio effect: robust for herbal A (page-level jackknife SE .0137 on difference .0853; within-quire permutation p ~5e-4); also stars (.305 vs .369) and bio (.308 vs .343) at pair level; absent in herbal B.
- a11 plant test: same-plant pages rank BELOW chance (mean percentile .33; two-sided p ~ .04).
- types: 8,297 with apostrophes dropped (8,338 kept).

## FINAL attack results (all in out/tables.md T6-T8; these supersede the b1/b4 numbers above)
- b1 final (review fixes applied): Naibbe Latin published 92.0% letters / +0.310; relabelled 93.5% / +0.331 and 92.8% / +0.326; Italian 96.1% / +0.412; wrong LM 39.5% / +0.240 and 42.5% / +0.233; self-citation +0.016; Voynich A +0.012 (Latin), +0.014 (Italian); B +0.052, +0.070.
- b4 (bigram, 20 LMs, real arm had one more restart): A +0.011..+0.034 (max Flemish); B +0.044 (Hebrew)..+0.087 (Esperanto). Known-answer right-model gains T=6: Latin .298, Italian .351, German .417, Greek .443, Turkish .437, Arabic .214, Hebrew .113; wrong-model ranges .05-.30 (Hebrew cipher .054-.076).
- b5 variants (bigram): 37 combinations per dialect; A -0.010..+0.027, B +0.015..+0.071; suffix-first always lower; controls plain +0.306 (swapped tokens +0.111), rtl +0.154, vowelless Latin only +0.026 => bigram model has no power on vowelless plaintext.
- b6 chained model: control 89.1% / +0.548 (plain model 38.7% / +0.114). Voynich B +0.211..+0.221, A +0.108..+0.127, language-independent; b6b content-free surrogate B +0.172..+0.175, A +0.092..+0.095 => the chained score is the edge coupling, not letters.
- b7 per scribe (bigram, 8 LMs): scribe1 herbal .011-.027, pharma .003-.018; scribe2 bio .048-.083, other .018-.027; scribe3 stars .026-.044.
- b8 trigram: Hebrew cipher T=6/12/20 +0.492/+0.470/+0.443 (93.9/93.6/92.0% letters), A-size +0.441 (91.7%); Arabic +0.527 (90.8%), T=12 +0.533 (92.9%); Latin +0.504 (94.9%), T=12 +0.498 (95.5%); wrong models .065-.261. Voynich B: Hebrew .105, Arabic .072, Latin .090, Italian .096, German .108; A: .055/.053/.044/.050/.053.
- b8b vowelless (trigram): Latin +0.136 (94.3%), Italian +0.254 (94.6%), German +0.375 (92.6%); Voynich B .061/.082/.079; A .035/.042/.035. Surrogate B under trigram: Hebrew .062, German .070, Latin .072, Italian .082, Arabic .066.
- b9 content-free edge-coupled surrogate (bigram, equal budgets, 8 LMs): surrogate B .024-.063 vs real B .044-.087; surrogate A -.003..+.013 vs real A .009-.028.
- c1 glyph-level substitution, dictionary hits: known answers 67.8-87.4%; Voynich A 11.5-33.4% (surrogate 11.4-28.4%); Voynich B 14.5-23.7% (surrogate 5.6-22.5%); c1b four more B surrogates: Latin 6.9-20.5, English 12.8-25.2, Italian 12.2-16.4, Arabic 19.4-23.6, Turkish 5.0-11.2, German 13.1-19.9.
- scratch_linebreak.py (current code): across-line edge MI A +0.001, B +0.014.

## FOLLOW-UP EXPERIMENTS E1-E6 (10 Nov; tables T9-T13; figs 09-11) -- includes a CORRECTION of the gap result
- CORRECTION (E6, e6_link_strength.py): MI by gap fifth falls 6x, but about half of that is the glyph mix changing with the gap (wide gaps precede o-/ch-/sh-words: B first-glyph share of 'o' 14% closest fifth -> 41% widest). One association table with context-specific first-glyph distributions implies MI B .296,.243,.216,.169,.109 (measured .480,.300,.217,.120,.073); A .142,.116,.086,.076,.067 (measured .269,.172,.066,.047,.045).
- E6 strength of the link (lambda; 1 = average within line; page bootstrap 200): A fifths 1.46,1.27,1.02,.95,.81; uncertain 1.40; drawing .42 [-.03,.76]; line break .14 [-.01,.25]; dip .93 [.54,1.14]; drop .89. B fifths 1.36,1.15,1.01,.79,.67; uncertain 1.39; drawing .33 [-.03,.56]; line break .09 [-.01,.18]; dip .49 [.36,.63]; drop .93 [.73,1.14]. Scribe 2 dip .46 [.29,.63] / drop .92; scribe 3 dip .48 [.25,.65] / drop 1.04. Ridge sensitivity (0.2 / 2 / 10): closest/widest ratio A 1.72 / 1.80 / 2.06, B 1.89 / 1.97 / 2.15.
- Two-class rule log odds ratio by gap fifth: A 1.71,1.18,.89,.85,.84; B 3.02,2.44,2.19,1.58,1.32.
- E3 (e3_decay_law.py, gap-banded first-glyph marginals in every model): held-out gain of exponential decay over constant association: A +.001 [-.000,+.003]; B +.011 [+.008,+.013]; scribe1 -.006 [-.016,+.001]; scribe2 +.008 [+.005,+.011]; scribe3 +.008 [+.006,+.011]. The FIRST run of E3 used one marginal for all gaps and wrongly credited the decay model with +.04..+.10; superseded.
- E1 real handwriting (e1_medieval_baseline.py): PS101 8,423 pairs, 48 MSS; ICC of space rank by text position .195; rank after PREP .30, after Tironian et .35, after ADV .65. Mean PMI (Vulgate table) by gap fifth +.035,+.017,-.004,-.009,-.015; slope -.0127 [-.0261,+.0012]; without PREP pairs slope -.0041 [-.0115,+.0035]. GW 4,138 pairs: cross-fitted +.122,+.079,+.071,+.081,+.024, slope -.0194 [-.0396,-.0004]; without punctuation pairs -.0069 [-.0302,+.0151]; punctuation share by fifth 7,10,10,13,26%. Voynich same statistic: A +.167..+.027 slope -.0373 [-.0493,-.0258]; B +.374..+.042 slope -.0819 [-.0947,-.0697].
- E1b psalter ink steps: 492 up / 525 down (no word-level charge cycle in formal book hands); up-steps after PREP 3.5% vs 3.4% elsewhere. Not usable as a dip control. GW images are microfilm (saturated).
- E2 pen dips (e2a/e2b): 33,537 units measured; 31,709 paragraph words with residual; increments skew +.357 [+.282,+.436]; jumps >3 SD 443 up / 242 down; 1,062 dips / 692 drops among 27,224 positions; dips at line starts 6.0% vs 3.7% within line. B: 523 dip pairs mean PMI -.006 vs +.212 others; gap-stratified effect -.198 [-.260,-.134]; drops -.028 [-.127,+.069]; MI of dip pairs +.039 vs gap-matched +.188 +/- .035; thresholds 1.5/2/2.5/3 SD: -.170/-.198/-.222/-.363; type means removed -.215; pair's own words left out -.023 [-.098,+.049] (does NOT confirm; attributed to low power, unproven); event-time profile .18,.19,.16,.19 | -.006 | .24,.28,.18,.23; driest third of dips PMI -.115 vs +.070,+.028; q after y-final 33.7% (dip) vs 34.5%; q after other 20.7% (dip) vs 8.4%. A: no effect (+.005 [-.090,+.097]).
- E4 zodiac labels: 298 labels, 263 distinct, 237 once; cross-sign positional alignment z -0.4 (full pages), +1.5 (half pages); neighbour similarity z +0.6; exact cross-page match 2.3% vs 9.5% for running text of the same pages; numeral controls z +3.5..+20.5.
- E5 reach of the link (B closest 40% of gaps): I(x; first glyph) .378; I(x; second glyph | first) .021; I(x; prefix qo/q/o/none) .140; I(x; first glyph of stem) .215. A: .198 / .040 / .028 / .145.
- New reading considered and judged unlikely: language written as spoken with juncture effects blocked by pause. Not excluded: first-glyph alternation (k~ch, t~sh) as mutation.
