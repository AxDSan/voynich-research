# 04 — Generative and cipher models of Voynichese

Scope: six items (1 Naibbe; 2 Timm & Schinner self-citation; 3 Rugg table-and-grille; 4 word-structure grammars; 5 15th-century cipher practice; 6 other 2020–2026 generators/ciphers). Working date 2026-11-09/10.

Evidence labels used throughout:
- **(a)** established measurement (read from primary source or cloned code)
- **(b)** widely accepted expert inference
- **(c)** contested / speculative
- **[UNVERIFIED]** claim from a snippet, forum post, or press item that I did not confirm in a source I read

Source tiers: *primary* = paper PDF I read, source code I read, or original grammar file; *secondary* = search snippet, blog, forum, press, or v4j notes (cited where the notes quote a primary grammar exactly).

---

## 0. Repositories and files (pinned)

| Local path | Upstream | Pin | Status |
|---|---|---|---|
| `external/naibbe/` | https://github.com/greshko/naibbe-cipher | HEAD `5145f526b52741a6dca14201147f687e62c7162e` (2026-11-04) | cloned, `git` tracked |
| `external/selfcitation/` | https://github.com/TorstenTimm/SelfCitationTextgenerator | HEAD `a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7` (2019-11-29) | cloned, MIT |
| `external/v4j/` | https://github.com/mzattera/v4j | HEAD `dd061388e2e9e5330abcad84b5755195c05d01d2` (commit 2026-10-25) | shallow clone (`--depth 1`), read; tarball/pack attempts failed |
| `external/stolfi-grammar/` | Stolfi site, Wayback copies (no git) | n/a | `word.grx`, `Note-058.txt`, `enum-derivations`, `parse-and-tally` |
| `external/naibbe-zenodo/` | Zenodo record 16415087 (untracked) | n/a | `Naibbe Cipher.xlsx`, `Voynichesque.xlsm`, `Asymmetrical Word Pairings.xlsx`, Greshko supplements 1–4 PDF |

Not found / not cloned:
- Brian Cham curve-line primary PDF: not located (home page has no PDF link). Used the blog post (§4.3).
- Greshko, *Cryptologia* 2025 full text: paywalled (HTTP 403 from tandfonline).
- Rugg 2004 *Cryptologia* full text: paywalled; used Zandbergen 2021 and Rugg & Taylor 2017 metadata.
- Palmer's generator source: not found; regex taken from v4j Note 006 (secondary).
- Neal Cipher Mysteries generator source: not found; regex taken from v4j Note 006.
- Timm's `VoynichTextGenerator` (https://github.com/TorstenTimm/VoynichTextGenerator): URL seen in search; **not cloned** (time). `[UNVERIFIED]` as to contents.
- Stolfi grammar live subdirectories return 404; the files above are Wayback copies.

---

## 1. Naibbe cipher (Greshko, 2025)

### 1.1 Bibliographic
- Greshko, Naibbe cipher, *Cryptologia*, published online 26 Nov 2025, doi 10.1080/01611194.2025.2566408 (secondary: search snippet; paper not read).
- Supplementary material: Zenodo record 16415087, "Greshko 2025 - Supplementary Materials 1–4.pdf" (read: `literature/pdfs/greshko2025_naibbe_supplementary_1-4.pdf`).
- Code: `external/naibbe/` at `5145f526b52741a6dca14201147f687e62c7162e`. License: modified MIT (per repo).
- Name origin, card game history (Pratesi 1987; Wintle 1996a; 1377 Florentine prohibition): secondary, per search snippets, `[UNVERIFIED]` at primary level.

### 1.2 What the cipher is (b, from code and supplement)
Verbose **homophonic substitution**, with a **card-deck** choosing among six substitution tables, and a **respacing** step that splits the plaintext into 1- or 2-letter chunks.

Plaintext cleaning (`clean_line`, `naibbe_v2.py`):
1. Unicode NFD; drop combining marks (category Mn).
2. Replace `æ→ae, œ→oe, ð→d, þ→th, ł→l, ß→ss, ø→o`; keep only alphabetic characters.
3. Uppercase; then `W→UU`, `J→I`, `K→C`; then lowercase.

Deck: `USE_78_CARD_DECK = True` in `naibbe_v2.py` (the 52-card deck is used when False).
- 52-card weights: `alpha 20, beta1 8, beta2 8, beta3 8, gamma1 4, gamma2 4`.
- 78-card weights: `alpha 28, beta1 14, beta2 11, beta3 11, gamma1 7, gamma2 7`.
- Cards are `random.shuffle`d and redrawn when exhausted.

Respacing (`respace_plaintext`, `naibbe.py` constants `RESPACING = 17`, `SPACE_REMOVAL_RATE = 0.03`): at index *i*, if *i* is the last letter or `random.random() < RESPACING/36` (= 17/36 ≈ 0.472), emit a 1-letter token; otherwise a 2-letter token. (Code-verified; the constant form is as written in the source.)

Unigram: one card gives one table entry `tables[t][('unigram', L)]`.

Bigram (`UNAMBIGUOUS = True`): draw a prefix card and a suffix card, concatenate `prefix_t1_L1 + suffix_t2_L2`. Reject and redraw if the result is in the unigram glyph set or collides with another pair. After `MAX_BIGRAM_RETRIES = 10000`, emit the last attempt.

**Dice claim** (secondary press/forum): "die roll splits plaintext into 1- or 2-letter chunks." The code uses `random.random()` against 17/36, not a die. `[UNVERIFIED]` as a description of Greshko's own procedure; the code is authoritative for the repo.

### 1.3 Exact substitution tables
`external/naibbe/references/naibbe_tables.csv` (columns `code,glyphs`). Codes: `{unigram, prefix, suffix}_{alpha, beta1, beta2, beta3, gamma1, gamma2}_{letter}`, letters a–z excluding j, k, w. Examples read from the file:

| code | glyphs |
|---|---|
| unigram_alpha_a | ol |
| unigram_alpha_n | daiin |
| unigram_alpha_o | aiin |
| unigram_beta1_a | or |
| prefix_alpha_a | sh |
| prefix_beta3_e | qo |
| prefix_gamma2_x | x |
| suffix_alpha_a | aiin |
| suffix_beta3_p | e |
| suffix_gamma2_d | a |
| suffix_beta2_d | dol |

