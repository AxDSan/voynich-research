# The Voynich Manuscript: investigation report

Beinecke MS 408. Work done 9–10 November 2026 in this folder. Everything quoted from my own
measurements can be regenerated (`analysis/`, tables in `analysis/out/tables.md`); everything
quoted from others is sourced in `literature/`. Resource index: `RESOURCES.md`.

## 0. Bottom line

**Not deciphered.** Nobody has produced a reading that survives testing, and I did not either.
What this investigation adds is evidence about *how the text was made*, and it points one way:

> The text was composed on the page, stretch of line by stretch of line, by scribes following a
> learned glyph-level habit. It was not copied or enciphered from a pre-existing running text by
> any of the mechanisms that can be tested. The most probable reading is that there is nothing
> to read: a book made to look like a book of secret learning.

My estimate, as judgment rather than measurement: meaningless or non-linguistic text composed in
place, about 80%; a meaningful notation outside every family tested so far (heavy nulls or
steganography, a private mnemonic system, a non-linear layout code), about 15%; an ordinary
language in an unknown script or a classical cipher, under 5%; a forgery later than the 15th
century, under 1% (the parchment dates to 1404–1438 and the object's history is continuous from
the early 1600s). A second round of four experiments, done after the first version of this
report, did not move these numbers; what it changed is in items 1, 2 and 6 and in section 8.

The results that carry this, each detailed in section 4:

1. **The link between consecutive words weakens wherever the writing was interrupted.** The
   last glyph of a word predicts the first glyph of the next (0.14 bits in Currier A, 0.25 in
   B); this "edge coupling" is the one measured property that no published generator or cipher
   reproduces. Its strength, with the mix of glyphs held out and 1 as the average inside a
   line, is 1.4 at the closest fifth of gaps between words, 0.7–0.8 at the widest fifth,
   0.3–0.4 across a drawing that interrupts the line, and 0.1 across a line break, in A and B
   alike. Real scribes also space words by grammar (in 48 Latin psalters a preposition sits
   close to its noun), and that moves the link too, by a sixth to a half as much.
   *Correction:* the first version reported a sixfold fall of the coupling with the gap.
   About half of that fall is the glyph mix changing with the gap, not the link weakening.
2. **For scribes 2 and 3, a pause to recharge the pen weakens it.** With pen dips located
   from ink contrast on the Beinecke scans, word pairs that straddle a dip keep 0.49
   [0.36, 0.63] of the link, at every gap width; pairs at a downward step of the ink, the
   placebo, keep 0.93 [0.73, 1.14]. The pair before a dip and the pair after it are normal.
   Scribe 1 shows no such effect, one robustness check does not confirm it, and no real
   manuscript was available as a control (section 4.1).
3. **People writing gibberish do this; machines do not.** Measured writer by writer in the
   Gaskell and Bowern (2022) samples of human-written meaningless text, the same coupling is
   +0.059 bits [0.034, 0.085]. Voynich scribe 1 is at +0.053, scribe 3 at +0.124, scribe 2 at
   +0.163. The Naibbe cipher gives 0.000 and the self-citation program +0.018.
4. **A cipher of the Naibbe type can be broken without its tables, and Voynichese does not
   break.** A two-stage blind attack (unsupervised affix segmentation, then EM against a letter
   model) recovers 92–96% of the plaintext letters of Naibbe ciphertexts, published tables or
   relabelled, and 82–92% when each letter has 20 homophones per position built from Voynich's
   own affix strings; it works for Latin, Italian, German, Greek, Turkish, Arabic and Hebrew
   plaintext. Real ciphers score 0.2–0.5 bits per token under their own language (Hebrew
   needs the letter-trigram model to get there). Voynichese
   scores 0.01–0.11 under 20 language models, and an imitation with no content that carries
   only the edge coupling scores most of that (section 4.3). Two 2026 papers reported that
   they could not test this family.
5. **Glyph-for-letter readings are no better than noise.** A homophonic substitution solver
   decodes Voynichese into ten languages about as well as it decodes content-free Markov
   imitations of Voynichese: 11–33% of decoded words are dictionary words, against 5–28% for
   the imitations and 68–87% for real ciphertexts.
6. **Nothing in the text follows the pictures.** Thirteen page pairs that the transcribers
   mark as showing the same plant share less vocabulary than random page pairs of the same
   scribe (mean percentile 0.33, chance 0.5). The zodiac labels, about 30 around each sign,
   are neither a counting sequence nor a shared stock of names: tests that give z between 3.5
   and 20 on corrupted numerals laid out in the same rings give −0.4 to +1.5 on the labels.

Three things remain unexplained and are the honest residue: the labels are a distinct register
(59% begin with `o`); the edge coupling in scribes 2 and 3 has a more regular
consonant/vowel-like alternation than any text I compared it with, human gibberish included;
and scribe 1's link ignores pen dips while that of scribes 2 and 3 does not.

## 1. The object

Sourced and graded in `literature/01_physical_provenance.md`; the points that constrain any theory:

| Fact | Value | Source |
|---|---|---|
| Parchment date | 1404–1438 (95%), four samples from different bifolia | Univ. of Arizona AMS (Hodgins), announced 2011 |
| Materials | calfskin; iron-gall ink for text and drawing outlines; azurite, copper green, red ochre; not a palimpsest | McCrone Associates 2009; Yale 2014 |
| Size | 102 surviving leaves of at least 116 (14 folio numbers missing), 227 text pages, about 38,000 words | voynich.nu; this study: 39,026 tokens in ZL3b |
| Scribes | five hands; Scribe 1 writes Currier "language" A, Scribes 2–5 write B | Davis 2020 |
| Production | written bifolio by bifolio, text after drawing outlines, paint later; present binding order is not the original order | Zandbergen; Davis 2020; Layfield & Davis 2026 |
| Earliest owners | Jacobus Horcicky de Tepenecz (ex libris, after 1608); Georg Baresch (letter to Kircher, 1639); J. M. Marci, who sent it to Kircher in 1665/66 and reported the Rudolf II / 600 ducats story second-hand | APUG letters; voynich.nu |
| Later history | Jesuit Collegium Romanum; bought by Wilfrid Voynich 1912; H. P. Kraus 1961; Beinecke 1969 | voynich.nu |
| Non-Voynich writing | month names on the zodiac pages in a Romance (Occitan/Catalan/N. French-like) spelling; German words on f116v and elsewhere; colour note "rot" | voynich.nu; Davis |
| Imagery | swallow-tail battlements (northern Italy / Alpine), crossbow Sagittarius (German-area parallels), balneological and alchemical-herbal traditions | Zandbergen; Touwaide; Clemens ed. 2016 |

What this fixes: early 15th century; several trained scribes working together; somewhere in
the zone between northern Italy and southern Germany. It excludes Roger Bacon, Leonardo, Dee
and Kelley, any New World content, and a forgery by Voynich on new material.

## 2. What the text looks like

My measurements on the Zandbergen–Landini transliteration (ZL3b, 2025), with the comparison
texts cut to the same length and, where layout matters, poured into the manuscript's own
line template. Full tables: `analysis/out/tables.md`.

| Property | Voynichese | Natural languages (7 texts) | Naibbe cipher of Latin | Self-citation generator |
|---|---|---|---|---|
| Conditional glyph entropy h2, bits (EVA; CUVA in brackets) | 2.12 (2.39) | 3.10–3.31 | 2.08 | 2.06 |
| Word types in 30,000 tokens / share occurring once | 6,300 / 68% | 2,100–11,500 / 40–65% | 5,250 / 43% | 4,590 / 53% |
| Unigram word entropy, bits | 10.1 | 8.0–12.3 | 10.1 | 9.6 |
| Next word predicted from previous word, held-out gain, bits/word | 0.035 | 0.32–1.58 | 0.015 | 0.027 |
| Glyph-level order information, interior words, bits/word | 0.47 | 0.95–2.80 | 0.42 | 0.18 |
| Edge coupling per writer, bits (section 4.2) | 0.05–0.16 | 0.03–0.19 | 0.00 | 0.02 |
| Adjacent words one edit apart | 3.5% | 0.2–1.8% | 1.2% | 4.5% |
| Paragraphs opening with a gallows glyph (p, t, k, f) | 85% | n/a | 0 | 0 |
| Line-initial words: `y`, `s` enriched 4.8×, `ch` 0.22× | yes | none | none | none |
| Words with `p` or `f`: first line of a paragraph vs other lines | 18.5% vs 1.2% | n/a | n/a | n/a |

