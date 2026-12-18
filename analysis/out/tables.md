# Tables regenerated from analysis/out/*.json

### T1. Character and word statistics (first 30,000 paragraph words of each text)

| text | h2 (bits/char) | mean word length | type/token | hapax share of types | unigram word entropy | immediate repeats | adjacent edit-1 |
|---|---|---|---|---|---|---|---|
| VMS-eva-all | 2.12 | 4.95 | 0.210 | 0.68 | 10.14 | 0.90% | 3.48% |
| VMS-eva-A | 2.15 | 4.79 | 0.286 | 0.69 | 9.75 | 0.86% | 3.79% |
| VMS-eva-B | 2.00 | 5.09 | 0.207 | 0.68 | 9.79 | 0.84% | 3.18% |
| VMS-cuva-all | 2.39 | 4.00 | 0.210 | 0.68 | 10.14 | 0.90% | 4.80% |
| VMS-cuva-A | 2.46 | 3.76 | 0.286 | 0.69 | 9.75 | 0.86% | 5.50% |
| VMS-cuva-B | 2.24 | 4.15 | 0.207 | 0.68 | 9.79 | 0.84% | 4.22% |
| Naibbe cipher of Latin (Greshko's ciphertext) | 2.08 | 5.23 | 0.175 | 0.43 | 10.09 | 0.15% | 1.19% |
| self-citation generator (Timm & Schinner jar) | 2.06 | 4.69 | 0.153 | 0.53 | 9.65 | 0.88% | 4.45% |
| english kjv | 3.11 | 3.95 | 0.070 | 0.40 | 8.00 | 0.02% | 0.79% |
| finnish kalevala | 3.31 | 6.62 | 0.382 | 0.65 | 12.27 | 0.19% | 0.18% |
| french miserables1 | 3.25 | 4.23 | 0.171 | 0.60 | 9.33 | 0.09% | 1.46% |
| german faust | 3.19 | 4.76 | 0.207 | 0.64 | 9.87 | 0.19% | 0.54% |
| italian dante commedia | 3.15 | 3.92 | 0.197 | 0.63 | 9.71 | 0.03% | 1.82% |
| latin caesar bg | 3.30 | 6.10 | 0.254 | 0.60 | 10.94 | 0.00% | 0.24% |
| spanish quijote | 3.10 | 4.33 | 0.172 | 0.61 | 9.19 | 0.02% | 1.37% |

### T2. Information in word order (same page/line template for every text)

| text | held-out word-bigram gain (bits/word) | glyph-level order information, interior words (bits/word) |
|---|---|---|
| VMS-all | 0.035 | 0.474 |
| VMS-A | 0.014 | 0.412 |
| VMS-B | 0.027 | 0.594 |
| VMS-all (uncertain spaces joined) | n/a | 0.424 |
| Naibbe cipher of Latin (Greshko's ciphertext) | 0.015 | 0.415 |
| self-citation generator (Timm & Schinner jar) | 0.027 | 0.177 |
| english kjv | 1.513 | 2.799 |
| finnish kalevala | 1.577 | 2.676 |
| french miserables1 | 0.961 | 1.874 |
| german faust | 0.319 | 0.948 |
| italian dante commedia | 0.541 | 1.169 |
| latin caesar bg | 0.507 | 1.352 |
| spanish quijote | 0.718 | 1.554 |

### T3. Edge-glyph coupling per writer (38 units of ~220 adjacent word pairs each)

| text | MI(last glyph; next first glyph) above within-line shuffle, bits [95% CI] | units positive | class-alternation excess |
|---|---|---|---|
| english kjv | +0.185 [+0.149, +0.226] | 100% | +0.125 |
| Voynich scribe 2 (B) | +0.163 [+0.137, +0.193] | 100% | +0.368 |
| Voynich scribe 3 (B) | +0.124 [+0.102, +0.145] | 95% | +0.310 |
| french miserables1 | +0.097 [+0.075, +0.119] | 89% | +0.105 |
| italian dante commedia | +0.085 [+0.072, +0.099] | 100% | +0.087 |
| HUMAN GIBBERISH (per writer) | +0.059 [+0.034, +0.085] | 74% | +0.015 |
| spanish quijote | +0.054 [+0.034, +0.075] | 79% | +0.014 |
| Voynich scribe 1 (A) | +0.053 [+0.033, +0.077] | 82% | +0.167 |
| finnish kalevala | +0.048 [+0.033, +0.063] | 84% | +0.003 |
| german faust | +0.041 [+0.025, +0.055] | 74% | +0.094 |
| latin caesar bg | +0.031 [+0.015, +0.047] | 74% | -0.012 |
| la pliny nh xx-xxvii | +0.028 [+0.012, +0.042] | 68% | +0.033 |
| self-citation generator (Timm & Schinner jar) | +0.018 [+0.009, +0.029] | 71% | -0.002 |
| Naibbe cipher of Latin (Greshko's ciphertext) | -0.000 [-0.012, +0.013] | 50% | +0.000 |

### T4a. Edge coupling by physical gap, word rectangles (certain spaces, both words >= 3 glyphs; quintiles of gap / box height)

| subset | n pairs | quintile medians of gap | edge MI by quintile (bits) | slope 95% CI (bits per box height, page bootstrap) |
|---|---|---|---|---|
| A | 5686 | 0.23, 0.35, 0.44, 0.54, 0.69 | 0.229, 0.128, 0.048, 0.040, 0.031 | [-0.60, -0.37] |
| B | 14142 | 0.27, 0.40, 0.48, 0.58, 0.72 | 0.385, 0.271, 0.178, 0.091, 0.059 | [-0.87, -0.70] |
| scribe1 | 5240 | 0.23, 0.35, 0.43, 0.53, 0.68 | 0.234, 0.121, 0.052, 0.025, 0.044 | [-0.60, -0.35] |
| scribe2 | 6509 | 0.28, 0.40, 0.50, 0.60, 0.75 | 0.422, 0.265, 0.196, 0.094, 0.090 | [-0.89, -0.60] |
| scribe3 | 7549 | 0.26, 0.38, 0.48, 0.57, 0.70 | 0.391, 0.260, 0.165, 0.091, 0.036 | [-0.98, -0.79] |

### T4b. Same with ink-to-ink gaps measured on the Beinecke scans (gap / x-height)

| subset | quintile ranges | edge MI by quintile (bits) |
|---|---|---|
| A (words >= 3 glyphs) | -0.72 to 0.74, 0.74 to 0.99, 0.99 to 1.25, 1.25 to 1.65, 1.65 to 5.92 | 0.160, 0.104, 0.088, 0.074, 0.055 |
| B (words >= 3 glyphs) | -1.00 to 0.70, 0.70 to 0.94, 0.94 to 1.17, 1.17 to 1.48, 1.48 to 4.82 | 0.359, 0.199, 0.159, 0.106, 0.099 |

### T4c. Excluding pairs whose concatenation is an attested word ('split words')

| language | share of joinable pairs by gap quintile | edge MI, non-joinable pairs with both words >= 3 glyphs |
|---|---|---|
| A | 8.0%, 5.7%, 2.5%, 2.7%, 1.4% | 0.227, 0.126, 0.060, 0.034, 0.038 |
| B | 6.2%, 4.6%, 2.3%, 1.8%, 1.6% | 0.400, 0.279, 0.180, 0.109, 0.061 |

### T5. Word pairs separated by a drawing

| language | n pairs across a drawing | edge MI across drawing | edge MI, ordinary spaces, same n (mean ± sd of 40 subsamples) | class-alternation difference across drawing | same, ordinary |
|---|---|---|---|---|---|
| A | 517 | +0.020 | +0.132 ± 0.038 | +0.043 | +0.253 ± 0.050 |
| B | 219 | +0.094 | +0.210 ± 0.057 | +0.190 | +0.402 ± 0.060 |
| pooled | 736 | +0.027 | +0.199 ± 0.025 | +0.080 | +0.350 ± 0.035 |

### T6a. Blind attack, known answers (letter bigram model)

| ciphertext | language model | letters recovered | gain over line-shuffled text (bits/token) |
|---|---|---|---|
| Naibbe(Latin Pliny) published tables | Latin LM | 92.0% | +0.310 |
| Naibbe(Latin Pliny) | ITALIAN LM (wrong) | 39.5% | +0.240 |
| Naibbe(Latin Pliny) relabelled tables #11 | Latin LM | 93.5% | +0.331 |
| Naibbe(Latin Pliny) relabelled tables #12 | Latin LM | 92.8% | +0.326 |
| Naibbe(Italian Dante) relabelled | Italian LM | 96.1% | +0.412 |
| Naibbe(Italian Dante) relabelled | LATIN LM (wrong) | 42.5% | +0.233 |
| Naibbe-XL T= 6 B-size (Latin) | Latin LM | 89.3% | +0.304 |
| Naibbe-XL T=12 B-size (Latin) | Latin LM | 85.7% | +0.284 |
| Naibbe-XL T=20 B-size (Latin) | Latin LM | 81.9% | +0.291 |
| Naibbe-XL T= 6 A-size (Latin) | Latin LM | 81.6% | +0.274 |
| Naibbe-XL T=12 A-size (Latin) | Latin LM | 36.7% | +0.175 |
| Naibbe-XL T=20 A-size (Latin) | Latin LM | 53.8% | +0.208 |

### T6b. Known-answer ciphers in seven languages (Naibbe-XL, Voynich-B affix strings, 22.5k words, bigram model)

| plaintext language | T=6: gain, right model (letters) | T=12: gain, right model (letters) | T=6: gains under the seven wrong models |
|---|---|---|---|
| italian | +0.351 (93%) | +0.345 (93%) | +0.112 to +0.204 |
| german_luther | +0.417 (89%) | +0.434 (90%) | +0.124 to +0.227 |
| hebrew | +0.113 (73%) | +0.078 (47%) | +0.054 to +0.076 |
| arabic | +0.214 (78%) | +0.233 (79%) | +0.090 to +0.115 |
| turkish | +0.437 (90%) | +0.404 (85%) | +0.152 to +0.298 |
| greek | +0.443 (94%) | +0.421 (92%) | +0.151 to +0.266 |
| latin_pliny | +0.298 (92%) | +0.288 (91%) | +0.103 to +0.238 |

### T6c. Voynichese under 20 language models (bigram)

| language model | Voynich A gain | Voynich B gain |
|---|---|---|
| latin_vulgate | +0.011 | +0.055 |
| latin_pliny | +0.015 | +0.061 |
| italian | +0.027 | +0.063 |
| french | +0.011 | +0.066 |
| german_luther | +0.024 | +0.071 |
| german | +0.032 | +0.073 |
| flemish | +0.034 | +0.063 |
| english | +0.013 | +0.080 |
| greek | +0.011 | +0.067 |
| russian_ocs | +0.030 | +0.062 |
| arabic | +0.030 | +0.061 |
| hebrew | +0.026 | +0.044 |
| turkish | +0.017 | +0.052 |
| sanskrit | +0.026 | +0.046 |
| pinyin | +0.011 | +0.077 |
| swahili | +0.014 | +0.063 |
| tagalog | +0.013 | +0.065 |
| maori | +0.017 | +0.061 |
| esperanto | +0.028 | +0.087 |
| mayan | +0.025 | +0.073 |

### T6d. Trigram-model attack

| text | model | letters recovered | gain (bits/token) |
|---|---|---|---|
| CIPHER hebrew T=6 n=22500 | hebrew | 93.9% | +0.492 |
| CIPHER hebrew T=6 n=22500 | arabic (wrong) | n/a | +0.086 |
| CIPHER hebrew T=6 n=22500 | latin_pliny (wrong) | n/a | +0.079 |
| CIPHER hebrew T=6 n=22500 | italian (wrong) | n/a | +0.065 |
| CIPHER hebrew T=6 n=22500 | german_luther (wrong) | n/a | +0.077 |
| CIPHER hebrew T=12 n=22500 | hebrew | 93.6% | +0.470 |
| CIPHER hebrew T=20 n=22500 | hebrew | 92.0% | +0.443 |
| CIPHER hebrew T=6 n=11000 | hebrew | 91.7% | +0.441 |
| CIPHER arabic T=6 n=22500 | arabic | 90.8% | +0.527 |
| CIPHER arabic T=6 n=22500 | hebrew (wrong) | n/a | +0.109 |
| CIPHER arabic T=6 n=22500 | latin_pliny (wrong) | n/a | +0.098 |
| CIPHER arabic T=6 n=22500 | italian (wrong) | n/a | +0.105 |
| CIPHER arabic T=6 n=22500 | german_luther (wrong) | n/a | +0.112 |
| CIPHER arabic T=12 n=22500 | arabic | 92.9% | +0.533 |
| CIPHER latin_pliny T=6 n=22500 | latin_pliny | 94.9% | +0.504 |
| CIPHER latin_pliny T=6 n=22500 | hebrew (wrong) | n/a | +0.121 |
| CIPHER latin_pliny T=6 n=22500 | arabic (wrong) | n/a | +0.114 |
| CIPHER latin_pliny T=6 n=22500 | italian (wrong) | n/a | +0.261 |
| CIPHER latin_pliny T=6 n=22500 | german_luther (wrong) | n/a | +0.175 |
| CIPHER latin_pliny T=12 n=22500 | latin_pliny | 95.5% | +0.498 |
| Voynich B | hebrew | n/a | +0.105 |
| Voynich B | arabic | n/a | +0.072 |
| Voynich B | latin_pliny | n/a | +0.090 |
| Voynich B | italian | n/a | +0.096 |
| Voynich B | german_luther | n/a | +0.108 |
| Voynich A | hebrew | n/a | +0.055 |
| Voynich A | arabic | n/a | +0.053 |
| Voynich A | latin_pliny | n/a | +0.044 |
| Voynich A | italian | n/a | +0.050 |
| Voynich A | german_luther | n/a | +0.053 |
| CIPHER vowelless latin_pliny T=6 | vowelless latin_pliny | 94.3% | +0.136 |
| Voynich B | vowelless latin_pliny | n/a | +0.061 |
| Voynich A | vowelless latin_pliny | n/a | +0.035 |
| CIPHER vowelless italian T=6 | vowelless italian | 94.6% | +0.254 |
| Voynich B | vowelless italian | n/a | +0.082 |
| Voynich A | vowelless italian | n/a | +0.042 |
| CIPHER vowelless german_luther T=6 | vowelless german_luther | 92.6% | +0.375 |
| Voynich B | vowelless german_luther | n/a | +0.079 |
| Voynich A | vowelless german_luther | n/a | +0.035 |
| edge-coupled surrogate of Voynich B | hebrew | n/a | +0.062 |
| edge-coupled surrogate of Voynich B | german_luther | n/a | +0.070 |
| edge-coupled surrogate of Voynich B | latin_pliny | n/a | +0.072 |
| edge-coupled surrogate of Voynich B | italian | n/a | +0.082 |
| edge-coupled surrogate of Voynich B | arabic | n/a | +0.066 |

### T6e. Content-free edge-coupled imitation against the real text (bigram model, equal restart budgets)

| text | latin_pliny | italian | german_luther | english | hebrew | arabic | esperanto | pinyin |
|---|---|---|---|---|---|---|---|---|
| surrogate_B | +0.044 | +0.058 | +0.046 | +0.057 | +0.024 | +0.033 | +0.062 | +0.063 |
| real_B | +0.053 | +0.063 | +0.069 | +0.077 | +0.044 | +0.061 | +0.087 | +0.066 |
| surrogate_A | +0.007 | +0.011 | +0.013 | +0.007 | -0.003 | +0.006 | +0.009 | -0.001 |
| real_A | +0.014 | +0.027 | +0.009 | +0.013 | +0.015 | +0.024 | +0.028 | +0.011 |

### T7a. Attack variants on Voynichese (bigram model): token order within word, line direction, vowelless models, joined uncertain spaces

- control_plain: gain with matching model +0.306; with swapped token order +0.111
- control_abjad: gain with matching model +0.026
- control_swap: gain with matching model +0.306; with swapped token order +0.111
- control_rtl: gain with matching model +0.154
- Voynich_A: 37 variant x language combinations; gains -0.010 to +0.027; maximum at `Voynich_A|spaces|italian|PS|ltr`
- Voynich_B: 37 variant x language combinations; gains +0.015 to +0.071; maximum at `Voynich_B|spaces|german_luther|PS|ltr`

### T7b. Chained (state-dependent) model

- control_chainedcipher_model_plain: gain +0.114, letters 38.7%
- control_chainedcipher_model_chained: gain +0.548, letters 89.1%
- Voynich_B|chained|latin_pliny: gain +0.211
- Voynich_B|chained|italian: gain +0.214
- Voynich_B|chained|german_luther: gain +0.219
- Voynich_B|chained|hebrew: gain +0.216
- Voynich_B|chained|arabic: gain +0.221
- Voynich_A|chained|latin_pliny: gain +0.127
- Voynich_A|chained|italian: gain +0.113
- Voynich_A|chained|german_luther: gain +0.110
- Voynich_A|chained|hebrew: gain +0.108
- Voynich_A|chained|arabic: gain +0.119
- surrogate_B|chained|latin_pliny: gain +0.175
- surrogate_B|chained|hebrew: gain +0.172
- surrogate_A|chained|latin_pliny: gain +0.095
- surrogate_A|chained|hebrew: gain +0.092

### T7c. Per scribe and section (bigram model)

| subset | latin_pliny | italian | german_luther | french | hebrew | arabic | greek | turkish |
|---|---|---|---|---|---|---|---|---|
| scribe1_herbalA | +0.011 | +0.020 | +0.022 | +0.012 | +0.014 | +0.020 | +0.027 | +0.022 |
| scribe1_pharma | +0.006 | +0.003 | +0.018 | +0.004 | +0.003 | +0.017 | +0.013 | +0.009 |
| scribe2_bio | +0.049 | +0.068 | +0.083 | +0.058 | +0.048 | +0.059 | +0.077 | +0.062 |
| scribe2_other | +0.022 | +0.023 | +0.027 | +0.021 | +0.020 | +0.027 | +0.024 | +0.018 |
| scribe3_stars | +0.029 | +0.034 | +0.043 | +0.044 | +0.034 | +0.042 | +0.038 | +0.026 |

### T8. Glyph-level homophonic substitution: share of decoded words (>= 3 letters) found in the language's vocabulary

| language | simple substitution (known answer) | homophonic 1-3 variants (known answer) | Voynich A | Markov surrogate of A | Voynich B | Markov surrogate of B |
|---|---|---|---|---|---|---|
| latin_pliny | 71.3% | 71.3% | 12.7% | 15.0% | 20.9% | 12.0% |
| latin_vulgate | 81.9% | 82.0% | 27.1% | 26.1% | 16.3% | 22.5% |
| italian | 83.7% | 83.7% | 22.0% | 24.9% | 15.3% | 16.9% |
| french | 84.2% | 84.1% | 13.5% | 14.5% | 14.7% | 15.2% |
| german_luther | 84.2% | 84.5% | 11.5% | 12.1% | 16.6% | 20.0% |
| english | 87.4% | 87.2% | 24.5% | 26.6% | 22.9% | 13.5% |
| hebrew | 73.1% | 73.1% | 33.4% | 28.4% | 21.1% | 21.8% |
| arabic | 78.7% | 78.0% | 26.3% | 25.3% | 23.7% | 11.5% |
| turkish | 67.8% | 67.9% | 12.0% | 11.4% | 14.5% | 5.6% |
| greek | 73.7% | 73.9% | 18.9% | 18.7% | 17.0% | 17.4% |

### T8b. Dictionary-hit rate of four further Markov surrogates of Voynich B

- latin_pliny: 7.9%, 12.9%, 20.5%, 6.9% (Voynich B 20.9%)
- english: 13.1%, 12.8%, 25.2%, 12.8% (Voynich B 22.9%)
- italian: 16.2%, 12.2%, 14.7%, 16.4% (Voynich B 15.3%)
- arabic: 23.6%, 19.4%, 20.5%, 23.5% (Voynich B 23.7%)
- turkish: 5.0%, 5.5%, 11.2%, 5.9% (Voynich B 14.5%)
- german_luther: 16.1%, 13.1%, 19.9%, 15.7% (Voynich B 16.6%)

### T9. Edge coupling by gap in real handwriting and in Voynichese (mean PMI of last letter x next first letter, bits)

| text | pairs | all pairs [95%] | closest fifth | 2 | 3 | 4 | widest fifth | slope per fifth [95%] |
|---|---|---|---|---|---|---|---|---|
| Latin Psalm 101, 48 manuscripts (table: Vulgate NT) | 8423 | +0.005 [-0.025, +0.033] | +0.035 | +0.017 | -0.004 | -0.009 | -0.015 | -0.0127 [-0.0261, +0.0012] |
|   manuscripts dated 1375 or later | 3808 | +0.005 [-0.026, +0.036] | +0.014 | +0.025 | -0.002 | -0.009 | -0.005 | -0.0073 [-0.0229, +0.0079] |
|   without pairs after a preposition | 7566 | -0.010 [-0.035, +0.015] | +0.001 | -0.005 | -0.015 | -0.013 | -0.016 | -0.0041 [-0.0115, +0.0035] |
| GW English, PMI from the KJV | 4138 | +0.029 [+0.016, +0.042] | +0.068 | +0.014 | +0.025 | +0.047 | -0.008 | -0.0119 [-0.0239, +0.0006] |
| GW English, PMI from the KJV, no punctuation | 3584 | +0.035 [+0.021, +0.049] | +0.062 | +0.019 | +0.030 | +0.045 | +0.015 | -0.0068 [-0.0193, +0.0057] |
| GW English, PMI cross-fitted on GW itself | 4138 | +0.075 [+0.047, +0.105] | +0.122 | +0.079 | +0.071 | +0.081 | +0.024 | -0.0194 [-0.0396, -0.0004] |
| GW English, PMI cross-fitted on GW itself, no punctuation | 3584 | +0.093 [+0.060, +0.125] | +0.116 | +0.088 | +0.075 | +0.115 | +0.066 | -0.0069 [-0.0302, +0.0151] |
| Voynich A (table cross-fitted by page) | 7300 | +0.094 [+0.077, +0.110] | +0.167 | +0.146 | +0.075 | +0.052 | +0.027 | -0.0373 [-0.0493, -0.0258] |
| Voynich B (table cross-fitted by page) | 16981 | +0.202 [+0.183, +0.221] | +0.374 | +0.266 | +0.209 | +0.110 | +0.042 | -0.0819 [-0.0947, -0.0697] |

Psalm 101: share of the variance of the within-manuscript space rank that belongs to the text position: 0.195. Mean space rank after a word of each class (0.5 = average): PREP 0.30 (n=857), CONJcoord_7 0.35 (n=277), NEG 0.42 (n=93), VERpartpast 0.44 (n=193), DETind 0.45 (n=122), ADJ 0.47 (n=136), DETposs 0.51 (n=579), SUBST 0.51 (n=2416), CONJsub 0.52 (n=400), PRONpers 0.52 (n=766), VERcjg 0.57 (n=1312), CONJcoord 0.59 (n=479), ADV 0.65 (n=417).
GW: share of pairs with punctuation between, by gap fifth: 7%, 10%, 10%, 13%, 26%.

### T9b. Psalm 101 manuscripts: abrupt steps of ink contrast (no word-level charge cycle in these book hands)

- positions 13569; upward steps 492, downward steps 525
- within line, measured space: n=8840, upward 3.4% [3.0, 3.8], downward 3.4%
- after a preposition: n=836, upward 3.5% [2.2, 4.7], downward 3.2%
- after any other word: n=8004, upward 3.4% [3.0, 3.8], downward 3.4%
- line start: n=2010, upward 5.5% [4.5, 6.5], downward 3.3%
- after punctuation: n=1301, upward 1.8% [1.1, 2.6], downward 8.6%
- no measurable space: n=1418, upward 4.0% [3.0, 5.0], downward 3.5%
- upward steps by space fifth (narrow to wide): 3.3%, 3.4%, 3.1%, 3.2%, 4.1%

### T10. Pen dips (ink contrast per word on the Beinecke scans)

- paragraph tokens 34486, with a contrast residual 31709; glyph composition R2 0.041
- within-line increments 26091: skewness +0.357 [+0.282, +0.436]; upward/downward jumps beyond 2, 3, 4 SD: 1379/968, 443/242, 126/57
- events at 2 SD: 1062 dips, 692 drops among 27224 positions
- share of positions that start a dip / a drop: certain: 3.7% / 2.3% (n=22297); line: 6.0% / 3.5% (n=3043); uncertain: 2.5% / 3.6% (n=1242); after a drawing: 5.2% / 4.2% (n=591)

| variant | dips | change of mean PMI at dips, gap held fixed [95%] | drops | change at drops [95%] | mean PMI, all pairs | if no link |
|---|---|---|---|---|---|---|
| B, 1.5 SD | 945 | -0.170 [-0.219, -0.121] | 770 | -0.015 [-0.074, +0.041] | +0.204 | -0.010 |
| B, 2 SD (main) | 523 | -0.198 [-0.260, -0.134] | 293 | -0.028 [-0.127, +0.069] | +0.204 | -0.011 |
| B, 2.5 SD | 291 | -0.222 [-0.319, -0.132] | 115 | -0.018 [-0.135, +0.113] | +0.204 | -0.010 |
| B, 3 SD | 141 | -0.363 [-0.504, -0.225] | 39 | -0.058 [-0.247, +0.121] | +0.204 | -0.009 |
| B, word-type means removed | 505 | -0.215 [-0.294, -0.140] | 275 | -0.025 [-0.107, +0.055] | +0.204 | -0.010 |
| B, pair's own two words left out | 354 | -0.023 [-0.098, +0.049] | 233 | -0.023 [-0.115, +0.068] | +0.204 | -0.009 |
| B, scribe 2 | 222 | -0.265 [-0.376, -0.166] | 104 | -0.096 [-0.272, +0.058] | +0.223 | -0.013 |
| B, scribe 3 | 265 | -0.181 [-0.275, -0.095] | 157 | +0.020 [-0.103, +0.145] | +0.192 | -0.013 |
| A (scribe 1), 1.5 SD | 486 | +0.004 [-0.079, +0.075] | 432 | -0.044 [-0.106, +0.015] | +0.091 | -0.019 |
| A (scribe 1), 2 SD | 290 | +0.005 [-0.090, +0.097] | 219 | +0.009 [-0.070, +0.087] | +0.091 | -0.021 |
| A (scribe 1), 3 SD | 69 | -0.024 [-0.231, +0.202] | 51 | +0.066 [-0.071, +0.183] | +0.091 | -0.022 |

- Currier B, mean PMI of the pair ending 4 words before ... 4 words after a dip: +0.181 +0.185 +0.162 +0.192 -0.006 +0.235 +0.279 +0.183 +0.226
- same around a drop: +0.208 +0.120 +0.160 +0.231 +0.194 +0.109 +0.170 +0.143 +0.248
- [A] shuffle-corrected MI of the 290 dip pairs +0.087; gap-matched samples of other pairs +0.085 ± 0.041; drop pairs +0.153 vs +0.081 ± 0.048
- [B] shuffle-corrected MI of the 523 dip pairs +0.039; gap-matched samples of other pairs +0.188 ± 0.035; drop pairs +0.171 vs +0.214 ± 0.049
- B dips by ink level just before (driest third first): level -0.086: PMI -0.115 (n=175); level -0.050: PMI +0.070 (n=174); level -0.019: PMI +0.028 (n=174)
- B by gap fifth, dip pairs / other pairs: -0.104 / +0.387 (n=81); +0.162 / +0.281 (n=100); +0.078 / +0.212 (n=106); -0.146 / +0.122 (n=99); -0.033 / +0.046 (n=137)
- B, next word begins with q after a y-final word / after any other: dip: 33.7% / 20.7%; drop: 27.1% / 5.5%; other: 34.5% / 8.4%

### T11. Does the association itself change with the gap? (held-out pages, bits per pair over 'no link'; every model has its own first-glyph distribution per gap fifth)

| subset | pairs | constant association | exponential decay | logistic step | mixture | free table per gap fifth | decay minus constant [95%] | decay length g0 (box heights) [95%] |
|---|---|---|---|---|---|---|---|---|
| A | 7300 | +0.105 | +0.106 | +0.106 | +0.098 | +0.054 | +0.001 [-0.000, +0.003] | 1.64 [1.08, 2061.99] |
| B | 16981 | +0.210 | +0.221 | +0.219 | +0.194 | +0.201 | +0.011 [+0.008, +0.013] | 0.76 [0.63, 0.95] |
| scribe1 | 6761 | +0.107 | +0.101 | +0.107 | +0.099 | +0.049 | -0.006 [-0.016, +0.001] | 2.46 [1.12, 6560.62] |
| scribe2 | 7893 | +0.224 | +0.232 | +0.233 | +0.212 | +0.209 | +0.008 [+0.005, +0.011] | 1.15 [0.91, 2.27] |
| scribe3 | 9000 | +0.194 | +0.202 | +0.202 | +0.182 | +0.175 | +0.008 [+0.006, +0.011] | 0.89 [0.70, 1.21] |

### T11b. Strength of the link by physical context, glyph mix held out (1 = average within a line, 0 = none)

| subset | context | pairs | strength [95%] | two-class rule, log odds ratio [95%] | measured MI (bits) | MI implied by one association for all contexts |
|---|---|---|---|---|---|---|
| Currier A | gap fifth 1 (closest) | 1418 | +1.46 [+1.38, +1.57] | +1.71 [+1.49, +1.94] | +0.269 | +0.142 |
| Currier A | gap fifth 2 | 1321 | +1.27 [+1.18, +1.39] | +1.18 [+0.95, +1.40] | +0.172 | +0.116 |
| Currier A | gap fifth 3 | 1371 | +1.02 [+0.93, +1.17] | +0.89 [+0.69, +1.11] | +0.066 | +0.086 |
| Currier A | gap fifth 4 | 1338 | +0.95 [+0.84, +1.10] | +0.85 [+0.65, +1.11] | +0.047 | +0.076 |
| Currier A | gap fifth 5 (widest) | 1353 | +0.81 [+0.67, +1.01] | +0.84 [+0.64, +1.08] | +0.045 | +0.067 |
| Currier A | uncertain space | 405 | +1.40 [+1.14, +1.58] | +1.82 [+1.29, +2.45] | +0.354 | +0.189 |
| Currier A | across a drawing | 453 | +0.42 [-0.03, +0.76] | +0.33 [-0.04, +0.76] | +0.017 | +0.061 |
| Currier A | across a line break | 1237 | +0.14 [-0.01, +0.25] | +0.09 [-0.15, +0.29] | -0.007 | +0.090 |
| Currier A | at a pen dip | 284 | +0.93 [+0.54, +1.14] | +0.46 [-0.13, +1.00] | +0.076 | +0.100 |
| Currier A | at a downward ink step | 215 | +0.89 [+0.48, +1.25] | +1.05 [+0.48, +1.70] | +0.150 | +0.104 |
| Currier B | gap fifth 1 (closest) | 3312 | +1.36 [+1.30, +1.42] | +3.02 [+2.82, +3.20] | +0.480 | +0.296 |
| Currier B | gap fifth 2 | 3381 | +1.15 [+1.09, +1.22] | +2.44 [+2.19, +2.66] | +0.300 | +0.243 |
| Currier B | gap fifth 3 | 3199 | +1.01 [+0.93, +1.09] | +2.19 [+1.92, +2.44] | +0.217 | +0.216 |
| Currier B | gap fifth 4 | 3078 | +0.79 [+0.73, +0.88] | +1.58 [+1.38, +1.77] | +0.120 | +0.169 |
| Currier B | gap fifth 5 (widest) | 3213 | +0.67 [+0.60, +0.78] | +1.32 [+1.05, +1.63] | +0.073 | +0.109 |
| Currier B | uncertain space | 928 | +1.39 [+1.19, +1.48] | +2.67 [+2.30, +3.20] | +0.518 | +0.291 |
| Currier B | across a drawing | 191 | +0.33 [-0.03, +0.56] | +0.88 [-0.13, +2.33] | +0.040 | +0.108 |
| Currier B | across a line break | 1921 | +0.09 [-0.01, +0.18] | +0.29 [+0.10, +0.54] | +0.009 | +0.151 |
| Currier B | at a pen dip | 515 | +0.49 [+0.36, +0.63] | +0.84 [+0.51, +1.24] | +0.041 | +0.194 |
| Currier B | at a downward ink step | 283 | +0.93 [+0.73, +1.14] | +1.95 [+1.36, +2.65] | +0.160 | +0.231 |
| scribe 1 | gap fifth 1 (closest) | 1288 | +1.46 [+1.37, +1.58] | +1.65 [+1.45, +1.90] | +0.261 | +0.137 |
| scribe 1 | gap fifth 2 | 1293 | +1.28 [+1.17, +1.41] | +1.17 [+0.92, +1.42] | +0.165 | +0.113 |
| scribe 1 | gap fifth 3 | 1258 | +1.05 [+0.92, +1.21] | +0.91 [+0.65, +1.15] | +0.062 | +0.087 |
| scribe 1 | gap fifth 4 | 1216 | +0.94 [+0.82, +1.13] | +0.81 [+0.60, +1.12] | +0.042 | +0.076 |
| scribe 1 | gap fifth 5 (widest) | 1241 | +0.85 [+0.71, +1.06] | +0.82 [+0.62, +1.06] | +0.052 | +0.069 |
| scribe 1 | uncertain space | 374 | +1.37 [+1.09, +1.61] | +1.75 [+1.25, +2.39] | +0.344 | +0.183 |
| scribe 1 | across a drawing | 453 | +0.45 [+0.03, +0.75] | +0.33 [-0.02, +0.70] | +0.005 | +0.061 |
| scribe 1 | across a line break | 1166 | +0.13 [-0.01, +0.27] | +0.09 [-0.11, +0.27] | -0.009 | +0.091 |
| scribe 1 | at a pen dip | 264 | +0.95 [+0.50, +1.25] | +0.44 [-0.06, +0.97] | +0.097 | +0.103 |
| scribe 1 | at a downward ink step | 201 | +0.96 [+0.53, +1.30] | +0.94 [+0.36, +1.59] | +0.140 | +0.096 |
| scribe 2 | gap fifth 1 (closest) | 1617 | +1.51 [+1.40, +1.63] | +3.06 [+2.72, +3.39] | +0.512 | +0.292 |
| scribe 2 | gap fifth 2 | 1609 | +1.18 [+1.09, +1.30] | +2.53 [+2.21, +2.88] | +0.334 | +0.261 |
| scribe 2 | gap fifth 3 | 1352 | +1.03 [+0.94, +1.16] | +2.25 [+1.89, +2.70] | +0.238 | +0.227 |
| scribe 2 | gap fifth 4 | 1524 | +0.79 [+0.71, +0.93] | +1.72 [+1.40, +2.04] | +0.128 | +0.189 |
| scribe 2 | gap fifth 5 (widest) | 1471 | +0.73 [+0.61, +0.91] | +1.54 [+1.12, +2.08] | +0.091 | +0.118 |
| scribe 2 | uncertain space | 430 | +1.42 [+1.13, +1.61] | +2.31 [+1.69, +3.04] | +0.459 | +0.273 |
| scribe 2 | across a drawing | 146 | +0.33 [+0.02, +0.60] | +1.06 [-0.20, +3.54] | +0.047 | +0.133 |
| scribe 2 | across a line break | 1026 | +0.06 [-0.05, +0.17] | +0.43 [+0.15, +0.72] | +0.023 | +0.157 |
| scribe 2 | at a pen dip | 219 | +0.46 [+0.29, +0.63] | +0.86 [+0.38, +1.47] | -0.020 | +0.208 |
| scribe 2 | at a downward ink step | 101 | +0.92 [+0.57, +1.35] | +2.09 [+1.29, +3.14] | +0.148 | +0.228 |
| scribe 3 | gap fifth 1 (closest) | 1825 | +1.40 [+1.33, +1.49] | +3.00 [+2.81, +3.22] | +0.454 | +0.267 |
| scribe 3 | gap fifth 2 | 1749 | +1.21 [+1.09, +1.32] | +2.34 [+1.90, +2.64] | +0.288 | +0.218 |
| scribe 3 | gap fifth 3 | 1635 | +1.02 [+0.94, +1.12] | +2.10 [+1.85, +2.35] | +0.185 | +0.192 |
| scribe 3 | gap fifth 4 | 1722 | +0.83 [+0.74, +0.98] | +1.50 [+1.32, +1.76] | +0.120 | +0.154 |
| scribe 3 | gap fifth 5 (widest) | 1624 | +0.62 [+0.51, +0.77] | +1.00 [+0.76, +1.32] | +0.063 | +0.095 |
| scribe 3 | uncertain space | 483 | +1.49 [+1.21, +1.64] | +3.16 [+2.57, +3.74] | +0.512 | +0.270 |
| scribe 3 | across a line break | 884 | +0.08 [-0.12, +0.23] | +0.06 [-0.26, +0.33] | -0.001 | +0.108 |
| scribe 3 | at a pen dip | 280 | +0.48 [+0.25, +0.65] | +0.65 [+0.15, +1.30] | +0.055 | +0.163 |
| scribe 3 | at a downward ink step | 165 | +1.04 [+0.74, +1.33] | +2.16 [+1.45, +3.10] | +0.210 | +0.224 |

### T12. Zodiac labels: tests for an ordinal or calendar system

- 298 labels, 263 distinct, 237 occur once, 23 label types on more than one page

| label set | nearest label on another page: similarity / exact | same position across signs, best rotation: z (full pages; half pages) | neighbours in a ring: z | lag 5, 7: z |
|---|---|---|---|---|
| Voynich zodiac labels | 0.581 / 2.3% | -0.4; +1.5 | +0.6 | -0.7, +0.9 |
| running text of the same pages (baseline) | 0.615 / 9.5% | +0.6; +0.3 | -0.4 | -0.7, -1.0 |
| control: roman numerals 1..30, 15% of characters corrupted | 0.781 / 41.7% | +20.5; +14.6 | +12.8 | +4.8, -5.8 |
| control: latin numerals 1..30, 15% of characters corrupted | 0.702 / 14.4% | +13.2; +17.3 | +11.2 | -4.1, -4.7 |
| control: roman numerals 1..30, 40% of characters corrupted | 0.590 / 12.7% | +3.5; +7.9 | +8.2 | +2.5, -2.7 |
| control: latin numerals 1..30, 40% of characters corrupted | 0.422 / 0.7% | +12.3; +11.3 | +5.4 | -1.5, -2.5 |

### T13. How far into the next word the link reaches (shuffle-corrected mutual information with the previous word's last glyph x, bits)

| subset | pairs | first glyph | second glyph | second glyph given the first | prefix qo/q/o/none | first glyph of the stem | stem start given prefix |
|---|---|---|---|---|---|---|---|
| B, closest 40% of gaps | 6921 | +0.378 | +0.269 | +0.021 | +0.140 | +0.215 | +0.247 |
| B, all gaps | 16851 | +0.213 | +0.162 | +0.026 | +0.084 | +0.126 | +0.139 |
| A, closest 40% of gaps | 2897 | +0.198 | +0.113 | +0.040 | +0.028 | +0.145 | +0.190 |
| A, all gaps | 7098 | +0.104 | +0.062 | +0.029 | +0.021 | +0.073 | +0.092 |