Greshko supplement 1, Table 2 (unigram alphabets, read from PDF): A `ol / or / qol / chdy / chol / cheol`; N `daiin / dal / dain / dy / dair / dam`; O `aiin / al / ain / y / air / am`. (a, from supplement.)

### 1.4 Voynichesque variant (Supplement 2; code `voynichesque.py`)
- Bigram A = Alphabet 2 first glyph + Alphabet 3 second glyph; bigram B = Alphabet 1 first + Alphabet 3 second.
- Unigram alphabet chosen as 2 if `rn ≤ p` else 3.
- Respacing parameters: `u` (unigram), `t` (trigram), `b = 1 − (t + u)`. `rn < u` → 1-letter; `u ≤ rn < u + b` → 2-letter; otherwise 3-letter.
- `voynichesque.py`: `GLYPH_CLUSTERS = ["cfh","ckh","cph","cth","sh","ch"]`; `VoynParams` fields `glyph_len_ratio` (sum 20), `u_prob, t_prob, b_prob, prob_bigram_B, prob_unigram_A2, prob_null_y`. (a, from code.)

### 1.5 Measured properties (supplement; a unless marked)
- S1.1: about half of Naibbe word types appear once (citing Zandbergen 2024 for the VMS comparison).
- S1.6: repetition rate 0.18 ± 0.04 % for Naibbe vs 0.8–0.9 % for VMS (as reported by Greshko).
- S1.9: Naibbe MATTR 0.56 ± 0.01, overshooting the 0.40–0.44 range Lindemann (2022) reports for VMS (quoted in supplement).
- Rozanova & Temerev 2026 (§6.3) report conditional entropy h2 = 2.71 for Naibbe-of-Latin (Caesar) vs 2.69 for Voynichese (EVA, their table). (a, from preprint table.)
- Greshko's own concession (LiveScience, secondary): "The Naibbe cipher is almost certainly not the way that the manuscript was constructed." Also (TandF/sci.news, secondary): "the Naibbe cipher's incomplete replication of Voynich B's properties underscores the difficulty…"

### 1.6 Run instructions
```
cd external/naibbe
python3 -m venv .venv && . .venv/bin/activate && pip install pandas   # if needed
python naibbe_v2.py   # reads input/examples/nathist_book16.txt
```
Outputs: `encrypted/nathist_output_ciphertext_bigram_unambig.txt`, `encrypted/nathist_output_ciphertext_respaced_bigram_unambig.txt`, `respaced_plaintext/nathist_pre_encryption_respaced_plaintext_bigram_unambig.txt`. Not run by me (per instructions).

### 1.7 Assessment
- (b) The Naibbe is a verbose homophonic cipher; its output reproduces several VMS statistics but not all (Greshko, S1; Rozanova & Temerev, §6.3).
- (c) Whether a 15th-c. scribe would have used it is contested; Greshko disclaims it.

---

## 2. Timm & Schinner self-citation algorithm

### 2.1 Bibliographic
- Timm, T., "How the Voynich Manuscript was created", arXiv:1407.6639 (2014). PDF: `literature/pdfs/timm2014_arxiv1407.6639.pdf` (duplicates saved by peers).
- Timm & Schinner, Cryptologia 44(1):1–19, doi 10.1080/01611194.2019.1596999 (online May 2019; print Jan 2020). (secondary: README/citation; paper not read.)
- Schinner, B., 2007, "Evidence of the Hoax Hypothesis", Cryptologia 31(2):95–107. (secondary.)
- Timm & Schinner 2024 discussion, Cryptologia 48(4), doi 10.1080/01611194.2023.2225716 (secondary).
- Bowern & Lindemann 2021, Annual Review of Linguistics 7:285–308 (secondary).
- Peer-saved, not read by me: `timm_schinner2020_generating_algorithm.pdf`, `timm_schinner2023_text_creation_hypotheses.pdf`, `timm2016_co_occurrence_arxiv1601.07435.pdf`.

### 2.2 Generating rules (a: Timm 2014, §7–8, arXiv:1407.6639)
The paper (read) gives rules I–IX describing how the scribe generated glyph groups from earlier ones:
- **I** copy a glyph group and replace one or more glyphs with similarly shaped glyphs (e.g. `8an 8aie 8aiy`, "dain dail dair", f45v).
- **II** copy and add one or more glyphs (`ohc89 → 4ohc89 → 4ohcc89`).
- **III** copy and delete one or more glyphs (`fo1of → 1of → 1o`; `ehccc89 → ehcc89 → ehc89`).
- **IV** create a new group by combining two groups (`oe1c89` = "ol chedy" → "olchedy").
- **V** split a group created by IV into two words.
- **VI** duplicate a group or subgroup (`oyoy → oeoe → oe`).
- **VII** copy a group unchanged (`4ohan`, f116r.P.7–9).
- **VIII** for the first word of a paragraph, add a gallow (`p` or `f`); gallows preferred in paragraph-initial lines.
- **IX** combine rules I–VI and VIII.
Source choice: the scribe "preferred the last completed sheet" (paper §7); 37 subsequent-sheet vs 5 same-page copies for seven/eight-occurrence groups (paper, as stated).

### 2.3 Implementation details (a, code in `external/selfcitation/`)
Config (`executable/conf.properties`, from `PROPERTIES.md` defaults, read):
```
text.lines_to_create=1200        text.max_line_length=55     text.min_line_length=15
text.lines_per_page=29           text.max_repeat_count=3
text.initial_line=pchal shal shorchdy okeor okain shedy pchedy qotchedy qotar ol lkar
method.random.pseudo.seed=19
method.canFollow=curveline       method.sourceChooser=page
method.sourceChooser.same_position_probability=28
method.morph=slim                method.morph.add_remove.probability=20
method.morph.combine_split.probability=30
method.morph.replace.probability=50
method.morph.reuse_last.probability=10
method.morph.combined.dismiss_as_source_probability=30
method.suggestions=top           method.suggestions.probability=40
method.suggestions.iType_min_percentage=20
method.suggestions.olType_min_percentage=25
method.suggestions.dyType_min_percentage=25
save.path=./generate/            save.filename=generated_text.txt
```