These reproduce the literature (Bennett 1976; Currier 1976; Reddy & Knight 2011; Lindemann &
Bowern 2021; Rozanova & Temerev 2026; Schwartz 2026). In words:

- **Glyphs are not letters.** Their sequence is far more predictable than letters of any
  language, because every word follows one rigid template (`q o | l r | k t p f | ch sh | e.. |
  d s | a o | i.. | n r l m | y`, each slot optional). A one-to-one substitution cannot
  change this number.
- **Words look like a vocabulary.** Count, frequency spread and rare-word tail are those of a
  real text, and more "open" than either imitation.
- **Words do not behave like words.** Knowing a word says almost nothing about the next one:
  0.035 bits against 0.3–1.6 for prose, verse and scripture at the same length.
- **The page is part of the grammar.** Paragraph starts, line starts, line ends and first
  lines have their own glyph statistics. In first lines `p`/`f` rise from 1.3% to 19.5% of
  words while `k` falls from 25% to 13% (Currier A): the ornate gallows largely stand in for
  `k` at the top of a paragraph.
- **Two "languages" that are one continuum.** Two-means clustering of pages on glyph-pair
  frequencies recovers Currier's A/B split on 98% of pages, but the first principal component
  runs smoothly from herbal A through pharma A, the astronomical and zodiac pages, herbal B
  and the star paragraphs to the balneological pages (`analysis/figs/fig06_pc1_continuum.png`).

## 3. What has been tried

`literature/03_claimed_solutions.md` catalogues 53 claims from 1912 to November 2026, with the
published glyph tables where they exist. The pattern is constant:

- Newbold (1921), Feely (1943), Strong (1945), Brumbaugh (1970s), Stojko (1978), Levitov
  (1987), Banasik (2003), Gibbs (2017), Ardıç (2018), Cheshire (2019), Hannig (2020) and the
  2023–2026 "AI decoded it" announcements each read a few words or lines, with free choice of
  vowel insertion, anagramming, abbreviation expansion or language switching. None translates
  running text reproducibly; several are contradicted by the radiocarbon date.
- Bax (2014) reads about ten labels by plant and star identification and graded his own result
  "provisional".
- Hauer & Kondrak (2016) ranked Hebrew first with an anagram model and said themselves that
  the output may be an artefact of anagramming.
- Rugg (2004) and Timm & Schinner (2020) showed that meaningless text with many Voynich
  statistics can be produced by hand; Greshko (2025) showed the same for a hand-operated
  verbose homophonic cipher (Naibbe) and stated that it is "almost certainly not" the method
  used.
- In 2026 three groups put readings and generators on a common footing. Rozanova & Temerev:
  glyphs are not letters, tokens not words, spaces not uniform; a cipher and a generator both
  reproduce four of the features, neither reproduces the edge coupling or the rare-word tail.
  Zhang & Sheng: copying models predict held-out statistics better than single-key ciphers.
  Schwartz: every mechanical reading in 18 languages fails on held-out pages; a keyless
  procedure of reuse, a little copying and letter-habit coinage reproduces nearly all summary
  statistics of the two main scribes, "but not the coupling between adjacent words' edge
  glyphs"; and for Naibbe-type ciphers with fresh tables his solver had "no demonstrable
  recovery in 1,370 trials", so that family could be neither excluded nor supported.

The two gaps named at the end of that list are where I worked.

## 4. New evidence

### 4.1 The link between words weakens wherever the writing is interrupted

*This section was revised after four follow-up experiments. The first version read the fall of
mutual information with the gap as a fall in the strength of the link; about half of it is
not (see "Glyph mix against strength" below).*

**Definition.** For two consecutive words on a line, X = last glyph of the first, Y = first
glyph of the second (glyph units: benches, `i`-runs and `e`-runs merged). Edge coupling =
mutual information I(X;Y) minus its mean over within-line shuffles. It is strictly a
next-word effect: 0.20 bits at distance 1, 0.011 at distance 2, 0.007 at distance 3; the
reverse pairing (first glyph of one word, last glyph of the next) gives 0.012. With uncertain
spaces joined and both words at least three glyphs long it is 0.07 (A) and 0.15 (B). About 60%
of it in B is a two-class rule: after a word ending in `y`, `l`, `d`, `o` the next word starts
with one of `q l d k t r s p f` 57% of the time; after `n`, `r`, `s`, `m` only 17% of the time.

**Line breaks.** The pair formed by the last word of a line and the first word of the next
line: 0.001 bits in A, 0.014 in B. Within a line a word ending in `y` is followed by a
`q`-word 33% of the time against 8% otherwise (B); across the line break, 17% against 14%.

**Physical gap** (`analysis/figs/fig04_gap_coupling.png`). The vms-spatial dataset links
every ZL token to its word rectangle. For pairs separated by an unambiguous ("certain")
space, both words three glyphs or longer:

| | closest fifth | 2nd | 3rd | 4th | farthest fifth | slope, bits per box height (95%, page bootstrap) |
|---|---|---|---|---|---|---|
| Currier A, n = 5,686 | 0.229 | 0.128 | 0.048 | 0.040 | 0.031 | −0.60 to −0.37 |
| Currier B, n = 14,142 | 0.385 | 0.271 | 0.178 | 0.091 | 0.059 | −0.87 to −0.70 |
| Scribe 1 | 0.234 | 0.121 | 0.052 | 0.025 | 0.044 | −0.60 to −0.35 |
| Scribe 2 | 0.422 | 0.265 | 0.196 | 0.094 | 0.090 | −0.89 to −0.60 |
| Scribe 3 | 0.391 | 0.260 | 0.165 | 0.091 | 0.036 | −0.98 to −0.79 |

Checks, all in `analysis/a16*.py`:

- *Glyph shapes.* Removing additive effects of the final glyph, the initial glyph and the page
  on the gap (R² 0.27–0.30) leaves the decline: B 0.33, 0.22, 0.19, 0.17, 0.12, 0.10 by residual
  sextile; A 0.16, 0.12, 0.07, 0.05, 0.03, 0.02. A simulation with independent glyphs and
  gap = f(final) + g(initial) + noise produces at most 0.02 bits (reviewer's null).
- *Independent gap measurement.* Ink-to-ink gaps from the Beinecke scans: B 0.36, 0.20, 0.16,
  0.11, 0.10; A 0.16, 0.10, 0.09, 0.07, 0.06.
- *Split words.* Pairs whose concatenation occurs elsewhere as a single word (`ol`+`keedy`)
  are 6–8% of the closest fifth and 1.4–1.6% of the farthest. Without them: B 0.40, 0.28,
  0.18, 0.11, 0.06; A 0.23, 0.13, 0.06, 0.03, 0.04.
- *Unmistakable spaces only* (gap at least half a box height): B 0.13, 0.08, 0.06 by tercile.
- *Level.* In the closest third of B pairs the edge glyphs share 0.34 bits while word identity
  (250 commonest words) shares 0.11. The coupling is between glyphs, not between particular words.

Caveat: the rectangles and the space decisions are human readings of the page. At the very
smallest gaps a transcriber's decision to mark a space may itself depend on the glyph pair.
The decline continues among clearly separated words and with ink-measured gaps, which this
cannot explain.

**Glyph mix against strength** (`analysis/e6_link_strength.py`, `e3_decay_law.py`;
`analysis/figs/fig11_link_strength.png`; tables T11, T11b). Mutual information depends on two
things: how strongly last and first glyph are associated, and which glyphs are present. The
mix changes with the gap. In B the closest fifth of gaps precedes words in `q`, `o`, `l`, `ch`
and `a` in comparable numbers (12–15% each); the widest fifth precedes a word in `o` 41% of
the time. Where nearly every next word starts the same way, there is little for the previous
word to predict, whatever the strength of the association. The checks above remove additive
effects of glyph shape on the gap. They do not remove this.

To separate the two I fitted one association table per dialect and gave every context its own
first-glyph distribution and one number: the strength of the association there (1 = the average
within a line, 0 = no link). Odds ratios do not depend on the mix, so this number is free of it.

| Context | A: pairs | A: strength [95%] | B: pairs | B: strength [95%] | B: MI measured | B: MI that the mix alone implies |
|---|---|---|---|---|---|---|
| Closest fifth of gaps | 1,418 | 1.46 [1.38, 1.57] | 3,312 | 1.36 [1.30, 1.42] | 0.480 | 0.296 |
| 2nd | 1,321 | 1.27 [1.18, 1.39] | 3,381 | 1.15 [1.09, 1.22] | 0.300 | 0.243 |
| 3rd | 1,371 | 1.02 [0.93, 1.17] | 3,199 | 1.01 [0.93, 1.09] | 0.217 | 0.216 |
| 4th | 1,338 | 0.95 [0.84, 1.10] | 3,078 | 0.79 [0.73, 0.88] | 0.120 | 0.169 |
| Widest fifth | 1,353 | 0.81 [0.67, 1.01] | 3,213 | 0.67 [0.60, 0.78] | 0.073 | 0.109 |
| Uncertain space | 405 | 1.40 [1.14, 1.58] | 928 | 1.39 [1.19, 1.48] | 0.518 | 0.291 |
| Across a drawing | 453 | 0.42 [−0.03, 0.76] | 191 | 0.33 [−0.03, 0.56] | 0.040 | 0.108 |
| Across a line break | 1,237 | 0.14 [−0.01, 0.25] | 1,921 | 0.09 [−0.01, 0.18] | 0.009 | 0.151 |

(Pairs at pen dips and at downward ink steps are taken out of the gap rows; see below. The
last column is the mutual information that a single association table gives with each
context's own glyph mix.)

- The link does weaken with the gap inside a line: by a factor of 1.8 in A and 2.0 in B from
  the closest to the widest fifth. Scribes 1, 2 and 3 agree (1.46 → 0.85, 1.51 → 0.73,
  1.40 → 0.62). The two-class rule shows the same in plain odds ratios: 5.5 to 1 at the
  closest fifth and 2.3 to 1 at the widest in A, 20 to 1 and 3.7 to 1 in B.
- The sixfold fall of mutual information overstates it. The mix alone takes B from 0.30 to
  0.11 bits and A from 0.14 to 0.07.
- As a prediction test on held-out pages, with every model given its own first-glyph
  distribution per gap fifth, letting the association decay with the gap beats a constant
  association by 0.011 bits per pair [0.008, 0.013] in B and by 0.001 [−0.000, +0.003] in A:
  clear in B, within noise in A.
- The steps at the edge of the line are larger than anything inside it: a third to two fifths
  across a drawing, about a tenth across a line break.

**Drawings** (`analysis/figs/fig08_intrusion.png`). ZL marks 736 places in paragraph text
where a drawing interrupts a line. Across them:

| | pairs | edge coupling across the drawing | ordinary neighbours, same sample size | class alternation across | ordinary |
|---|---|---|---|---|---|
| A | 517 | +0.020 | +0.132 ± 0.038 | +0.043 | +0.253 ± 0.050 |
| B | 219 | +0.094 | +0.210 ± 0.057 | +0.190 | +0.402 ± 0.060 |
| pooled | 736 | +0.027 | +0.199 ± 0.025 | +0.080 | +0.350 ± 0.035 |

That comparison is with all ordinary pairs, most of them at narrower gaps. The fair one is in
the strength table above: 0.42 across a drawing against 0.81 at the widest fifth of ordinary
gaps in A, 0.33 against 0.67 in B. The intervals overlap slightly in A (upper end 0.76 against
lower end 0.67) and not in B.

The word after a drawing starts with `q` in 1.5% (A) and 7% (B) of cases against 9% and 15%
mid-line, with `y` in 12.5% and 19% against 3% and 4%, and essentially never with `k` or `t`.
The word before a drawing ends in `y` more often (41.5% against 30.5% in A) and almost never in
the line-final `m` (2.5% against 12–20% at true line ends). So the scribe treats the drawing as
the end of a stretch of writing, differently from the end of a line, and starts afresh after it.

**Pen dips** (`analysis/e2a_ink_darkness.py`, `e2b_pen_dips.py`, `e2c_dip_gallery.py`;
`analysis/figs/fig09_pen_dips.png`, `figs/e2_dips_strongest.png`; table T10). A quill writes
darkest when freshly charged and fades until the next dip. Using the vms-spatial registration
I measured the contrast between ink and parchment for 33,537 word rectangles on the Beinecke
full-resolution scans, and removed a smooth trend per page and the effect of each word's glyphs
and length (31,709 paragraph words remain).

- *There is a charge cycle.* Word-to-word changes are skewed upward (skewness +0.36
  [0.28, 0.44]); jumps beyond three standard deviations go up 443 times and down 242 times;
  before an upward jump the contrast sinks over three or four words, before a downward jump
  it is flat.
- *Events.* A dip = an upward step of the two-word median beyond two robust standard
  deviations (1,062 in paragraph text, one per 26 words). A drop = the mirror image (692),
  used as placebo. I checked the strongest events by eye on the scans: they are changes of ink.
- *Where.* Dips are only a little more frequent at line starts (6.0% of positions against
  3.7% inside a line), so the scribes did not routinely recharge at the margin.

In Currier B the link is weakened at a dip, to about half its strength:

| Pairs inside a line, certain space (B) | n | Mean PMI of the pair, bits | Strength [95%] |
|---|---|---|---|
| Neither dip nor drop | 15,017 | +0.212 | 0.67 to 1.36 by gap fifth |
| Straddling a dip | 523 | −0.006 | 0.49 [0.36, 0.63] |
| Straddling a drop (placebo) | 293 | +0.194 | 0.93 [0.73, 1.14] |

The mean PMI falls to the level of no link at all (−0.01), but that number also registers the
changed mix of first glyphs after a dip. The strength column does not, and it is the figure
to go by. (It is fitted on the 515 dip pairs and 283 drop pairs whose words each have their
own rectangle.) The detail below is in PMI, where the checks were run:

- *At equal gap* the mean PMI is lower at dips by 0.198 [0.134, 0.260] and at drops by 0.028
  [−0.069, 0.127]. The mutual information of the 523 dip pairs is +0.039 against
  +0.188 ± 0.035 for gap-matched samples of other pairs.
- *Only at the dip.* Pairs ending one to four words before a dip score +0.19, +0.16, +0.19,
  +0.18; the pair that straddles it −0.01; the four after it +0.24, +0.28, +0.18, +0.23.
- *Stronger steps, stronger effect.* At thresholds of 1.5, 2, 2.5 and 3 standard deviations
  the change is −0.17, −0.20, −0.22, −0.36.
- *Both scribes.* Scribe 2: strength 0.46 [0.29, 0.63] at dips, 0.92 at drops. Scribe 3: 0.48
  [0.25, 0.65] and 1.04.
- *At every gap width.* Dip pairs against others by gap fifth: −0.10 / +0.39, +0.16 / +0.28,
  +0.08 / +0.21, −0.15 / +0.12, −0.03 / +0.05.
- *Not a property of dark word types.* With the mean contrast of every word type removed the
  change is −0.215 [−0.294, −0.140].
- *What changes.* After a word ending in `y` the next word begins with `q` 34% of the time
  with or without a dip. After any other ending it does so 8% of the time ordinarily and 21%
  at a dip: the restriction is lifted. Words after a dip begin with `q` (27% against 21%) and
  `o` (35% against 25%) more often.
- *Dips the scribe could not choose.* Split by how pale the ink was just before, the driest
  third of dips lose the link most (mean PMI −0.12, against +0.07 and +0.03).

Limits of the dip result:

- *Scribe 1 shows nothing.* Strength 0.93 [0.54, 1.14] at dips and 0.89 at drops. The charge
  signal is weaker in A (290 dips against 219 drops), so a partial effect is not excluded.
- *One check does not confirm.* When dips are located from the neighbouring words only,
  leaving out the two words of the pair itself, the change is −0.02 [−0.10, +0.05]. The
  contrast step fades within about two words, so this version may simply mislocate the dips,
  but that is an explanation, not a demonstration.
- *Detection is impure.* Some detected dips are noise, so 0.49 overstates what is left of the
  link at a true dip.
- *No control on real text.* The 48 psalters are formal book hands with no charge cycle at
  word level (492 upward steps, 525 downward; `e1b_psalter_dips.py`), and the English
  letterbook survives here as a microfilm scan with saturated ink.

**Real handwriting** (`analysis/e1_medieval_baseline.py`; `analysis/figs/fig10_medieval_baseline.png`;
table T9). The first version had no measurement on a real manuscript. Two now:

- Psalm 101 (*Domine exaudi orationem meam*) in 48 Latin manuscripts of the 11th to 15th
  century, with every space between words measured by the ORIFLAMMS project (Stutzmann 2020):
  8,423 word pairs.
- Twenty pages of George Washington's letterbook, an 18th-century English secretary copy,
  with a box drawn around the ink of each word (Lavrenko et al. 2004): 4,138 pairs.

Real scribes space by grammar. In the psalters a fifth of the variance of the space, ranked
within each manuscript, belongs to the place in the text and not to the scribe. The space
after a preposition ranks at 0.30 on average and after the sign for *et* at 0.35 (0.5 is
average); after an adverb at 0.65. In the letterbook 26% of the widest fifth of gaps contain
punctuation, against 7% of the closest.

That carries over to the link, weakly. Same statistic for every text: the mean pointwise
mutual information of last letter and next first letter, with the letter-pair table taken
from the Vulgate New Testament for the Latin and cross-fitted on the text itself for the
letterbook and for Voynichese:

| Text | All pairs | Closest fifth | Widest fifth | Slope per fifth [95%] |
|---|---|---|---|---|
| Latin, Psalm 101 | +0.005 | +0.035 | −0.015 | −0.013 [−0.026, +0.001] |
| same, without pairs after a preposition | −0.010 | +0.001 | −0.016 | −0.004 [−0.012, +0.004] |
| English letterbook | +0.075 | +0.122 | +0.024 | −0.019 [−0.040, −0.000] |
| same, without pairs separated by punctuation | +0.093 | +0.116 | +0.066 | −0.007 [−0.030, +0.015] |
| Voynich A | +0.094 | +0.167 | +0.027 | −0.037 [−0.049, −0.026] |
| Voynich B | +0.202 | +0.374 | +0.042 | −0.082 [−0.095, −0.070] |

So a real copied text shows the direction of the Voynich effect for an ordinary reason:
closely spaced pairs are grammatically bound pairs. The size is between a sixth and a half of
the Voynich slopes, and it goes when the bound class is taken out. Two limits. This statistic
mixes strength and glyph mix, like the mutual information; the strength measure could not be
estimated on these texts (Latin has almost no link to modulate; the letterbook is too short
for a 26 × 26 table). And neither text is a 15th-century running text in a cursive hand.

**How far into the word the link reaches** (`analysis/e5_edge_alternation.py`; table T13). In
the closest 40% of B gaps the previous word's last glyph shares 0.378 bits with the next
word's first glyph, and 0.021 with its second glyph once the first is known (A: 0.198 and
0.040). The link picks the first glyph and nothing further in; the rest of the word follows
from its first glyph. It is not a detachable prefix switching on and off: with `qo`, `q` and
`o` stripped as prefixes, the previous word still shares 0.215 bits with the first glyph of
what remains, more than with the prefix (0.140).

**What follows.** The link between words is not a fixed property of the word sequence. Its
strength steps down at every interruption of the writing: by half across the range of gaps
inside a line, to about a third across a drawing, to about a tenth across a line break, and
for scribes 2 and 3 to less than half where the pen was recharged. Line starts additionally
attract an extra first glyph: among line-initial words beginning with `y`, 48% are unknown as
whole words but become a known word when the `y` is removed, against 13% for `y`-words inside
lines (`analysis/a12b_block_initial_prefix.py`).

Two readings fit this.

1. *The link is made in the act of writing.* The scribe chooses how a word begins partly by
   how the last one ended, and stops doing so whenever the flow is broken.
2. *The text existed before and consists of tightly bound groups.* A scribe copying it keeps
   a group together, as a Latin scribe writes a preposition against its noun, and breaks the
   line, passes a drawing and recharges the pen between groups.

Against the second: the scribe would have to end almost every line and pass most drawings at
a group boundary; the dips that ink forced on the scribe lose the link at least as much as
the others; the groups would be bound by one glyph at their seam and by nothing else (words
carry 0.035 bits about the next word); and in the two real texts measured, grouping moves
the link by a sixth to a half as much. For the first: human gibberish shows the same link
(4.2). I hold the first more probable. It is better supported for scribes 2 and 3 than for
scribe 1, where it rests on line breaks and drawings alone.

To my knowledge the drawing test, the pen-dip test and the separation of strength from glyph
mix are new; the line-break result agrees with Currier's "line as a functional unit" and with
Rozanova & Temerev's boundary index.

### 4.2 Who else has edge coupling

Schwartz and Rozanova & Temerev both found that no generator produces it. I measured it per
writer, with the same estimator and the same number of word pairs per unit (about 220), in the
38 transcribed samples of gibberish that Gaskell and Bowern (2022) collected from volunteers
(`analysis/figs/fig03_edge_controls.png`):

| Text (38 units each) | Edge coupling, bits [95% CI] | Units above zero | Class-alternation excess |
|---|---|---|---|
| English (KJV) | +0.185 [0.149, 0.226] | 100% | +0.125 |
| **Voynich scribe 2** | +0.163 [0.137, 0.193] | 100% | +0.368 |
| **Voynich scribe 3** | +0.124 [0.102, 0.145] | 95% | +0.310 |
| French | +0.097 [0.075, 0.119] | 89% | +0.105 |
| Italian (Dante) | +0.085 [0.072, 0.099] | 100% | +0.087 |
| **Human gibberish, per writer** | +0.059 [0.034, 0.085] | 74% | +0.015 |
| Spanish | +0.054 [0.034, 0.075] | 79% | +0.014 |
| **Voynich scribe 1** | +0.053 [0.033, 0.077] | 82% | +0.167 |
| Finnish | +0.048 | 84% | +0.003 |
| German (Faust) | +0.041 | 74% | +0.094 |
| Latin (Caesar; Pliny) | +0.031; +0.028 | 74%; 68% | −0.012; +0.033 |
| Self-citation generator | +0.018 [0.009, 0.029] | 71% | −0.002 |
| Naibbe cipher of Latin | −0.000 [−0.012, 0.013] | 50% | +0.000 |

Pooling the 38 writers into one sample gives only +0.011, because each writer's habit is
different and they cancel; my first reading of that pooled number as "gibberish lacks the
coupling" was wrong and was caught by the independent review (`analysis/REVIEW.md`, A11).

Reading: a person inventing word after word carries something over from the end of one word to
the start of the next. Card draws and a copy-and-modify program do not. Scribe 1 sits exactly
at the human-gibberish level; scribes 2 and 3 are two to three times higher, in the range of
French and English prose. What is unusual in the manuscript is the regularity of the
alternation between two glyph classes (0.17–0.37 against at most 0.125 elsewhere), not the
existence or size of the coupling.

### 4.3 A blind attack on Naibbe-type ciphers

**Family.** Plaintext with its spaces removed is cut into single letters and letter pairs;
each chunk becomes one word: a "unigram" string, or a prefix string for the first letter plus
a suffix string for the second; each letter has several alternative strings per position,
chosen at random (Greshko 2025: 23 letters × 3 positions × 6 tables).

**Attack** (`analysis/b1_segment.py`, `b1_em.py`).
1. Factor the vocabulary into a short list of whole words and two short lists of prefixes and
   suffixes (collapsed sampler over word types, minimum-description-length flavour). On Naibbe
   text this recovers the true segmentation of 97.6% of tokens.
2. Treat every prefix, suffix and whole word as an unknown homophone of one letter. Hidden
   letters follow the candidate language's letter bigram (or trigram) model, fixed; the
   emission tables are learned by EM with annealing and restarts.
3. Score = log-likelihood gain of the best solution over the same text with the words of
   every line shuffled (same segmentation, same number of restarts).

The forward-backward code was checked against brute-force enumeration (differences below
1e-14) by me for the trigram version and by the reviewer for the bigram version.

**Known answers.**

| Ciphertext (plaintext; tables) | Model | Letters recovered | Gain, bits/token |
|---|---|---|---|
| Naibbe (Latin, Pliny; published tables), 34.7k words | Latin | 92.0% | +0.310 |
| Naibbe (Latin; relabelled tables, two keys) | Latin | 93.5%, 92.8% | +0.331, +0.326 |
| Naibbe (Italian, Dante; relabelled), 41.2k words | Italian | 96.1% | +0.412 |
| Naibbe (Latin) | Italian (wrong) | 40% | +0.240 |
| Naibbe (Italian) | Latin (wrong) | 43% | +0.233 |

Sample of a blind decode (Latin, relabelled tables, as output, no word spaces):
`pomiferaearhorescaepemitioribussucisveluptatemprimaecibis
attuleruntetnecessarioalimentodeliciasmiscerecocueruntsive`; the plaintext is *pomiferae
arbores quaeque mitioribus sucis voluptatem primae cibis attulerunt et necessario alimento
delicias miscere docuerunt, sive*. With the wrong model 40–43% of letters still come out
right, but the output is unreadable (`cevicorisermerandiavevigierifunsapinovemuttetan…`).

**Power** ("Naibbe-XL": the same construction, but the strings are the prefixes, suffixes and
whole words that the segmenter finds in Voynich B itself, with T alternatives per letter and
position; Latin plaintext):

| Size | T = 6 | T = 12 | T = 20 |
|---|---|---|---|
| 22.5k words (Currier B size) | 89% letters, gain +0.30 | 86%, +0.28 | 82%, +0.29 |
| 11k words (Currier A size) | 82%, +0.27 | 37%, +0.17 | 54%, +0.21 |

**Seven languages** (T = 6 and 12, 22.5k words, bigram model):

| Plaintext | T = 6, right model | T = 12, right model | T = 6 under the seven wrong models |
|---|---|---|---|
| Latin | +0.298 (92%) | +0.288 (91%) | +0.10 to +0.24 |
| Italian | +0.351 (93%) | +0.345 (93%) | +0.11 to +0.20 |
| German | +0.417 (89%) | +0.434 (90%) | +0.12 to +0.23 |
| Greek | +0.443 (94%) | +0.421 (92%) | +0.15 to +0.27 |
| Turkish | +0.437 (90%) | +0.404 (85%) | +0.15 to +0.30 |
| Arabic (unvowelled) | +0.214 (78%) | +0.233 (79%) | +0.09 to +0.12 |
| Hebrew (unvowelled) | +0.113 (73%) | +0.078 (47%) | +0.05 to +0.08 |

**Voynichese**, same pipeline, 20 language models (Latin ×2, Italian, French, German ×2,
Flemish, English, Greek, Old Church Slavonic, Arabic, Hebrew, Turkish, Sanskrit, Mandarin
pinyin, Swahili, Tagalog, Maori, Esperanto, Kaqchikel):

| | Lowest | Highest | Under Latin / Italian / German / Hebrew / Arabic |
|---|---|---|---|
| Currier A (11.2k words) | +0.011 | +0.034 (Flemish) | 0.015 / 0.027 / 0.024 / 0.026 / 0.030 |
| Currier B (22.6k words) | +0.044 (Hebrew) | +0.087 (Esperanto) | 0.061 / 0.063 / 0.071 / 0.044 / 0.061 |
| Self-citation text | | | 0.016 (Latin) |

Run-to-run variation is 0.01 to 0.015. The 20-model run gave the real text one more restart than
its shuffled copy; two reruns with equal budgets gave A 0.012 and 0.014 (Latin), 0.014 and
0.027 (Italian), and B 0.052 and 0.053 (Latin), 0.063 and 0.070 (Italian).

Three things to read off. First, every known-answer cipher is identified by its own language:
the right model beats all seven wrong ones in 7 of 7 cases, by a factor of 1.25 to 1.9, and the
decode is legible. Second, Voynich A's highest value under any of the 20 models (0.034) is
below the lowest value that any real cipher gave under any model, right or wrong (0.054).
Third, Voynich B (0.044–0.087) is far below every right-model value for a language written
with vowels and below every wrong-model value except those of the Hebrew cipher, on which the
letter-pair model is weak (0.113 and 0.078 right, 0.05–0.08 wrong), so it overlaps those. No
language stands out in either dialect: the ranking is led by Esperanto, English and pinyin in
B and by Flemish and German in A.

**Trigram model.** Consonantal writing has little structure at the level of letter pairs, so
I repeated the attack with a letter-trigram model (hidden state = pair of letters;
`b8_trigram.py`, checked against brute-force enumeration). Known answers at 22.5k words:

| Plaintext | T = 6 | T = 12 | T = 20 | T = 6, 11k words | T = 6 under four wrong models |
|---|---|---|---|---|---|
| Hebrew (unvowelled) | +0.492 (94%) | +0.470 (94%) | +0.443 (92%) | +0.441 (92%) | +0.065 to +0.086 |
| Arabic (unvowelled) | +0.527 (91%) | +0.533 (93%) | | | +0.098 to +0.112 |
| Latin | +0.504 (95%) | +0.498 (96%) | | | +0.114 to +0.261 |
| Latin with vowels deleted | +0.136 (94%) | | | | |
| Italian with vowels deleted | +0.254 (95%) | | | | |
| German with vowels deleted | +0.375 (93%) | | | | |

Voynichese under the same models:

| | Hebrew | Arabic | Latin | Italian | German | vowelless Latin / Italian / German |
|---|---|---|---|---|---|---|
| Currier B | +0.105 | +0.072 | +0.090 | +0.096 | +0.108 | +0.061 / +0.082 / +0.079 |
| Currier A | +0.055 | +0.053 | +0.044 | +0.050 | +0.053 | +0.035 / +0.042 / +0.035 |
| Content-free imitation of B (below) | +0.062 | +0.066 | +0.072 | +0.082 | +0.070 | |

With the trigram model a Hebrew cipher is solved (92–94% of letters, also with 20 homophones
and at Currier A's size) and scores four to five times what Voynich B scores under the
Hebrew model. The narrowest margin is vowelless Latin: +0.136 for the real cipher, read at
94%, against +0.061 for Voynich B.

**Variants** (`b5_variants.py`, `b6_chained.py`, `b7_per_scribe.py`; letter-pair model).

- Suffix before prefix inside the word, lines read right to left, vowelless Latin, Italian and
  German models, uncertain spaces joined: 74 combinations. Voynich A −0.010 to +0.027,
  Voynich B +0.015 to +0.071; prefix-first order always beats suffix-first, and reading
  direction changes little. Positive controls: plain cipher +0.306, and +0.111 when its
  tokens are read in the wrong order.
- By scribe and section: scribe 1 herbal +0.011 to +0.027, scribe 1 pharma +0.003 to +0.018,
  scribe 2 balneological +0.048 to +0.083, scribe 2 other pages +0.018 to +0.027, scribe 3
  star paragraphs +0.026 to +0.044 (eight models each). No hand hides a signal that pooling
  dilutes.
- Chained cipher: if the table used for a word were selected by how the previous word ended,
  the same string would mean different letters in different contexts. A model with emissions
  per context solves such a cipher (89% of letters, +0.548; the plain model gets 39%). On
  Voynichese it scores +0.21 to +0.22 (B) and +0.11 to +0.13 (A), the same under Latin,
  Italian, German, Hebrew and Arabic, and the content-free imitation scores +0.17 to +0.18
  and +0.09 to +0.10. A score that does not care which language it is given, and that an
  imitation without content reproduces, is the edge coupling being counted, not letters.

**What the small signal is.** To see what the attack is picking up in Voynichese I built an
imitation with no content by construction (`b9_edge_surrogate.py`): the same line lengths,
every word drawn from the dialect's own word frequencies, the draw weighted only by the
observed preference between the previous word's last glyph and this word's first glyph.
With equal restart budgets and the same eight language models:

| | Real text | Imitation |
|---|---|---|
| Currier B, letter-pair model | +0.044 to +0.087 | +0.024 to +0.063 |
| Currier A, letter-pair model | +0.009 to +0.028 | −0.003 to +0.013 |
| Currier B, trigram model (five languages) | +0.072 to +0.108 | +0.062 to +0.082 |

Most of what the attack finds in Voynichese is therefore the edge coupling itself. What is
left over, at most four hundredths of a bit per token, has no preferred language; I take it
to be adjacent structure the imitation lacks (near-repeats, two-glyph edges), which I did
not test.

**What this excludes and what it does not.** Excluded, with measured power: ciphers in which
a word spells one or two consecutive letters of a running text through positional homophones,
with up to about 20 alternatives per letter and position at Currier B's size, for plaintext
in Latin, Italian, German, Greek, Turkish, Arabic or Hebrew, with or without vowels for the
first three; whether the alternatives are chosen at random or by the scribe's taste makes no
difference to the attack. Languages close to these would have shown up even under the wrong
model: with the letter-pair model, wrong-model scores on real ciphers of every language
except Hebrew (0.09 to 0.30) exceed every Voynich score (at most 0.087). Not covered: ciphers
that put three or more letters in a word, insert
null words, transpose, or change the meaning of a string with context in ways other than the
chained variant tested; plaintext in an untested language with weak letter-sequence
structure; and anything that is not a letter-by-letter encoding at all.

### 4.4 Glyph-for-letter substitution, with an honest acceptance test

EM with free many-to-one assignment of the 40-odd glyph units to letters, spaces kept, against
ten language models (`analysis/c1_glyph_substitution.py`). A solver always returns its best
mapping, and Voynichese is so regular that this mapping fits the language model better than a
real cipher does (−3.2 bits per symbol against −3.4 for simply enciphered Latin). The test is
therefore whether the decode consists of words:

| Language | Simple substitution (known answer) | Homophonic, 1–3 variants (known answer) | Voynich A | Markov imitation of A | Voynich B | Markov imitation of B |
|---|---|---|---|---|---|---|
| Latin (Pliny) | 71.3% | 71.3% | 12.7% | 15.0% | 20.9% | 12.0% |
| Latin (Vulgate) | 81.9% | 82.0% | 27.1% | 26.1% | 16.3% | 22.5% |
| Italian | 83.7% | 83.7% | 22.0% | 24.9% | 15.3% | 16.9% |
| French | 84.2% | 84.1% | 13.5% | 14.5% | 14.7% | 15.2% |
| German | 84.2% | 84.5% | 11.5% | 12.1% | 16.6% | 20.0% |
| English | 87.4% | 87.2% | 24.5% | 26.6% | 22.9% | 13.5% |
| Hebrew | 73.1% | 73.1% | 33.4% | 28.4% | 21.1% | 21.8% |
| Arabic | 78.7% | 78.0% | 26.3% | 25.3% | 23.7% | 11.5% |
| Turkish | 67.8% | 67.9% | 12.0% | 11.4% | 14.5% | 5.6% |
| Greek | 73.7% | 73.9% | 18.9% | 18.7% | 17.0% | 17.4% |

Share of decoded words of three or more letters that occur in the language's own vocabulary.
Voynich A equals its imitation in all ten languages. For Voynich B the single imitation in
the table is lower in four languages, so I drew four more imitations for six languages
(`c1b_surrogate_spread.py`): Latin 6.9–20.5%, English 12.8–25.2%, Italian 12.2–16.4%, Arabic
19.4–23.6%, Turkish 5.0–11.2%, German 13.1–19.9%. Voynich B lies inside that spread in three
and at or just above its top in Latin, Arabic and Turkish (by 0.4, 0.1 and 3.3 points), and
40 to 73 points below a real cipher in every language and both dialects.

So the Voynich decodes are word-like to the degree that a second-order Markov imitation of
Voynichese is (same word shapes, no content). This is the "decipherment illusion" that
Schwartz measured, reproduced with a different solver, and it is why announced readings that
show a handful of plausible words mean nothing without a matched control.

### 4.5 Do the words follow the pictures?

The ZL file records, from Petersen, the First Study Group, Stolfi and Landini, 13 cases where
the plant on a herbal page is also drawn on a pharma page (or on a second herbal page). If the
text named or described the plant, such pairs should share rare vocabulary. Scoring every
herbal page of the same scribe against the partner page by idf-weighted shared word types, the
true page has mean percentile 0.33 (chance 0.50; the three identifications marked certain:
0.21). The labels written beside those plants in the pharma section occur, exactly or within
one edit, on the herbal page no more often than on other herbal pages. The two pages that do
rank high (f90v1, f90v2 against f100r) are also neighbours in the order of production.

Small sample, uncertain identifications, and it only tests naming. Together with Schwartz's
finding that labels of recurring objects repeat less than chance, it says the vocabulary
follows the order of writing, not the subject drawn.

**Zodiac labels** (`analysis/e4_zodiac_rings.py`; table T12). Each zodiac page carries about
30 labelled figures in rings: 298 labels on 12 pages, each with its clock position in ZL. If
the labels were ordinals (degrees of the sign, days, numerals), the label at a given place in
the ring would recur from sign to sign and neighbours would resemble each other. The same
tests were run on the same rings filled with Roman numerals and with Latin number words 1–30,
with 15% or 40% of their characters corrupted:

| Label set | Same place on another sign, best rotation and direction: z (full pages; half pages) | Neighbours in a ring: z | Nearest label on another page: similarity / exact match |
|---|---|---|---|
| Voynich zodiac labels | −0.4; +1.5 | +0.6 | 0.58 / 2.3% |
| Running text of the same pages | +0.6; +0.3 | −0.4 | 0.62 / 9.5% |
| Roman numerals, 15% corrupted | +20.5; +14.6 | +12.8 | 0.78 / 41.7% |
| Latin number words, 15% corrupted | +13.2; +17.3 | +11.2 | 0.70 / 14.4% |
| Roman numerals, 40% corrupted | +3.5; +7.9 | +8.2 | 0.59 / 12.7% |
| Latin number words, 40% corrupted | +12.3; +11.3 | +5.4 | 0.42 / 0.7% |

263 of the 298 labels are distinct and 237 occur once. No similarity returns at a lag of five
or seven places (z −0.7 and +0.9). The labels are not a counting or calendar sequence. They
are not a common stock of names either: they recur across zodiac pages less than the running
text of those pages does.

### 4.6 How it was produced

- **Bifolio by bifolio.** In herbal A, the two leaves of one bifolio are as alike in glyph
  statistics as the two sides of one leaf (Hellinger distance 0.51 and 0.49), while leaves of
  other bifolia in the same quire are no closer than leaves in other quires (0.59 and 0.59;
  page-level jackknife SE 0.014). The same holds in the star and balneological quires (0.31
  against 0.37; 0.31 against 0.34). This is independent statistical support for the codicological
  conclusion that the sheets were written before they were nested, and for Layfield & Davis's
  2026 argument that the present order is not the order of writing.
- **One evolving habit.** The A-to-B axis is continuous across sections and scribes (section 2).
  Variance in page profiles is explained about equally by scribe (R² 0.26), section (0.25) and
  Currier language (0.24), and jointly by scribe and section 0.39: the "dialect" belongs to who
  wrote and when, not to what the page depicts. Scribe 2's herbal pages are closer to scribe 3's
  star pages (0.28) than to scribe 2's own balneological pages (0.35).
- **Local repetition without alignment.** A word is 1.5 times more likely to recur, exactly or
  with one glyph changed, in the line above than on another page of the same section, and 1.4
  times in lines two to four above; but there is no extra peak for the word directly above
  (the self-citation program has one), and the rate does not depend on the gap before the word.
  Reuse is local; it is not copying from a fixed position.

### 4.7 Checks that came out negative

- Merging words across small gaps into larger units gives units with even more singletons
  (80–90%) and no word-order information: there is no hidden level at which the text
  becomes word-like.
- Paragraph-initial gallows are not an ornament stuck on ordinary words: stripping the gallows
  leaves a known word less often (57%) than for the same glyph inside lines (79%).
- A model-free test for "two letters per word" (mutual information between prefix and suffix
  inside a word against across words) does not discriminate: Voynich, Naibbe and the
  self-citation text all show 0.1–0.4 bits for structural reasons.

## 5. Scorecard

| Hypothesis | Fits | Fails | Status |
|---|---|---|---|
| Natural language, one glyph per letter | word-like vocabulary | glyph entropy; word template; no word order; layout dependence | excluded |
| Simple or homophonic substitution of letters | none | same as above; decodes equal a Markov imitation (4.4) | excluded |
| Verbose cipher, letters as glyph groups inside words | low entropy | Rozanova & Temerev and Schwartz attacks; layout dependence | excluded for tested widths |
| Naibbe-type cipher (1–2 letters per word, homophones) | entropy, weak word order | blind attack (4.3); no edge coupling; vocabulary too closed; layout dependence | excluded for tested languages and up to about 20 homophones |
| Codebook / nomenclator, word for word | vocabulary size | no word order (needs heavy homophony); Schwartz's 30 codebook tests; labels do not recur | very unlikely |
| Syllabic or East-Asian monosyllabic language | word template | open vocabulary, no order (Rozanova & Temerev: pinyin 5–6% order share against 0.8%) | excluded |
| Abbreviated Latin | glyph shapes resemble abbreviations | no reading; Schwartz: worst-fitting family | excluded |
| Constructed "philosophical" language | slot structure | no syntax at all; precedes the genre by two centuries | very unlikely |
| Text prepared elsewhere and copied or enciphered onto the page (any system) | none specific | the link between words weakens at every interruption of the writing: by half across gaps, to a third across drawings, to a tenth at line ends, to half at pen dips in B (4.1) | unlikely; the surviving version is a text of tightly bound groups copied group by group, or one enciphered live with free choices |
| A language written down as spoken, with sound changes between words that a pause blocks | link weakens at pauses | no word order; the link is one glyph deep and not a detachable prefix (4.1); nothing follows the pictures | unlikely |
| Table and grille (Rugg) | word structure | fits worse than plain reuse (Schwartz); no edge coupling; fails Parisel's boundary signatures | unlikely as specified |
| Self-citation program (Timm & Schinner 2020) | entropy, near-repeats, drift | no edge coupling; too few singletons; a vertical-copy peak the manuscript lacks | right family, wrong detail |
| Keyless composition by trained scribes: reuse, coinage by glyph habit, layout rules | everything above, plus edge coupling at human level, its weakening wherever the writing is interrupted, bifolio production, scribe-specific dialects | regularity of the class alternation in scribes 2–3 not yet reproduced by a model; label register; no pen-dip effect for scribe 1 | best supported |
| Meaningful but outside all of these (nulls, steganography, private notation) | cannot be tested | no positive evidence | open, small |

## 6. Conclusion

The Voynich manuscript has not been read, and the evidence says the most probable reason is
that there is nothing in it to read. Everything in the text that tracks the hand is present.
Everything that would track a message is absent.

**What tracks the hand.**

- *The production.* In herbal A and in the star and balneological quires, the two leaves of
  a bifolio are more alike than leaves of different bifolia in the same quire, and the
  text's "dialect" drifts as one continuum across scribes and sections (4.6).
- *The page.* Glyph statistics change at the top of a paragraph and at the two ends of a
  line (section 2).
- *The pen.* The one dependency between neighbouring words, the link from a word's last
  glyph to the next word's first, weakens wherever the writing was interrupted. With 1 as
  the average inside a line, its strength is 1.4 at the closest gaps, 0.7–0.8 at the widest,
  0.3–0.4 across a drawing and 0.1 across a line break. For scribes 2 and 3 it is 0.5 where
  the pen was recharged, against 0.9 at the placebo (4.1).
- *The habit.* People writing gibberish show the same link. The published cipher and the
  published generator show none or almost none (4.2).

**What would track a message.**

- *Word order.* A word carries 0.035 bits about the next one, a ninth of what the least
  ordered language tested carries (section 2).
- *A language under the script.* Attacks that break known ciphers in seven languages find
  0.01–0.11 bits in Voynichese where a real cipher gives 0.2–0.5, and most of that is the
  link above. Glyph-for-letter decodes are no more word-like than decodes of a meaningless
  imitation (4.3, 4.4).
- *Reference.* Pages that show the same plant share less vocabulary than chance, and the
  zodiac labels are neither a sequence nor a stock of names (4.5).

**How sure.** About 80% that there is no message, by my judgment (section 0). Three things
keep it there and no higher:

- The link's dependence on the gap is half as strong as I first reported, and real scribes
  space words by grammar, which gives a copied text a weaker version of the same effect.
- The pen-dip result holds for scribes 2 and 3 only, one of its checks does not confirm it,
  and it has no control on a real manuscript.
- Encodings that put three or more letters in a word, insert nulls, or alternate the first
  glyph of a word remain untested.

**What would settle most of it.** One measurement: pen dips in a real 15th-century cursive
manuscript. If a copyist's dips leave the link between the words of a real language intact,
the dip result becomes hard evidence that scribes 2 and 3 composed as they wrote. If they do
not, the dip result says nothing about copying, and the case rests on word order, the failed
attacks and the pictures.

**How I picture it.** A small group of scribes, early 15th century, in the Alpine or north
Italian area, produced a book that imitates the genres of prestigious hidden knowledge of its
time: a herbal, an astrological and calendrical section, a balneological section, a
pharmacopoeia, a recipe collection. The drawings came first. The text was then written around
them, sheet by sheet, in an invented script whose "words" come from a compact habit: a fixed
order of glyph slots, a personal stock of favourite forms that drifts over time, new forms
coined on the fly, a strong sense of what may follow what, and scribal conventions for the
top of a paragraph and the two ends of a line. The result has the texture of language at the
level people look at (letters, words, paragraphs, labels) and none at the level where meaning
lives (which word follows which, what a label names, what a page is about).

Why I hold this rather than "an unbroken cipher":

- A cipher needs a text to exist before it is written. The link between words weakens wherever
  the writing was interrupted (at wide gaps, drawings and line ends, and for scribes 2 and 3
  at pen dips), so part of each word's form was settled at the moment of writing. Live
  enciphering with free choices could mimic this only if those choices carried no message,
  and then the attack of 4.3 would still see the letters.
- Every family of encoding that can be given a positive control has now been tested with a
  method that demonstrably works on the control, here and in the 2026 literature. A scheme that
  escapes all of them must be unlike any documented 15th-century practice, and still has to
  carry a message through text in which neighbouring words are independent.
- The one statistical trait that separated the manuscript from meaningless imitations is
  present in human gibberish.
- Five scribes whose dialects differ, on one continuum that follows who wrote and when (4.6),
  is what one expects from people each producing text, not from people copying one author's
  work.

What the follow-up experiments changed. They changed the support, not the conclusion. The
gap result is about half as strong as I first reported, and real scribes turn out to space
words by grammar, which is the mechanism a "copied text" reading needs. Against that, the
pen-dip result is new evidence of a different kind for scribes 2 and 3: a pause for ink
weakens the link at every gap width. The zodiac labels, the best remaining candidate for
something that refers, show no order and no shared stock of names. I have left the estimates
of section 0 where they were.

One reading I had not weighed before: a language written down as it was spoken, where the
sound of a word's beginning adjusts to the end of the word before it and a pause blocks the
adjustment. It would produce a link that weakens at interruptions. It does not fit the rest:
the least ordered language tested carries nine times as much from one word to the next, and the link is not
an optional prefix coming and going (4.1). What I have not excluded is a system in which the
first glyph itself alternates (`k` with `ch`, `t` with `sh`); section 7 lists the test.

What would change my mind: a reading of any passage that predicts held-out pages and survives
a matched control; a second document in the script; a 15th-century description of the system;
evidence that drawings were added after text; or a language model under which the attack of
4.3 gives a right-language signal on Voynichese.

What "as close as possible" amounts to, then: not a translation, but a specification. The
manuscript can be described by its generating procedure, and section 7 lists what that
procedure still has to reproduce.

## 7. Leads worth following

1. **Pen dips in a real manuscript.** The dip result has no control. It needs a 15th-century
   text in a fine cursive hand, colour scans, and words aligned to the image: do a copyist's
   dips fall at phrase boundaries, and does a real language's link between words survive them?
2. **Scribe 1's dips.** Decide whether Currier A really lacks the effect, with a detector that
   uses stroke width and hue as well as contrast, or with multispectral images.
3. **The generator.** Reuse, coinage by glyph habit, and a first-glyph rule whose strength is
   set by context (table T11b gives the numbers). Test it on statistics it was not fitted to.
4. **Gibberish with a constrained script.** Have volunteers write meaningless text for hours
   in a script with Voynich-like slot rules. The prediction from 4.2 is that the link grows
   with practice, takes a class-alternating form, and weakens after pauses.
5. **Alternating first glyphs.** Do `k`- and `ch`-words, `t`- and `sh`-words pair up as two
   forms of the same stems, chosen by the previous word? That is the one version of a spoken
   language reading that 4.1 leaves open.
6. **Order of writing.** Seriate the bifolia on the A-to-B axis and compare with the water-stain
   and offset evidence that Davis is collecting; statistical drift gives an independent order.
7. **The other labels.** The zodiac labels show nothing (4.5). The same tests on star and
   container labels, grouped by what is drawn.
8. **The attack on wider families.** Extend 4.3 to three-part words and to null insertion,
   each with its own positive control.

## 8. Limits and corrections

- All text statistics rest on one transliteration (ZL3b) and its space decisions; I checked
  the main numbers with uncertain spaces joined, and the entropy figures on two other
  transliterations. The EVA apostrophe is dropped (97 tokens).
- Scribe labels are Davis's attribution as coded in ZL3b; Timm (2026) disputes it.
- Real handwriting was measured only as far as open data allow: one Latin psalm in 48 formal
  book hands and 20 pages of an 18th-century English letterbook. Neither is a 15th-century
  running text in a cursive hand, and the strength measure of 4.1 could not be estimated on
  either.
- The pen-dip result rests on ink contrast measured on JPEG scans, on a detector that also
  fires on noise, and on Currier B only; one of its checks does not confirm it (4.1).
- Correction made after the follow-up experiments: the first version reported that the edge
  coupling falls sixfold with the gap and read this as the link weakening. About half of the
  fall is the mix of glyphs changing with the gap. The reviewer had raised this kind of
  artefact; my checks at the time (additive residuals, a simulation with independent glyphs)
  did not cover an unchanged association with a changing mix. The first run of the decay model
  made the same mistake and was rerun with a separate first-glyph distribution per gap fifth.
- The gibberish corpus is small (38 writers, about 260 words each, Latin alphabet, untrained).
- An independent review of the code (`analysis/REVIEW.md`) found no error in the estimators,
  the EM or the segmenter, and reproduced the gap gradient and the collider null. It corrected
  three statements, all fixed above: the pooled gibberish figure, the mixing of two
  order-information numbers, and the scope of the bifolio result. It also noted that the
  attack's real arm had more restarts than its shuffled arm, which could inflate Voynich gains
  by up to 0.01 bits; later runs use equal budgets, and the bias works against my conclusion.
- Probabilities in section 0 are my judgment.

## 9. Reproduce

```
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python numpy scipy scikit-learn matplotlib pandas requests \
    beautifulsoup4 lxml hmmlearn networkx tqdm opencv-python-headless scikit-image Pillow openpyxl
cd analysis
../.venv/bin/python a16d_gap_bootstrap.py      # mutual information by gap
../.venv/bin/python a19_intrusion.py           # drawing test
../.venv/bin/python a15b_per_writer.py         # edge coupling per writer
../.venv/bin/python b1_naibbe_blind.py         # blind attack, known answers and Voynich
../.venv/bin/python e1_medieval_baseline.py    # real handwriting (needs data/medieval)
../.venv/bin/python e2a_ink_darkness.py        # ink contrast per word (needs data/beinecke_scans)
../.venv/bin/python e2b_pen_dips.py            # pen dips
../.venv/bin/python e6_link_strength.py        # strength of the link by context (about 1 hour)
../.venv/bin/python e4_zodiac_rings.py         # zodiac labels
../.venv/bin/python tables.py > out/tables.md  # all tables
../.venv/bin/python figs.py                    # figures
```

Script-by-script index, data and literature: `RESOURCES.md`. Interim numbers and the review:
`analysis/NOTES.md`, `analysis/REVIEW.md`.

## 10. Main sources

Full citations with URLs are in the four files under `literature/`. Those used most:
Bennett 1976; Currier 1976; D'Imperio 1978; Reddy & Knight 2011; Montemurro & Zanette 2013;
Hauer & Kondrak 2016; Davis 2020; Timm & Schinner 2020, 2023; Lindemann & Bowern 2021; Bowern &
Lindemann 2021; Gaskell & Bowern 2022; Zattera 2022; Greshko 2025; Parisel 2025, 2026;
Layfield & Davis 2026; Rozanova & Temerev 2026 (arXiv:2608.17096); Schwartz 2026
(bootloops.ai/voynich.pdf); Zhang & Sheng 2026 (arXiv:2610.34499); Zandbergen, voynich.nu;
McCrone Associates 2009; eo777, vms-spatial (2026); Stutzmann 2020, "Words as graphic and
linguistic structures: word spacing in Psalm 101" (in *Les Mots au Moyen Âge*, Brepols;
data: ORIFLAMMS PsautierIMS, Zenodo 6507973); Lavrenko, Rath & Manmatha 2004 (George
Washington word images).