RNG (a, `source/.../util/random/PseudoRandomNumberGenerator.java`, read): wraps `java.util.Random(seed)`; `rand(max)` returns `nextInt(max)` (0 when `max == 0`). The class's own Javadoc says it is activated by `method.sourceChooser=pseudo`; the shipped `conf.properties` sets `method.sourceChooser=page`, so the seeded RNG is not the one used in the default configuration `[UNVERIFIED: which RNG each morpher/chooser calls, not traced]`. Reproducing a published text exactly would require the same `java.util.Random` 48-bit LCG and identical call order (inference, not run).
Morphers (`SlimGroupMorpher.java`, 731 lines):
- add/remove (≤20 %): add a prefix if the token is shorter than 6 characters, else delete a prefix.
- combine/split (≤30 %).
- replace (≤50 %): 1–30 → one-token replacement; 31–40 → three-token chain; 41–100 → two-token chain.

Source chooser (`PageSourceGroupChooser.java`): modes RANDOM, PARAGRAPH_INITIAL, SUGGESTION, LOCAL. Previous-line index = `size − (1 + rand(max(2, linesInPage) − 2))`.

Substitution table (`Glyph.java`, cumulative percentages): `k→t 77, p 94, f 100`; `ol→or 30, al 63, ar 100`; `ch→ee 10, ch+e 20, sh 90, ckh 97, cth 100`; `e→e 50, ee 99, eee 100`.

Not yet read in source: `canfollow/CurveLineCanFollow.java` (456 lines), `util/random/PseudoRandomNumberGenerator.java`, `AbstractBaseGroupMorpher.java`, `Config.java`, `StatisticHelper.java`, `GlyphGroup.java`, `Constants.java`. These are required before reimplementing the random stream exactly; the seed only reproduces Java's PRNG if that class is replicated.

### 2.4 Output signature (a, from the program's own header)
1200 lines; 3,156 non-VMS tokens (30 %); 7,678 VMS tokens (70 %); i-type share 0.241; ol-type 0.396; dy-type 0.256. Rozanova & Temerev (2026, §6.3) report the self-citation generator at h2 2.6–2.7 across 3 seeds (secondary to their Table; a).

### 2.5 Run instructions
```
cd external/selfcitation/executable
./start.sh          # runs text-generator.jar; output to ./generate/generated_text.txt
```
Build from source: `external/selfcitation/source/pom.xml` (Maven). Not run by me.

### 2.6 Assessment
- (a) The program reproduces the paper's stated process; the output signature above is from its header.
- (c) That this process reflects the 15th-c. scribe is Timm's hypothesis, debated (Bowern & Lindemann 2021, secondary).

---

## 3. Rugg table-and-grille

### 3.1 Bibliographic
- Rugg, G., 2004, "An Elegant Hoax? A Possible Solution to the Voynich Manuscript", *Cryptologia* 28(1):31–46, doi 10.1080/0161-110491892755 (secondary; full text paywalled). Scientific American 291(1):104–9 (2004) (secondary).
- Rugg, G. & Taylor, M., 2017, *Cryptologia* 41(3):247–268, doi 10.1080/01611194.2016.1206753. (Note: "41(4), 327–346" in some secondary lists is wrong.)
- Zandbergen, R., 2021, "The Cardan grille approach to the Voynich MS taken to the next level", arXiv:2104.12548. PDF: `literature/pdfs/zandbergen2021_arxiv2104.12548_cardan_grille.pdf` (peer copy `zandbergen_2021_cardan_grilles.pdf`, identical size).
- Hyde & Rugg project page (https://www.hydeandrugg.com/pages/codes/voynich/more-info): not read; `[UNVERIFIED]`.

### 3.2 Mechanism (a/b; Zandbergen 2021, read; Rugg 2004 as cited)
- A **table** of fragments in 3 columns: prefix, midfix/stem, suffix.
- A **grille** (Cardan grille) has *c* = 3 holes, one per column. The grille is placed on a row-position pattern so that each hole selects one fragment from its column; the three fragments are concatenated into a word. Empty fragments allowed.
- Number of grilles with *c* = 3 columns and *r* rows: `N = r^c − (r−1)^c`. Verified arithmetic: r=2 → 7; r=3 → 19; r=4 → 37; r=5 → 61.
- Table entries (secondary: from Zandbergen 2021 as summarised; a): r=2 → 1,358 entries; r=3 → 500; r=4 → 257; r=5 → 156 entries; r=5 yields ~9,500 word types and ~38,000 tokens.
- Wheel model (a for the arithmetic): three independent wheels of 24 fragments give 24³ = 13,824 words; 22 fragments give 10,648.

### 3.3 Parisel 2026 generator (verified spec, `literature/pdfs/arxiv2604.19762_layered_positional_directional_constraints.pdf`, §4)
Cardan grille generator: grille table rows × columns filled from column-specific pools; grille = binary mask of `nholes` column positions on a selected row; four modes: random (Rugg's original), shift, rotate, sequential (learned column distributions). Honest variants: row-sequential traversal of a 201,723-word English corpus with jump probability p ∈ {0.00, 0.05, 0.10, 0.30}. Five sensitivity sweeps (blank probability, hole count, table columns, column skew, table rows).

Result (a, Parisel 2026, verified text): neither the slot generator nor the Cardan grille generator reproduces all four signatures for Currier A or Currier B.

### 3.4 Assessment
- (b) Rugg's grille reproduces the appearance of a table-based word stream; the entropy and pattern signatures depend on table design.
- (c) Rugg's historical attribution (a hoax generator) is speculative. Zandbergen's 2021 analysis reports that the grille approach fails at least some of the statistics it was meant to match (per Zandbergen; not summarised further here).

---

## 4. Word-structure grammars (item 4)

### 4.1 Stolfi — crust, mantle, core (primary)
Files: `external/stolfi-grammar/word.grx` (52,563 bytes, 1,510 lines, last edited 2000-10-11), `Note-058.txt` (20,876 bytes, 2001-01-16). Wayback copies.

Format: each rule `COUNT FREQ CUMFREQ DEF`; `.` denotes concatenation and empty; non-terminals capitalised; EVA terminals lowercase. Frequencies are the observed frequencies in Stolfi's corpus.

Top-level (a, read from file):
- `Word` = NormalWord 33,827 (0.96398) | AbnormalWord 1,264 (0.03602).
- `NormalWord` = CrustPrefix.MantleCore.CrustSuffix 25,262 (0.74680) | WholeCrust 8,565 (0.25320).
- `MantleCore` = MantlePrefix.Core.MantleSuffix 16,855 (0.66721) | WholeMantle 8,407 (0.33279).
- `CrustPrefix` = CrP 20,665 (0.81803) | Q.CrP 4,597 (0.18197).
- `Core` = OGallows 0.81382 | OGallows.OE 0.18618.
- `OGallows` = Gallows 0.35657 | o.Gallows 0.57372 | y.Gallows 0.06971.
- `Gallows` = G 0.88478 | c.G.h 0.11522.
- `G` = t 0.34755 | p 0.07375 | k 0.55906 | f 0.01964.
- `R` = d 0.40034 | l 0.31763 | r 0.20410 | s 0.07297 | n 0.00412 | x 0.00083.
- `OE` = e 0.98506 | oe 0.01494.
- `OCH` = CH 0.95997 | o.CH 0.01504 | y.CH 0.02499.
- `CH` = ch 0.70158 | sh 0.29842.

Abnormal classes (a, lines 209–1510): `AbnormalWord` = Multiple 708 (0.56013) | GroveWord 213 (0.16851) | Weird 343 (0.27136); `Weird` → WeirdM, WeirdI, WeirdSE, WeirdOther.

Excluded from the grammar: `x v g j` and ligatures (Note-058).

Note-058 (a): predicted word frequencies (product of rule frequencies along the derivation) do not match observed frequencies, which Stolfi attributes to dependence between choices. The mismatch is documented; the grammar is a generator of types, not a calibrated frequency model.

Stolfi 2000 web page (a, read): normal words over 88 % of label tokens and over 96.5 % of all tokens; 459 tokens (1.3 %) non-outermost crust; `m` in 862 of 950 tokens preceded by `a` or `o` (91 %); `olkchody` = `ol-k-ch-od-y`; three-layer density profile unimodal.

Stolfi PMS 1997 (a, read): soft `{q a o y d s j m n r l i}`, hard `{t k sh ch p f cth ckh cph cfh e}`; f75r–f84v prefixes `-` 1,859, `qo-` 1,296, `o-` 607; midfix `-k-` 824, `-che-` 588, `-she-` 514; suffixes `-dy` 1,728, `-y` 1,239, `-aiin` 422.

Layer assignment (Stolfi; per v4j Note 006, secondary): crust = d l r s n x i m g; mantle = pedestals and ee; core = all gallows; a, o, e, y handled separately.

Enumeration and tally tools (`enum-derivations`, `parse-and-tally`): files saved, not run by me.

Critique (secondary, v4j Note 006 by Zattera): the grammar accepts ~1.4 × 10²⁰ word types against ~4,500 types in the manuscript.

### 4.2 Zattera — 12-slot grammar and SLOT MACHINE (primary: CEUR-WS Vol-3313; v4j Note 008)
Paper: Zattera, M., 2022, "A New Transliteration Alphabet Brings New Evidence of Word Structure and Multiple 'Languages' in the Voynich Manuscript", CEUR-WS Vol-3313 (International Conference on the Voynich Manuscript 2022, Malta); paper number `[UNVERIFIED]` (the PDF text does not show it). PDF: `literature/pdfs/zattera_2022_slot_alphabet_ceur.pdf` (peer copy `ceur_vol3313_zattera_slot_alphabet.pdf`).

Corpus statistics (a, abstract): 27,114 tokens; 2,617 types = 51.3 %. 86.6 % of tokens regular. Separable: 3,249 tokens (10.4 %) / 1,892 types (37.1 %). Unstructured: 954 tokens (3.0 %) / 596 types (11.7 %); 489 of unstructured types occur once. Slot structure: 12 slots; 9 of 12 slots contain 2–3 glyphs; each glyph in one or two slots; `d` in three; `e` and `i` only in slots 6 and 9 as runs of 1–3. Slot characters (Fig. 3) are raster only in the PDF.

**Figure 4 grammar (a, verbatim, from paper text):**
```
<BEGIN> → 0_d | 0_q | 0_s | 1_o | 1_y | 2_l | 2_r | 3_tpkf | 4_C | 4_S | 5_TPK | 7_d | 8_a
0_d → d: 4_C, 4_S
0_q → q: 1_o
0_s → s: 4_C
1_o → o: 2_r | 3_tpkf | 4_C | 5_TPK | 6_eEB | 7_d | 8_a
1_y → y: 3_tpkf | 4_C | 4_S
2_l → l: 3_tpkf | 4_C | 4_S
2_r → r: 8_a
3_tpkf → t,p,k,f: 4_C | 6_eEB | 8_a | 8_o | 11_y
4_C → ch: 6_eEB | 8_a | 8_o | 10_d | 11_y
4_S → sh: 6_eEB | 8_o
5_TPK → cth,cph,ckh: 6_eEB | 8_a | 8_o
6_eEB → e,ee,eee: 7_s | 8_o | 10_d | 11_y | <END>
7_d → d: 8_a | 8_o
7_s → s: <END>
8_a → a: 9_iJ | 10_l | 10_m | 10_n | 10_r
8_o → o: 10_d | 10_l | 10_r | <END>
9_iJ → i,ii: 10_n | 10_r
10_d → d: 11_y | <END>
10_l → l: 11_y | <END>
10_m → m: <END>
10_n → n: <END>
10_r → r: <END>
11_y → y: <END>
```
Note: `iii` presumed in class J — `[UNVERIFIED]`.

Zattera 2022 evaluation table (a, from paper; TP = true positives on types):
| Model | Strings | TP | P | R | F1 |
|---|---|---|---|---|---|
| Neal_1a | 87,480 | 535 | 0.006 | 0.104 | 0.012 |
| Neal_1b | 174,818 | 1,782 | 0.01 | 0.347 | 0.02 |
| Neal_2 | 1,311,345 | 1,049 | 0.001 | 0.204 | 0.002 |
| Stolfi | >1.4×10²⁰ | 4,527 | 0 | 0.881 | 0 |
| SLOT | 4,643,467 | 2,617 | 0.001 | 0.509 | 0.001 |
| SLOT_MACHINE | 3,110 | 1,113 | 0.358 | 0.216 | 0.270 |

Decision-tree page-section accuracy 92 % vs 54 % with random groups (§2.4 of paper).

v4j Note 008 (secondary, `https://mzattera.github.io/v4j/008/`, updated 22 Feb 2022, v4j v.9.0.0): SLOT MACHINE is Zattera's own state machine (earlier mis-attributed to Maxi; corrected). 62 % of tokens (21.6 % of types) in the concordance version. Grammar = Figure 4. Built with `BuildSlotStateMachine` (min edge weight 10; the min-weight-5 variant gives TP 1,194, P 0.371, R 0.232, F1 0.286; grammar `resources/analysis/slots/StateMachine05_grammar.txt`). Full extended table (Model | strings | TP | P | R | F1, from note): ROE 120 / 112 / 0.933 / 0.022 / 0.043; STOLFI 1.43×10²⁰ / 4,527 / 0.000 / 0.881 / 0.000; PALMER ∞ / 4,547 / 0.000 / 0.884 / 0.000; VOGT (recipes) 32,575 / 424 / 0.013 / 0.190 / 0.024; VOGT 32,575 / 565 / 0.017 / 0.110 / 0.030; PELLING ∞ / 259 / 0.000 / 0.050 / 0.000; PELLING_2 1,192 / 259 / 0.217 / 0.050 / 0.081.

Code-derived spec (a, read in full): `external/v4j/eclipse/io.github.mzattera.v4j-apps/src/main/java/io/github/mzattera/v4j/applications/slot/WordModelEvaluator.java`, `evaluateSlotMachine()`, lines 580–635. Author tag in the file: "Massimiliano 'Maxi' Zattera". The third argument of `addState` is not documented in the snippet; `[UNVERIFIED]` that `true` marks the final state (inferred from `<END>`).
```
INITIAL <BEGIN> -> 4_C 0_q 0_s 8_a 3_t|3_p|3_k|3_f 5_T|5_P|5_K 2_l 2_r 1_o 1_y 0_d 7_d 4_S
FINAL   <END>
state (emits)                 -> successors
10_r (r)                      -> END
4_S (S)                       -> 6_e|6_E|6_B, 8_o
3_t|3_p|3_k|3_f (p t f k)     -> 4_C, 11_y, 8_a, 6_e|6_E|6_B, 8_o
9_i|9_J (i J)                 -> 10_n, 10_r
11_y (y)                      -> END
10_d (d)                      -> 11_y, END
0_d (d)                       -> 4_C, 4_S
10_n (n)                      -> END
8_a (a)                       -> 10_l, 10_n, 10_r, 9_i|9_J, 10_m
10_m (m)                      -> END
10_l (l)                      -> 11_y, END
6_e|6_E|6_B (B e E)           -> 11_y, 10_d, END, 7_s, 8_o
7_d (d)                       -> 8_a, 8_o
5_T|5_P|5_K (P T K)           -> 8_a, 6_e|6_E|6_B, 8_o
2_l (l)                       -> 4_C, 3_t|3_p|3_k|3_f, 4_S
1_o (o)                       -> 4_C, 2_r, 8_a, 7_d, 6_e|6_E|6_B, 3_t|3_p|3_k|3_f, 5_T|5_P|5_K
0_q (q)                       -> 1_o
0_s (s)                       -> 4_C
2_r (r)                       -> 8_a
8_o (o)                       -> 10_l, 10_d, END, 10_r
1_y (y)                       -> 4_C, 3_t|3_p|3_k|3_f, 4_S
7_s (s)                       -> END
4_C (C)                       -> 11_y, 8_a, 10_d, 6_e|6_E|6_B, 8_o
```
Output: `m.emit().itemSet()` is passed through `SlotAlphabet.toEva` and scored by `evaluate("SLOT MACHINE", ...)`. The 23 emitting states and transitions above are the complete machine (a).

### 4.3 Brian Cham — curve-line system (primary blog post)
Post: https://briancham1994.com/2014/12/17/curve-line-system/ (published 2014-12-17; modified 2015-08-05). Read: lines 1–560 of the saved copy (`artifact://355`). Parts 1–4 partly read (Part 4 §4.1–4.5 read).

Rules (a):
- Base shapes: curve (base `e`) and line (small backward-sloping `i`-stroke). Four tail modifiers attach top or bottom; eight combinations = real EVA characters; bottom-right = `l`.
- Classes: [c] curve glyphs; [l] line glyphs; [a] both (`a`, `o`, bench-related); [E] everything else (transparent, deleted for evaluation).
- Structural hypothesis: letters neighbour only same type; [a] counts as c on the left and l on the right.
- Examples: `kchsy` = [Eccc]; `chodaiin` = [cccalll]; `ol` = [cl] nonconforming; `olkchey` = [clEccc]; `char` = [cal]; `cfcar` = [cal]; `am` = [al]; `ykeey` = [cEccc]; `or` = [cl] nonconforming.

Tests (a, from post):
- Part 2 test 1 (word endings `s r l y g m b n` after `e` (conforming for c) vs `i` (for l)): conforming vs nonconforming mean ratio 110.42 (David Jackson's independent figure 112.23); largest `-y` 665.17 (1,141.33). Ratios under 5 only for n < 50.
- Part 2 test 3.4 (`a` affinity): conforming n=15, mean 1,077.6 (SD 1,889.844) vs nonconforming mean 77.8 (SD 185.949); factor 13.85.
- Part 3 test 2 (significance): 40,779 words; 29,151 conforming (**71.49 %**). 1,000 random systems with the same category sizes: mean 45.58 %, median 43.80 %, SD 14.24 %. One-sample t-test p = 0.000; 95 % CI of difference −26.79 % to −25.02 %.
- Part 3 test 3 (natural languages forced onto the CLS): no sample reaches 71.49 %; the closest is Hawaiian with the fake Latin system at 45.30 %.
- Part 3 test 4 (David Jackson): Currier A 10,645 words, 4,040 nonconforming (37.95 %; 1,328 distinct, 32.87 %); Currier B 20,969 words, 5,870 nonconforming (27.99 %; 1,877 distinct, 31.97 %).
- Part 4 test 1 (Jackson): of nonconforming distinct words, 59.71 % (A: 793 / 1,328) and 59.45 % (B: 1,116 / 1,877) have exactly one inconsistency. Total 9,910 of 31,614 tested words invalid (31.35 %).
- Part 4 test 2 (Cham, genetic algorithm): most common aberrant glyphs `o, a, r, l`; the "vast majority" of common nonconforming words have `ol` or `or` at start/end (the sample is small; `[UNVERIFIED]` for the GA's convergence claims as they depend on a single run description).

Comparison section (Part 3 §3.8, a, from post): Stolfi hard-soft: not comparable (generative impossible). Stolfi crust-mantle-core: `[Ec]`, `[cc]`, `[cE]` conforming; `[lc]` and `[cl]` arise next to cores. Vogt grammar: mostly compatible except `ol`, `or`, `lo`, `la`, `ra`. Neal: incompatible (allows all nonconforming combinations); Pelling Markov: compatible except `olch`. Tiltman: nearly compatible except `or` and `ol`.

Caveats: the post's own transcription (`Takahashi`-based, per Test 4) and its word counts differ between parts (40,779 vs 31,614); both are as stated.

### 4.4 Palmer / Neal / Pelling generators (secondary via v4j Note 006)
Palmer (Pelling post, 22 Nov 2010 `ciphermysteries.com/2010/11/22/sean-palmers-voynichese-word-generator`; post body not fetched): regex
```
^ (q | y | [ktfp])* (C | T | D | A | O)* (y | m | g)? $
C = [cs][ktfp]*h*e*    T = [ktfp]+e*    D = [dslr]    A = ai*n*    O = o
```
Palmer claims 95 % (later 97 %) coverage (per Pelling). Zattera's finite version `(q|y|[ktfp]){0,4} (C|T|D|A|O){0,10}` with `C=[cs][ktfp]?(h|hh)?(e|ee|eee)?`, `T=[ktfp](e|ee|eee|eeee)?`, `A=a(i|ii|iii)?n?`: ~5×10²⁵ word types (secondary; Zattera's count).

Neal forum regex (`voynich.ninja/thread-762-post-6281`, secondary via Note 006): `^[qd_][aoy_][lr_][ktpfKTPF_][CS_][eE_][d][ao_][lrmn_][y_]` (C = ch, S = sh, E = ee, KTPF = complex gallows).

Neal Cipher Mysteries version (secondary): `^ (d|k|l|p|r|s|t)? (o|a)? (l|r)? (f|k|p|t)? (sh|ch)? (e|ee|eee|eeee)? (d|cfh|ckh|cph|cth)? (a|o)? (m|n|l|in|iin|iiin)? (y)? $`. Pelling notes Neal's generator lacks `p` and `f` and is loose ("ddeeeeiiin" accepted).

Pelling 2010 Markov state machine: ≤1,192 word types; infinite via column-3 loop (v4j Note 006).

### 4.5 Tiltman, Emma May Smith, Mauro's slot grammar (secondary)
- Tiltman 1967 (quoted via v4j Note 006; primary not read): each symbol has its own place in an "order of precedence" within words; `o` and `y` can occupy two functionally different places.
- Emma May Smith, Agnostic Voynich blog: "A New Word Structure" (6 May 2019, https://agnosticvoynich.wordpress.com/2019/05/06/a-new-word-structure/); earlier model March 2015 (primes, bodies, tails). 2019 model: 97 % of words have 1–3 syllables; body rank 1, 2 or 3; coda after last body; `i` only in coda. Ponzi splits Rank 1 into Rank 0 (`so, qo, o, a, y`) and Rank 1. (Secondary, blog.)
- Smith & Ponzi 2019 (Cryptologia; preprint `literature/pdfs/smith_ponzi2019_glyph_combinations_preprint.pdf`): after `y`-final, `q`-initial 3,479 observed vs 1,964 expected; `a`-initial 112 vs 780 expected. (Numbers from the preprint, which I did not re-read at page level; `[UNVERIFIED]` at page level.)
- Voynich.ninja thread-4418 (Mauro, 27 Nov 2024, "A family of grammars for Voynichese", secondary): "EmmaSmith-Lanzini" slot grammar: slot 1 `q s d`; slot 2 `o y`; slot 3 `l r`; slot 4 `t k p f`; slot 5 `ch sh`; slot 6 `cth ckh cph cfh`; slot 7 `e ee eee`; … BASIC grammar 48.7–50.58 % coverage; EXTENDED 88.45 % (92.79 % excluding rare `g`/`v`). (Forum; `[UNVERIFIED]` for exact percentages.)

### 4.6 v4j repository (`external/v4j/`)
Clone of https://github.com/mzattera/v4j (Zattera's Java Voynich analysis library; source of notes 006 and 008). HEAD `dd061388e2e9e5330abcad84b5755195c05d01d2` (commit date 2026-10-25 13:16:24 +0100), obtained with `git clone --depth 1 https://github.com/mzattera/v4j external/v4j` (a fresh path after two failed clones). The repo is the Java library with KNIME, eclipse, docs, and resources directories. Run: open the eclipse project or compile `io.github.mzattera.v4j-apps` (not run). The HEAD is the current upstream state, which may be newer than the notes' pinned dates (Note 008 updated 22 Feb 2022); the notes are cited from their web pages as secondary, and the `WordModelEvaluator` code is the primary source for the SLOT MACHINE spec (§4.2).

### 4.7 Comparative summary (item 4)
- (a) Zattera's SLOT MACHINE (F1 0.270; precision 0.358) is the best precision/recall balance among the tested models. Plain SLOT has recall 0.509 but precision 0.001 (too many strings).
- (a) Stolfi and Palmer accept nearly every manuscript type (recall ≈ 0.88) at the cost of ~10²⁰ or more strings (precision ~0).
- (c) Whether any of these grammars reflects the scribe's process is contested; see §6.

---

## 5. Historical 15th-century cipher practice (item 5)

Scope note: this section relies on sources I could read, mostly the CEUR-WS Vol-3313 Hermes 2022 paper (read) plus search summaries. Items not confirmed are `[UNVERIFIED]`.

### 5.1 Trithemius, *Polygraphia* (Hermes 2022, read)
- Hermes, J., "Polygraphia III: The cipher that pretends to be an artificial language", International Conference on the Voynich Manuscript 2022 (Malta), CEUR-WS Vol-3313 (paper number `[UNVERIFIED]`; `literature/pdfs/ceur_vol3313_hermes_polygraphia3.pdf`).
- Hermes states the Polygraphia is "from 1506" and cites Trithemius, *Polygraphia libri sex*, Haselberg, Basel, 1518 (Hermes ref. [17]). Other sources give a composition date of 1508 (`[UNVERIFIED]`). Printed 1518 is consistent with both.
- Steganographia: written 1499/1500 (Hermes, secondary to Trithemius scholarship); Steganographia printed Frankfurt 1606 (Hermes ref. [18]).
- Polygraphia books I–II: Ave Maria (Hail Mary) cipher; 383 columns in P.I and 308 in P.II (Hermes; a from text).
- P.III: "replacement words" that look like inflected forms of one stem; P.IV: fixed endings with varied stems; P.IV places the plaintext letter in second position (steganographic). P.V: tabula recta (polyalphabetic; Hermes calls Trithemius one of three inventors of polyalphabetic substitution).
- Table 2 (Hermes, read): P.III-5 column `a→pasa, b→pase, c→pasi, d→paso, e→pasu, f→pasan, g→pasen, h→pasin, i→pason, k→pasun, l→pasaŊ, m→paseŊ, n→pasiŊ, o→pasoŊ, p→pasuŊ, q→pasal, r→pasel, Ŋ→pasil, t→pasol, u→pasul, x→pasar, y→paser, z→pasir, w→pasur`. (a; Hermes Table 2.) Example from Hermes: "secret" with column P.III-5 only → `pasil pasu pasi pasel pasu pasol` ("a very repetitive text").
- Hermes simulation (a, Tables 3–4): P.III-all (132 columns) and P.III-small (10 columns) compared with Dee, Dante, Paracelsus, Caesar and VMS A/B.
  - Word entropy h_words: Dee 9.27; Dante 9.66; Paracelsus 8.93; VMS A 9.88; VMS B 9.89; P.III big 10.74; P.III small 6.52.
  - h2: Dee 3.29; Dante 3.11; Paracelsus 3.14; VMS A 2.17; VMS B 2.01; P.III big 2.90; P.III small 1.90.
  - h1 − h2: VMS A 1.68; VMS B 1.87; P.III big 1.10; P.III small 1.67.
  - Minimal pairs: VMS A 35.32; VMS B 30.25; P.III big 11.12; P.III small 222.23. Word repeated: VMS A 9.59; VMS B 8.46; P.III big 1.36; P.III small 25.65.
- Hermes conclusion (a/b): "a cipher that replaces individual letters with invented words that are very similar to each other has the potential … to approximate the statistical properties of Voynichese." The selection process (how a medieval encryptor picks columns) is not modelled (c).

### 5.2 Alberti, polyalphabetic disc (secondary)
- Alberti's cipher disc c.1466–67 (Voynich Ninja archive thread-4712, https://www.voynich.ninja/archive/index.php/thread-4712.html; secondary). `[UNVERIFIED]` at primary level.

### 5.3 Fontana, *Bellicorum instrumentorum liber* (secondary)
- Munich BSB Cod.icon. 242, c.1420; ~140 illustrations; partly substitution-enciphered captions (Neal page http://philipneal.net/voynichsources/fontana_cipher_manuscripts/; historyofinformation.com id 2459). arXiv:1304.4588 (Fontana; not read). `[UNVERIFIED]` for exact caption-cipher details.

### 5.4 Tranchedino (`[UNVERIFIED]`)
The claim that a Sforza chancery key notebook (ÖNB Cod. 2398, Vienna) records cipher tables could not be confirmed from a reliable source in my searches. Excluded from findings.

### 5.5 Radiocarbon context (secondary)
Parchment radiocarbon 1404–1438 (2009 University of Arizona tests, as reported by Cipher Mysteries, 9 Feb 2012, https://ciphermysteries.com/2012/02/09/the-mystery-of-the-voynich-manuscripts-cipher). Secondary; primary report not read.

### 5.6 Naibbe's historical framing (secondary)
Greshko 2025 names the cipher after a late-14th-century Italian card game (Pratesi 1987; Wintle 1996a). Card records in Italy 1377 (Florentine prohibition) (secondary).

### 5.7 Not verified / excluded
Mantua 1401, Codex Urbinate, Hildegard, Tironian notes, Lull wheels: not confirmed in any source I read; excluded.

---

## 6. Other 2020–2026 generators and ciphers (item 6)

### 6.1 Parisel 2025 and 2026 (primary)
- Parisel 2025: arXiv:2509.10573 (`literature/pdfs/parisel_2025_directionality_arxiv_2509.10573.pdf`; read in part only): language-independent n-gram perplexity asymmetry, consistent right-to-left optimisation (secondary summary of the 2026 paper's abstract).
- Parisel 2026: arXiv:2604.19762v2 (16 Jun 2026; cs.CL), "Evidence of Layered Positional and Directional Constraints in the Voynich Manuscript: Implications for Cipher-Like Structure" (`literature/pdfs/arxiv2604.19762_layered_positional_directional_constraints.pdf`; read in full spec sections).
  - Abstract (a): right-to-left optimisation within words; left-to-right dependency at boundaries; 97 % of cross-boundary MI within within-class transitions; 80.6 % end→start class transition rate; Zipfian boundary distribution; neither generator class reproduces all four signatures for Currier A or B.
  - Table 1 targets (a): Currier A — E→S 71.0 % (adaptive interval [56 %, 86 %]); Se = 3, Ee = 3; cross-boundary MI 0.5856 (threshold ≥0.29); Zipfian (R² = 0.863, CV = 1.45); corpus 9,892 words. Currier B — E→S 64.3 % ([50 %, 79 %]); Se = 3, Ee = 7; MI 0.4980 (≥0.25); Intermediate (R² = 0.805, CV = 1.53); corpus 19,640 words.
  - Slot generator: lexicon ~1,000 cipher words from prefix/suffix slot pools; Zipf weights; sparse Markov chain with boundary-pair preferences. Parameters: bridge zone size (E→S), Markov top-k (MI), Zipf exponent. 12 ablation conditions; 7 sensitivity sweeps S1–S7. 20 seeds per configuration; bootstrapped means and 95 % CIs.
- Peer note: Parisel generators are not runnable from the paper alone; code not located (`[UNVERIFIED]` whether a repository exists).

### 6.2 Turenne 2026 — pastiche (primary abstract; preprint)
- Turenne, N., "A Generative Grammar Underlying the Voynich Manuscript, the Pastiche Hypothesis: Evidence from Large Language Models", arXiv:2609.20835 (published 28 Jul 2026; cs.CL). Peer copy `literature/pdfs/turenne_2026_pastiche_arxiv_2609.20835.pdf` (4.5 MB). Body not read by me.
- Abstract (a, read): position-dependent probabilistic grammars on a newly transliterated corpus; symbols behave as letters, not syllabic units; word-length distributions resemble syllable structures; closer to Hebrew/Arabic phonetics; Zipf-like distributions; extremely low probabilities for repeated initial-letter sequences; plant images correspond to Pseudo-Apuleius herbals.
- Claims a pastiche of contemporary knowledge. Unreviewed preprint. (c)

### 6.3 Rozanova & Temerev 2026 — BPE units vs slots (primary, read in part)
- arXiv:2608.17096v1 (17 Aug 2026), "A Glyph Is Not a Letter, a Token Is Not a Word, a Space Is Not a Space." PDF `literature/pdfs/arxiv_2608.17096_rozanova_temerev_glyph_not_letter.pdf`.
- Verified claims (a): every compound unit learned by 64 BPE merges is a legal string of Zattera's 12-slot template and 98 % of their occurrences are paths through his grammar; only five are slot characters; a third of occurrences cross Stolfi's layer boundaries; trough at 64 merges across seeds.
- Table (a, verified): h2 / D64 / Order / Hapax / Edge / Edit-1 / Differential / Crossing. Voynichese 2.69 / 1.05 / 0.79 % / 70 % / 0.197 / 1.12 / −0.15 to +0.08 / 2.5 %. Naibbe of Latin (Caesar) 2.71 / 1.03 / 1.25 % / 41 % / 0.006 / 0.82 / +0.00 / 2.2 %. Naibbe (Pliny) 2.71 / 1.04 / 1.06 % / 42 %. Self-citation generator (3 seeds) 2.6–2.7 / 0.65–0.86 / 0.5–0.6 % / 59–60 % / 0.006–0.009 / 1.06–1.23 / −0.02 to +0.02. Latin narrative 3.44 / 1.24 / 4.00 % / 59 % / 0.033 / 0.43. Synthetic homophonic ciphers: D64 0.8–1.1; differential +0.13 to +0.52; crossing 3.8–12.4 %.
- Conclusion (b, authors'): both Naibbe and the self-citation generator reproduce the 2.7-bit conditional entropy; the Voynich order share and hapax profile differ. (c for interpretation.)

### 6.4 Timm 2016 and Timm & Schinner 2020/2023 (peer-saved; not read)
`timm2016_co_occurrence_arxiv1601.07435.pdf`, `timm_schinner2020_generating_algorithm.pdf`, `timm_schinner2023_text_creation_hypotheses.pdf` are present in `literature/pdfs/`. Not read in this pass; contents not summarised.

### 6.5 Forum and press items (secondary; `[UNVERIFIED]`)
- Voynich.ninja portal (https://www.voynich.ninja/portal.php?page=2): "quimqu" program (18 Oct 2026): writes fake Voynich with same page/paragraph/line structure; learns tables from ZL3b rules; reproduces 58 of 64 measures vs 33 of 64 for an earlier three-rule generator; "reproduced" = within 25 % of real; odd-folio training, even-folio test. Unreviewed.
- Voynich.ninja thread-5745 (May 2026) "Output from a Voynich generator I'm working on": bigrams insufficient, trigrams needed; both need an extra spacing tweak.
- "Did AI Decode" (neuralgrimoire.com): as of 31 Oct 2026 no AI-generated translation accepted by specialists (search summary only).
- Press 2026 (secondary): Artnewspaper (7 Jan 2026), LiveScience, sci.news, archaeologymag (2026/01), Debrief, IFLScience; Pageandprovenance blog "Voynich Manuscript Latest Research: What We Know in 2026".
- Pelling, "Voynich Q20: Neal Keys update" (4 Nov 2026, https://ciphermysteries.com/2026/11/04/voynich-q20-neal-keys-update): left key `-dy` 41 % vs 32 % expected; right key `o-`/`qo-` 61 % vs 52 % expected (secondary; blog).

### 6.6 Other peer-saved 2016–2026 papers (not read by me)
`hauer_kondrak_2016_tacl_anagrams.pdf`, `montemurro_zanette2013_voynich_keywords.pdf`, `sterneck_polish_bowern_2021_topic_modeling_arxiv.pdf`, `herrmann_pahlavi`, `gaskell_bowern_*`, `ceur_vol3313_*` (11 files). Listed for the lead investigator's reference; not summarised here.

---

## 7. Open items and disagreements
1. Naibbe paper: primary Cryptologia text not read (paywalled). Dice claim `[UNVERIFIED]`.
2. Timm 2014 implementation: Java files `CurveLineCanFollow.java`, `PseudoRandomNumberGenerator.java`, `AbstractBaseGroupMorpher.java`, `Config.java`, `StatisticHelper.java`, `GlyphGroup.java`, `Constants.java` not read. Reproducing the output stream requires the PRNG.
3. Cham primary PDF not located; Part 4 partly read.
4. Rugg 2004 full text unreadable; grille counts rely on Zandbergen 2021.
5. Trithemius composition date: 1506 (Hermes) vs 1508 (other secondary) — conflicting; `[UNVERIFIED]` for 1508.
6. Stolfi frequency mismatch (Note-058) is documented; the grammar is not a calibrated frequency model.
7. Zattera SLOT vs SLOT MACHINE: the state machine is the one that improves precision; plain SLOT's recall is inflated by its size (4.6 M strings).

## 8. Files written
- `literature/04_generative_and_cipher_models.md` (this file)
- Clones: `external/naibbe/`, `external/selfcitation/`, `external/v4j/` (HEAD `dd061388`), `external/stolfi-grammar/`, `external/naibbe-zenodo/` (untracked)
- PDFs (mine): `literature/pdfs/timm2014_arxiv1407.6639.pdf`, `literature/pdfs/greshko2025_naibbe_supplementary_1-4.pdf`, `literature/pdfs/zattera_2022_slot_alphabet_ceur.pdf`, `literature/pdfs/zandbergen2021_arxiv2104.12548_cardan_grille.pdf`, `literature/pdfs/arxiv2604.19762_layered_positional_directional_constraints.pdf`, `literature/pdfs/arxiv_2608.17096_rozanova_temerev_glyph_not_letter.pdf`, `literature/pdfs/stolfi_2025_properties_part2_word_structure.pdf`, `literature/pdfs/smith_ponzi2019_glyph_combinations_preprint.pdf`
- Peer-saved PDFs referenced but not owned by me: Timm & Schinner 2020/2023, Timm 2016, Turenne 2026, Parisel 2025, Hermes 2022 (ceur_vol3313_hermes_polygraphia3.pdf).
