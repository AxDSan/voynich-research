# Voynich Manuscript: statistical, linguistic and cryptanalytic literature

Scope: quantitative and linguistic studies of the Voynich Manuscript (Beinecke MS 408) and the comparison methods used to test them. Covers entropy and early cryptanalysis, statistical and network studies, generative and copying models, word structure and repetition, the 2022 Malta CEUR-WS proceedings (Vol-3313), and 2023–2026 developments. Survey date: 2026-11-09.

Verification legend:
- (a) peer-reviewed or established measurement.
- (b) widely accepted expert inference.
- (c) contested or speculative (includes all arXiv, SSRN, blog and forum items).
- `VERIFIED`: the source text or table was read by the worker that wrote the entry.
- `[UNVERIFIED]`: known only from a search snippet, secondary summary, figure, or memory. Do not quote without checking.

Local PDFs are in `literature/pdfs/`. Several files are duplicates; see the consistency notes at the end.

---

## Part 1 — Entropy and early cryptanalysis

Scope: character-level and word-level entropy studies, and the early cryptanalytic work (NSA/Friedman-era group, Tiltman, Currier, Sukhotin/Guy, early HMM work), plus the 2019–2026 statistical papers that bear directly on the entropy question. Verification legend: VERIFIED = the source text was read by me (PDF, HTML, or archived copy); [UNVERIFIED] = known only from a secondary summary, search snippet, or quotation in another source. Entropy values are in bits. h1 = unigram (first-order) entropy, h2 = conditional (second-order) entropy, H(c2|c1), with h2 = H2 − H1 where the source uses the H2-joint convention; the source's own convention is stated where it matters.

---

### Bennett, W. R., 1976 — *Scientific and Engineering Problem-Solving with the Computer* (Voynich chapter)
- **Citation:** Bennett, William Ralph, Jr. (1976). *Scientific and Engineering Problem Solving with the Computer*. Englewood Cliffs, NJ: Prentice-Hall. Voynich analysis in Ch. 4, pp. 103–198 (per the voynich.nu citation note); table on p. 140 and Table 12 on p. 193 (per voynich.nu).
- **URL / local PDF:** none located. Book; not digitised in the workspace.
- **Evidence class:** (a) as a measurement, (c) as an interpretation (Bennett's Voynich–Polynesian conclusion is contested).
- **Method:** Conditional entropies computed on a 21-character EVA-like transliteration of Voynich text (per Stallings, who quotes Bennett's notation); comparison texts in four modern European languages and a Hawaiian sample (Bennett's Hawaiian used a "limited phonemic" orthography, 13 characters, no glottal stop and no long/short vowel distinction, per Stallings).
- **Numeric results (as quoted by Stallings 1998, Table 16, and by voynich.nu):**
  - Voynich (Bennett, 21 chars, ~10,000-char file): h0 4.392, h1 3.660, h2 2.220, h1−h2 1.440.
  - Hawaiian (Bennett, 13 chars, 15,000-char file): h0 3.700, h1 3.200, h2 2.454, h1−h2 0.746 (Stallings).
  - Normal languages (as quoted by voynich.nu): h1 3.91–4.14; h2 3.01–3.37; h3 2.12–2.62. Voynich h1 3.66, h2 2.22, h3 1.86 (Bennett's Table 12 p. 193, as quoted).
- **Conclusion (as stated by authors, via Stallings' quotation):** Voynich text is far more predictable at the character-pair level than the four European comparison languages; "only some Polynesian languages have second-order entropies as low as VMs text." Hawaiian is the closest match.
- **Critiques / replications:** Stallings (1998) argues Bennett's Hawaiian sample is artificially predictable because of the simplified orthography: with the full phonemic orthography (glottal stop, vowel length) Hawaiian gives h2 2.650 and h1−h2 0.925 (Stallings Table 15). Lindemann & Bowern (2021) repeat the Hawaiian comparison in Wikipedia-based form (Hawaiian h2 2.765).
- **Verification:** [UNVERIFIED] for the book itself. Numbers are read from Stallings' Table 16 and the voynich.nu quotation; the primary chapter was not accessed.

---

### Stallings, Dennis J., 1998 — "Understanding the Second-Order Entropies of Voynich Text"
- **Citation:** Stallings, Dennis J. (11 May 1998). "Understanding the Second-Order Entropies of Voynich Text." Web paper (not peer-reviewed). Archived copy: https://web.archive.org/web/20160314084121/http://ixoloxi.com/voynich/mbpaper.htm (the live ixoloxi.com page is Cloudflare-blocked).
- **URL / local PDF:** Wayback URL above (no local PDF; text extracted to /tmp, not saved to the workspace).
- **Evidence class:** (c) for the Voynich interpretation; (b) for the measurements, which are reproducible with the stated software. Not peer-reviewed.
- **Method:** Jacques Guy's MONKEY program (the "sensible" version on the EVMT project), using only the first 32,000 characters of each file. Entropies computed for h0, h1, h2 and h1−h2 across several transcription alphabets: Currier, FSG, EVA, Frogguy. Comparison: King James Bible (1 Kings, 27 characters), Latin Vulgate (1 Kings, 24 characters), English and Hawaiian samples, Japanese in romaji and kana. Voynich samples: Herbal-A and Herbal-B (~9,800 to 17,900 characters per file depending on alphabet). A verbose "Cat Latin" cipher was built to test whether verbose substitution reproduces the profile.
- **Numeric results (values read from the Wayback copy):**
  - King James Bible (1 Kings, 27 chars): h1 4.016, h2 3.083, h1−h2 0.933 (average of three passages).
  - Latin Vulgate (1 Kings, 24 chars, first 32K): h0 4.585, h1 4.002, h2 3.309, h1−h2 0.692.
  - Herbal-A (Stallings Table 16 rows; row alignment inferred from h0 = log2(number of characters)): Currier (33 chars) h1 3.792, h2 2.313, h1−h2 1.479; FSG (24 chars) h1 3.801, h2 2.286, h1−h2 1.515; EVA (21 chars) h1 3.802, h2 1.990, h1−h2 1.812; Frogguy (21 chars) h1 3.826, h2 1.882, h1−h2 1.945.
  - Herbal-B: Currier (34 chars) h1 3.796, h2 2.267, h1−h2 1.529; FSG (24) h1 3.804, h2 2.244, h1−h2 1.560; EVA (21) h1 3.859, h2 2.081, h1−h2 1.778; Frogguy (21) h1 3.846, h2 1.949, h1−h2 1.897.
  - Stated range: Herbal-A h1−h2 1.479–1.945; Herbal-B 1.529–1.897, against 0.93 for English and 0.70 for Latin.
  - Repetition control: modern English h1−h2 difference 0.968 − 0.826 = 0.142; Jacobean English 0.951 − 0.831 = 0.120. Voynich 1.515 or 1.560 at the same test.
  - Bennett's Voynich and Hawaiian results: see Bennett entry above.
- **Conclusion (as stated by author):** Voynich's low h2 is "not due solely" to repetitive text (repetition in English shifts h1−h2 by ~0.12–0.14; Voynich is ~1.5). The author regards the Voynich profile as probably not produced by an underlying low-entropy natural language. A verbose cipher can produce the Voynich entropy profile (in principle, the "Cat Latin C" verbose cipher was tested and found not to match Voynich's pattern in detail). Author's personal opinion: the rigid internal structure of Voynich words (paradigms, identified by Firth and Stolfi, and by Currier's internal structure) accounts for the low h2.
- **Critiques / replications:** Stallings' own Hawaiian critique of Bennett (above). Lindemann & Bowern (2021) find Voynich below all comparison texts with a larger corpus; I did not verify whether they address Stallings' verbose-cipher test. Stallings' repetition result agrees with Lindemann & Bowern on the central point (repetition does not explain the low h2).
- **Verification:** VERIFIED (Wayback copy, read for the abstract, the Bennett discussion, Tables 1–3, 15, 16, and the repetition and verbose-cipher sections). Japanese romaji/kana values and the Table 7 verbose-cipher figures were not transcribed.

---

### Lindemann, Luke & Bowern, Claire, 2020/2021 — "Character Entropy in Modern and Historical Texts: Comparison Metrics for an Undeciphered Manuscript"
- **Citation:** Lindemann, Luke & Bowern, Claire (2020). arXiv:2010.14697 (v1 27 Oct 2020; v2 dated 20 May 2021). Preprint; I did not find a peer-reviewed journal version of this paper. Companion review: Bowern & Lindemann (2021), see next entry.
- **URL / local PDF:** https://arxiv.org/abs/2010.14697 (PDF: https://arxiv.org/pdf/2010.14697); saved as `literature/pdfs/lindemann_bowern_2010.14697.pdf`. Code: github.com/chirila/Voynich-public.
- **Evidence class:** (a) — reproducible measurement with a stated corpus and code; not peer-reviewed as a standalone publication (preprint).
- **Method:** Three corpora. (1) Voynich: text partitioned by Currier language (A/B), by scribal hand (Hands 1–5), by paragraph and label, and by transcription (Maximal = EVA-like with plume as apostrophe; Maximal Simplified = 23 characters; Minimal = Currier-style multi-glyph units). (2) 311 Wikipedia language samples across 39 families. (3) 18 historical texts in 8 languages (e.g. Latin "Secretum", a medical casebook, a Persian Sindbad-Nameh). Conditional character entropy h2 computed on all samples with a fixed window; sampling variance measured by window size (50-word and 5,000-word windows). Vowel and word-boundary sensitivity tested by removing word-final "-edy" and word-initial "qo-" from Language A and B. Simple substitution applied to test whether substitution changes h2 (it does not).
- **Numeric results (Maximal transcription unless noted; read from the PDF):**
  - Full Voynich: 45 characters, h2 2.114. Maximal Simplified (23 chars): 2.112. Minimal (41 chars): 2.475.
  - Language A: 36 characters, h2 2.122 (Minimal 2.504). Language B: 32 characters, h2 1.973 (Minimal 2.304).
  - Hands (Maximal): Hand 1 2.122; Hand 2 1.921; Hand 3 1.999; Hand 4 2.279; Hand 5 2.111.
  - Full text 2.072; paragraphs 2.117; labels 2.309.
  - Unigram h1: Minimal 3.94; Maximal 3.91. Across the 311 Wikipedia samples, h1 ranged roughly 3.57–4.82.
  - Wikipedia h2 range: 2.77 (Hawaiian 2.765) to 6.14 (Chinese 6.142); Japanese 5.027. Closest to Voynich: Hawaiian 2.765; Venda 2.79; Tswana 2.82; Min Dong 2.84; Tahitian 2.85; Hakka 2.857; Sango 2.86.
  - English Wikipedia h2 3.403–3.406.
  - Historical texts: typical h2 3.1–3.9 (Latin "Secretum" 3.277; medical casebooks 3.418; Persian Sindbad-Nameh 3.871).
  - Sampling noise: 50-word window SD 0.12 (English), 0.13 (Voynich A), 0.15 (Voynich B). 5,000-word window SD 0.048 (English), 0.049 (A), 0.072 (B).
- **Conclusion (as stated by authors):** Voynichese h2 is lower than all comparison texts, and this is not explained by transcription choice, scribal abbreviation, missing vowels, a tonal or syllabic structure alone, or a simple substitution cipher. The closest profiles are tonal Latin-script languages (Venda, Min Dong, Hakka) and languages with restricted syllable inventories (Hawaiian, Tswana). Removing word-final "-edy" and word-initial "qo-" brings A and B to within ~1% of each other. Polyalphabetic ciphers are judged unlikely by the authors.
- **Critiques / replications:** Timm & Schinner (2021) reply in Cryptologia (see below) and dispute the review's reading. Gaskell & Bowern (2022) show that human-written "gibberish" can match Voynichese on many metrics; Bowern & Gaskell (2022) show some ciphers can reproduce the character-level profile. The authors' Wikipedia corpus has known quality and orthography variation; the Hawaiian and Venda samples are particularly sensitive to orthography (same objection Stallings raised about Bennett).
- **Verification:** VERIFIED (arXiv PDF read; text in /tmp/lb.txt; numbers from Appendix/Tables 4 and 5 and §4 text).

---

### Bowern, Claire & Lindemann, Luke, 2021 — "The Linguistics of the Voynich Manuscript"
- **Citation:** Bowern, Claire L. & Lindemann, Luke (2021). *Annual Review of Linguistics* 7: 285–308. doi:10.1146/annurev-linguistics-011619-030613 (Review in Advance, 11 Nov 2020).
- **URL / local PDF:** https://www.annualreviews.org/content/journals/10.1146/annurev-linguistics-011619-030613 ; preprint at academia.edu/44025265 and researchgate 346852341; reprint PDF info-quest.org (not saved locally).
- **Evidence class:** (a) peer-reviewed review; (b) for its synthesis of the entropy data.
- **Method:** Review of the linguistic literature on Voynichese, with a summary of the Lindemann & Bowern (2020) entropy comparison.
- **Numeric results:** Reproduces the h2 comparison (Figure 4 in the review, per the abstract summary): Voynich A, Voynich B and transcription variants all fall below natural-language samples. Specific values are taken from the arXiv companion above.
- **Conclusion (as stated by authors, per search summary):** Voynichese has significantly lower character entropy than natural languages; likely cause is a three-part word structure (prefixes, midfixes, suffixes). Despite the anomalous entropy, the authors conclude the text probably encodes a real language and argue against gibberish and hoax explanations.
- **Critiques / replications:** Timm & Schinner (2021) reply in Cryptologia 45(5): 434–438 (said to address "severe deficiencies" in the review). Gaskell & Bowern (2022) (below) argue the statistics do not rule out gibberish.
- **Verification:** [UNVERIFIED] — the review was not read in full; content is from the search-result abstract and summary, and the arXiv companion was read directly.

---

### Smith, Ruth & Ponzi, Stephen, 2019 — "Glyph combinations across word breaks in the Voynich manuscript"
- **Citation:** Smith, R. & Ponzi, S. (2019). *Cryptologia* 43(6): 466–485. doi:10.1080/01611194.2019.1596998. Preprint: https://agnosticvoynich.wordpress.com/wp-content/uploads/2019/06/glyph-combinations-across-word-breaks-in-the-voynich-manuscript-preprint.pdf (19 pp.).
- **URL / local PDF:** saved as `literature/pdfs/smith_ponzi2019_glyph_combinations_preprint.pdf`.
- **Evidence class:** (a) peer-reviewed (Cryptologia); read here from the preprint, which may differ from the published version.
- **Method:** Counts of glyph pairs across word breaks (last glyph of word X, first glyph of word Y), compared with the expected count under independence. Tables 1–7. Comparison texts: Dante (Italian), Mattioli (Latin herbal), Shakespeare (English), each about 20,000 words.
- **Numeric results (preprint, Table 7 RMS deviation, % deviation from independence):**
  - Dante (Italian): 17,427 couples, 230 types, 14.5%.
  - Mattioli (Latin): 18,666 couples, 309 types, 8.1%.
  - Shakespeare (English): 17,642 couples, 450 types, 10.7%.
  - Entire Voynich: 31,767 couples, 285 types, 20.0%.
  - Voynich Currier A: 9,021 couples, 224 types, 15.6%.
  - Voynich Currier B: 20,326 couples, 213 types, 23.0%.
  - Specific ratios: l.q, r.q and n.q are about 50% or less of expected; y.q is 177% of expected; n.o, n.y, n.ch, n.Sh are above expected (Table 5.x).
- **Conclusion (as stated by authors):** Voynich word-break structure deviates from independence more strongly than comparison texts. The authors favour a phonological explanation (Celtic initial mutation or Italian final-vowel elision) over a purely cipher-based or random explanation (preprint p. 484 in the published version per earlier notes).
- **Critiques / replications:** [UNVERIFIED] — I did not locate a formal reply.
- **Verification:** VERIFIED (preprint PDF read; Tables 1, 5.x, 6, 7). Published-version pagination [UNVERIFIED].

---

### Timm, Torsten & Schinner, Andreas, 2020 — "A possible generating algorithm of the Voynich manuscript"
- **Citation:** Timm, T. & Schinner, A. (2020). *Cryptologia* 44(1): 1–19. doi:10.1080/01611194.2019.1596999.
- **URL / local PDF:** https://www.semanticscholar.org/paper/433faf3e7d2c30941f61cc8625198961a6591665 (not saved).
- **Evidence class:** (a) peer-reviewed; (c) for the hoax interpretation.
- **Method:** "Self-citation" generator: each new word is produced by copying and slightly altering a word already on the page. Compared against the Voynich text on word-length distribution, Zipf behaviour, and entropy values.
- **Numeric results:** Reported agreement with the original "less than 10% relative error" on word-length and entropy statistics (secondary summary; exact entropy values not seen) [UNVERIFIED].
- **Conclusion (as stated by authors, per summary):** The Voynich statistics can be reproduced by a meaningless-text generator; the "hoax hypothesis" is supported.
- **Critiques / replications:** Timm & Schinner (2021, Cryptologia 45(5): 434–438) reply to Bowern & Lindemann (2021). Timm & Schinner (2024, Cryptologia 48(4): 305–322, doi:10.1080/01611194.2023.2225716) on "text creation hypotheses." A LessWrong discussion (greaterwrong.com, "Not Deciphering The Voynich Manuscript") notes that the self-citation method produces the same adjacent-lookalike enrichment, slightly stronger than Voynichese [UNVERIFIED].
- **Verification:** [UNVERIFIED] — bibliographic data from dblp, the Taylor & Francis index, and search snippets; paper text not read.

---

### Gaskell, Daniel E. & Bowern, Claire L., 2022 — "Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text"
- **Citation:** Gaskell, D. E. & Bowern, C. L. (2022). In: Layfield, C. & Abela, J. (eds.), *Proceedings of the 1st International Conference on the Voynich Manuscript 2022 (VOY2022)*, CEUR Workshop Proceedings Vol. 3313, pp. 4–14. Peer-reviewed conference proceedings.
- **URL / local PDF:** https://ceur-ws.org/Vol-3313/paper4.pdf ; code/data: github.com/danielgaskell/voynich.
- **Evidence class:** (a) peer-reviewed conference paper; (b) for the human-generated-gibberish experiment design.
- **Method:** Volunteers were asked to write "gibberish" text; the samples were compared with Voynichese transcriptions and with meaningful texts on Zipf-type metrics, character and word statistics, and a machine-learning classifier trained to separate meaningful text from gibberish.
- **Numeric results:** Not extracted from the PDF; secondary summary reports that gibberish samples can match Voynichese or natural language on nearly all tested metrics, and that the classifier judged most VMS transcriptions to resemble gibberish [UNVERIFIED].
- **Conclusion (as stated by authors, per GitHub and search summary):** The low-level linguistic structure of the VMS text is not too non-random to be meaningless. Writing samples are too short to test whether page- and quire-level structure could be produced by gibberish.
- **Critiques / replications:** Companion paper Bowern & Gaskell (2022), "Enciphered after all? Word-level text metrics are compatible with some types of encipherment," ceur-ws.org/Vol-3313/paper6.pdf [UNVERIFIED — not read]: argues some ciphers reproduce the character-level profile while keeping higher-level topic structure. Together they show the statistics alone do not settle gibberish versus cipher.
- **Verification:** [UNVERIFIED] — read only from the GitHub README and search summaries; PDF not downloaded.

---

### Greshko, M. A., 2025 — "The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext"
- **Citation:** Greshko, M. A. (2025). [venue unverified].
- **URL / local PDF:** none saved.
- **Evidence class:** (c) — a proposed cipher demonstration; relevance is that it reproduces Voynich-like entropy profile by enciphering known language text.
- **Method / numbers:** [UNVERIFIED] — cited in arXiv:2604.19762 reference list; the paper itself was not read.
- **Verification:** [UNVERIFIED].

---


### Layered positional/directional constraints (arXiv:2604.19762, 2026)
- **Citation:** "Evidence of Layered Positional and Directional Constraints in the Voynich Manuscript: Implications for Cipher-Like Structure." arXiv:2604.19762. Dated 26 Mar 2026 (arXiv listing).
- **URL / local PDF:** https://arxiv.org/abs/2604.19762 ; https://arxiv.org/pdf/2604.19762.
- **Evidence class:** (c) — preprint, not peer-reviewed.
- **Method (abstract, read):** Grapheme-sequence analysis: right-to-left optimisation within words and left-to-right dependency at word boundaries, compared with English, French, Hebrew and Arabic. Tests two structured generators: a parametric slot-based generator and a Cardan grille implementing Rugg (2004)'s gibberish hypothesis. A four-signature joint criterion is used.
- **Numeric results:** Not extracted (abstract only).
- **Conclusion (as stated in abstract):** The directional dissociation is not observed in any of the four comparison languages. The authors evaluate whether the structured generators reproduce it; the full result was not read.
- **Verification:** VERIFIED (abstract only); remainder [UNVERIFIED].

---

### Turenne, Nicolas (2026) — "A Generative Grammar Underlying the Voynich Manuscript, the Pastiche Hypothesis: Evidence from Large Language Models"
- **Citation:** Turenne, N. arXiv:2609.20835. Listed submission date 28 Jul 2026 on the arXiv page (the identifier prefix 2609 implies September; discrepancy noted, not resolved).
- **URL / local PDF:** https://arxiv.org/abs/2609.20835 ; https://arxiv.org/pdf/2609.20835 (not saved).
- **Evidence class:** (c) — preprint, not peer-reviewed.
- **Method (abstract, read):** Position-dependent probabilistic grammars at word and letter level on a newly transliterated corpus; phonetic comparison with Indo-European, Semitic and Asian languages; image-text alignment using large language models.
- **Numeric results:** Not extracted.
- **Conclusion (as stated in abstract):** A generative grammar underlying the text ("pastiche") is compatible with the LLM-based evidence [UNVERIFIED for claims beyond abstract].
- **Verification:** VERIFIED (abstract only).

---

## B. Early cryptanalysis

### NSA Study Group (Friedman, Tiltman, Petersen et al.), 1944–1946 — D'Imperio, Mary E., 1978 — *The Voynich Manuscript: An Elegant Enigma* (NSA, unclassified, Aegean Park Press reprint)
- **Citation:** D'Imperio, Mary E. (1978). *The Voynich Manuscript: An Elegant Enigma*. Fort George G. Meade, MD: National Security Agency (declassified; reprint Laguna Hills: Aegean Park Press, 1980 [UNVERIFIED]). Source of the NSA copy: [UNVERIFIED — URL not recorded in this session's notes].
- **URL / local PDF:** saved as `literature/pdfs/dimperio1978_nsa_elegant_enigma.pdf` (141 pp.). The DTIC copy was corrupt; the NSA copy is OCR of poor quality, so all quoted text below is marked **OCR-uncertain**.
- **Evidence class:** (b) — official government monograph, secondary synthesis of group work; not peer-reviewed.
- **Method (OCR-uncertain):** Friedman called the group together in May 1944. Sixteen people attended the first meeting. Typed Roman-letter transcription on IBM punched cards; an "IBM run" in September 1944 tabulated the text; work resumed in November 1944 and continued into early 1945, with later activity in 1946 [dates from OCR; exact dates UNVERIFIED]. Father Petersen made a complete hand copy of the manuscript, finished 19 July 1944, kept in a New York bank vault. Tiltman (1975, as cited) reports the copy took about four years, for roughly 250,000 characters.
- **Numeric results:** None of entropy type. Word-structure analysis: Tiltman's roots, affixes and "beginners / middles / ends" of words, described as "one of the most useful findings" (Tiltman 1951 informal report, cited). Friedman's 1944 analysis: a "precedence" structure of symbols within words.
- **Conclusion (as stated by authors/quoted):** Friedman (1962) states the group's conclusions on authorship and origin "are still valid today" (OCR-uncertain). The monograph reports no decryption.
- **Critiques / replications:** The group's word-structure findings are the basis of later work (Currier, Firth, Stolfi); the monograph itself does not contain entropy values.
- **Verification:** VERIFIED for the parts I could read through OCR (quotations flagged as uncertain); page-level citations [UNVERIFIED].

---

### Tiltman, John H., 1951 (informal report) and 1967 (lecture / Tiltman 1967 cited by voynich.nu) — word-structure analysis
- **Citation:** Tiltman, J. H. (1951). Informal report to W. F. Friedman (cited in D'Imperio 1978). Tiltman, J. H. (1967). Cited by voynich.nu, a2_char section on Tiltman observations; primary venue not located.
- **URL / local PDF:** none.
- **Evidence class:** (b) — expert inference from manual analysis; never published in peer-reviewed form.
- **Method:** Manual word-structure analysis: roots, suffixes, precedence order; "beginners / middles / ends" of words.
- **Numeric results:** None.
- **Conclusion (as cited):**  (EVA o) is root-like; paragraphs often begin with  (EVA k) or  (EVA t) variant forms.
- **Verification:** [UNVERIFIED] (cited via D'Imperio and voynich.nu; the 1967 source not located).

---

### Currier, Prescott H., 1976 — observations on Language A and B (New Research on the Voynich Manuscript, NSA seminar 1976)
- **Citation:** Currier, Prescott H. (1976). Contribution to the NSA seminar *New Research on the Voynich Manuscript* (1976). [Editor and page numbers UNVERIFIED.]
- **URL / local PDF:** none saved; the NSA 1976 seminar is not yet located in the workspace.
- **Evidence class:** (b) — expert observation; not statistically tested in the original.
- **Method:** Manual letter-level observation on the two hands (Language A and Language B) and "finals" in series of sixteen.
- **Numeric results (as quoted on voynich.nu):**  (EVA p/f) appear 90–95% of the time at the first lines of paragraphs (about 400 occurrences).  is followed by  about half the time (750 of 1,500);  never is. Unattached finals are characteristic of Language B. The character at the end of the last word of a line appears in 85% of its occurrences (as quoted).
- **Conclusion (as quoted):** Line- and paragraph-initial and -final effects are structural; Language A and B differ in finals.
- **Verification:** [UNVERIFIED] — read only via voynich.nu's quotations.

---

### Sukhotin, B. V., 1962 — frequency-based vowel/consonant classification; Guy, J. B. M., 1991 — "Sukhotin's algorithm" (Cryptologia 15(3): 207–218 [UNVERIFIED venue numbering]; reply 15(3): 258–262)
- **Citation:** Sukhotin, B. V. (1962). "Tables for the identification of vowels in unknown language texts" (Russian). [UNVERIFIED]. Guy, J. B. M. (1991a). *Cryptologia* 15(3): 207–218 [UNVERIFIED]; Guy (1991b), reply, *Cryptologia* 15(3): 258–262 [UNVERIFIED]. Guy's paper is hosted at languagelog.ldc.upenn.edu/myl/guySukhotin.pdf (linked from voynich.nu; not read).
- **URL / local PDF:** languagelog link above (not saved).
- **Evidence class:** (a) for the algorithm (published); (c) for its Voynich application.
- **Method:** Sukhotin's iterative algorithm ranks characters by how often they alternate with other characters in text, to classify vowels and consonants without a language model. Applied by Guy (1990s) to Voynich.
- **Numeric results (voynich.nu quotation):** EVA a (), o () and y () rank as probable vowels, with low confidence. David Jackson (2015 blog, per voynich.nu) ran Sukhotin per page.
- **Conclusion (as quoted):** Weak evidence for vowel-like characters; Voynich vowel status remains open.
- **Verification:** [UNVERIFIED] — secondhand.

---

### Krischer, Jan, 1969 — [UNVERIFIED, summarised on voynich.nu as a classified summary]
- **Citation:** Krischer (1969) (cited on voynich.nu, section 2.6 HMM; not located).
- **Evidence class:** (c).
- **Verification:** [UNVERIFIED].

---

### D'Imperio PTAH HMM (5-state) — Early HMM work; Reddy & Knight 2011; Acedo 2019
- **D'Imperio (undated; cited on voynich.nu as D'Imperio undated):** 5-state HMM "PTAH" applied to 3,113 characters of Currier Biological B (as quoted). Cycle structure in Voynichese versus back-and-forth in English. [UNVERIFIED].
- **Reeds (unpublished personal communication, as cited):** circular character pattern. [UNVERIFIED].
- **Reddy, Sravana & Knight, Kevin (2011).** "What we know about the Voynich manuscript." *Proceedings of the 5th ACL-HLT Workshop on Language Technology for Cultural Heritage*. 2-state bigram HMM; the final character of each word is one state, implying vowels at word end (as quoted on voynich.nu). Reproduction reportedly difficult. [UNVERIFIED].
- **Acedo, Julian (2019).** Single 2-state HMM application on the Takahashi transliteration; tentative vowel/consonant separation (as cited on voynich.nu). [UNVERIFIED].
- **Evidence class:** (c) for all four.
- **Verification:** [UNVERIFIED] — all via voynich.nu section 2.6 and secondary summaries.

---

### Schinner, Andreas, 2007 — "The Voynich Manuscript: Evidence of the Hoax Hypothesis"
- **Citation:** Schinner, A. (2007). *Cryptologia* 31(2): 95–107. [UNVERIFIED pagination.]
- **URL / local PDF:** https://www.semanticscholar.org/paper/fef198034bf45615a26622ad00d871e4ca69501a (not read).
- **Evidence class:** (a) peer-reviewed; (c) for the hoax conclusion.
- **Method (from abstract snippet):** random walk mapping; token and syllable repetition statistics. Conclusion (abstract snippet): the text was generated by a stochastic process, not by encoding a language. [UNVERIFIED].
- **Verification:** [UNVERIFIED].

---

### Timm, Torsten, 2014 — "How the Voynich Manuscript was created" (arXiv:1407.6639)
- **Citation:** Timm, T. (24 July 2014). arXiv:1407.6639.
- **URL:** https://arxiv.org/abs/1407.6639 (not read).
- **Evidence class:** (c).
- **Verification:** [UNVERIFIED] (search snippet only; the Timm & Schinner 2020 paper cites it as the origin of the method).

---

### Cham, Brian — curve-line system (blog, 2014-12-17)
- **Citation:** briancham1994.wordpress.com (17 Dec 2014) [UNVERIFIED — not read].
- **Evidence class:** (c).
- **Method/numbers:** builds on Currier's first observation about line-initial and line-final effects. [UNVERIFIED].

---

## Entropy numbers at a glance

Bits. h1 = unigram entropy; h2 = conditional (second-order) entropy. Values are as printed by each source. "Transliteration/orthography" is the alphabet used in that study. Rows marked [UNVERIFIED] are from secondary quotation.

| Study | Transliteration / orthography | h1 | h2 | Comparison languages / texts | Bits (h1 − h2 where given) |
|---|---|---|---|---|---|
| Bennett 1976 (via Stallings, Table 16) [UNVERIFIED] | Voynich 21-char | 3.660 | 2.220 | Hawaiian (limited phonemic, 13 chars) h1 3.200, h2 2.454; four European languages | Voynich h1−h2 1.440; Hawaiian 0.746 |
| Bennett 1976 (via voynich.nu) [UNVERIFIED] | Voynich 21-char | 3.66 | 2.22 | Normal languages h1 3.91–4.14, h2 3.01–3.37 | h3: Voynich 1.86, normal 2.12–2.62 |
| Stallings 1998, Table 15 | Hawaiian full phonemic (19 chars) | 3.575 | 2.650 | Bennett's Hawaiian limited phonemic | h1−h2 0.925 |
| Stallings 1998, Table 1 | King James Bible, 1 Kings (27 chars) | 4.016 | 3.083 | English | h1−h2 0.933 |
| Stallings 1998, Table 3 | Latin Vulgate, 1 Kings (24 chars) | 4.002 | 3.309 | Latin | h1−h2 0.692 |
| Stallings 1998, Table 16 | Herbal-A, EVA (21 chars) | 3.802 | 1.990 | — | h1−h2 1.812 |
| Stallings 1998, Table 16 | Herbal-A, Currier (33 chars) | 3.792 | 2.313 | — | h1−h2 1.479 |
| Stallings 1998, Table 16 | Herbal-B, Currier (34 chars) | 3.796 | 2.267 | — | h1−h2 1.529 |
| Stallings 1998, Table 16 | Herbal-B, EVA (21 chars) | 3.859 | 2.081 | — | h1−h2 1.778 |
| Lindemann & Bowern 2020 (arXiv v2, 2021), Maximal | Full Voynich, 45 chars | 3.91 (Maximal h1) | 2.114 | 311 Wikipedia samples; 18 historical texts | — |
| Lindemann & Bowern 2020, Maximal Simplified | Full Voynich, 23 chars | — | 2.112 | — | — |
| Lindemann & Bowern 2020, Minimal | Full Voynich, 41 chars | 3.94 (Minimal h1) | 2.475 | — | — |
| Lindemann & Bowern 2020, Maximal | Language A, 36 chars | — | 2.122 | — | Minimal 2.504 |
| Lindemann & Bowern 2020, Maximal | Language B, 32 chars | — | 1.973 | — | Minimal 2.304 |
| Lindemann & Bowern 2020, Maximal | Hand 2 / Hand 4 | — | 1.921 / 2.279 | — | — |
| Lindemann & Bowern 2020 | Wikipedia Hawaiian | — | 2.765 | Closest Wikipedia sample | — |
| Lindemann & Bowern 2020 | Wikipedia Chinese / Japanese | — | 6.142 / 5.027 | Maximum / typical high | — |
| Lindemann & Bowern 2020 | English Wikipedia | — | 3.403–3.406 | — | — |
| Lindemann & Bowern 2020 | Historical texts (18) | — | 3.1–3.9 typical | Latin "Secretum" 3.277; Persian 3.871 | — |
| Smith & Ponzi 2019 (preprint Table 7) | Word-break couples | — | — | Dante 14.5%; Mattioli 8.1%; Shakespeare 10.7% | % RMS deviation from independence: Voynich all 20.0%, A 15.6%, B 23.0% |

Notes on this table:
- Lindemann & Bowern use Maximal and Minimal transcription; their h1 values are unigram, reported only for the full text. Their h2 is the conditional entropy H(c2|c1) on the stated transcription.
- Stallings' Herbal rows: the row alignment is inferred from h0 = log2(characters) and matches the stated h1−h2 ranges in his text.
- Bennett's h1 and h2 and Stallings' numbers use different character alphabets and sample sizes; they are not directly comparable to Lindemann & Bowern without correction.

## Open disagreements (this slice)
1. **Is the low h2 a property of a language or of the writing system?** Lindemann & Bowern (2020/2021) and Bowern & Lindemann (2021): not explained by transcription, abbreviation, missing vowels or simple substitution; closest natural analogues are tonal Latin-script and restricted-syllable languages. Stallings (1998): a verbose cipher can produce the profile; the Hawaiian/Polynesian match is an artifact of orthography. Bennett (1976, via Stallings) proposed the Polynesian match.
2. **Gibberish or meaningful text?** Gaskell & Bowern (2022): human-written gibberish matches Voynichese on most metrics. Timm & Schinner (2020, 2021, 2024): the self-citation algorithm reproduces Voynich statistics; hoax. Bowern & Lindemann (2021): the statistics favour a real language. Bowern & Gaskell (2022, companion): some ciphers can reproduce the character-level profile. These are contested.
3. **Does repetition explain the low h2?** Stallings (1998): no; repetition in English shifts h1−h2 by ~0.12–0.14, not the ~1.5 seen in Voynich. Lindemann & Bowern: agree in substance; sampling variance is ~0.05–0.07 at 5,000 words and ~0.12–0.15 at 50 words, so short-sample entropy comparisons are unreliable.
4. **Word-structure explanation.** Stallings (1998): rigid internal structure (paradigms). Bowern & Lindemann (2021): three-part prefix/midfix/suffix structure. Smith & Ponzi (2019): word-break phonology (Celtic initial mutation or Italian final-vowel elision). These are not mutually exclusive but are not reconciled in the sources.
5. **Vowel identification.** Sukhotin (as applied by Guy, voynich.nu): EVA a, o, y weakly vowel-like. HMM work (Reddy & Knight 2011, Acedo 2019): vowels at word end, low confidence. Not resolved.


---

## Part 2: Statistical-physics, network and generative-modelling studies

Scope: information-theoretic, network, and generative-model studies of the Voynich text, 2001–2026. Entries marked VERIFIED were read from the source. Entries marked [UNVERIFIED] were not read; the claims come from abstracts, secondary citations, or memory.

Evidence classes: (a) peer-reviewed measurement or established method; (b) widely accepted expert inference; (c) contested or speculative.

---

### Montemurro & Zanette, 2013 — Keywords and Co-Occurrence Patterns in the Voynich Manuscript: An Information-Theoretic Analysis
- **Citation:** Montemurro, M. A. & Zanette, D. H. (2013). PLoS ONE 8(6): e66344. DOI 10.1371/journal.pone.0066344. Received 7 Feb 2013; accepted 8 May 2013; published 21 Jun 2013. CC BY.
- **URL / local PDF:** https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0066344 ; local `literature/pdfs/montemurro_zanette2013_voynich_keywords.pdf`
- **Evidence class:** (a) for the measurement; (b)/(c) for the semantic interpretation (keyword networks, "genuine message").
- **Method:** EVA transcription, word-level tokens. Mutual information between word distribution and text section labels as a function of scale (domain size in words). Shuffle-bias correction: ΔI(s) = M(J,W) − ⟨M̂(J,W)⟩_shuffle. Per-word information contributions with bootstrap p-values (all top-30 words p < 0.001). Word-vector cosine similarity over sections, keeping the top 1% of links, each tested against shuffled frequency vectors. Comparison sequences: Augustine, *Confessions* (Latin); Darwin, *On the Origin of Species* (English); Sima Qian, *Records of the Grand Historian* (Chinese); Fortran BLAS test driver (comments stripped); yeast *S. cerevisiae* DNA (three-nucleotide codons as tokens). Each comparison truncated to Voynich length (~37,900 tokens). Analysis on reordered folios: scattered folios reassigned to their thematic sections.
- **Numeric results:**
  - Optimal scale for Voynich: 807 words (stated in text). Natural-language optima cluster at ~600–800 words.
  - Maximum information: natural languages range from ~0.2 bits/word (Latin) to ~0.6 bits/word (Chinese); Voynich is "slightly above that of English, and significantly below that of Chinese." Exact Voynich bits/word value is in Fig. 1A (image), not captured [UNVERIFIED value].
  - Top-30 informative words (optimal partition), first entries: shedy 0.00937, qokeedy 0.00840, daiin 0.00777, qokaiin 0.00754, chedy 0.00716. Thematic partition: daiin 0.00705, qokeedy 0.00680, shedy 0.00672.
  - Section-network links: strongest Pharmacological–Herbal, second Recipes–Astrological.
- **Conclusion (as stated by authors):** "We show that the Voynich manuscript presents a complex organization in the distribution of words that is compatible with those found in real language sequences." The results "give support to the presence of a genuine message inside the book." The hoax hypothesis is "severely" limited.
- **Critiques / replications:** The semantic-network step rests on the assumption that co-occurrence reveals semantic affinity. Shared prefixes and suffixes among linked words (chol/chor, chedy/shedy) are also consistent with a morphological or generative explanation (Timm 2014 and Timm & Schinner 2020 below). Replication of the information-curve result on other scripts or generators is not known to this author [UNVERIFIED].
- **Verification:** VERIFIED (source read; Fig. 1 values not captured).

---

### Amancio, Altmann, Rybski, Oliveira Jr & Costa, 2013 — Probing the Statistical Properties of Unknown Texts: Application to the Voynich Manuscript
- **Citation:** Amancio, D. R., Altmann, E. G., Rybski, D., Oliveira Jr, O. N. & Costa, L. da F. (2013). PLoS ONE 8(7): e67310. DOI 10.1371/journal.pone.0067310. Published 2 Jul 2013.
- **URL / local PDF:** https://pmc.ncbi.nlm.nih.gov/articles/PMC3699599/pdf/pone.0067310.pdf ; local `literature/pdfs/amancio2013_voynich_probing.pdf` (10 pp.)
- **Evidence class:** (a) for measurements; (b) for the "compatible with natural language" reading; the topic-compendium speculation is (c).
- **Method:** 29 measurements in three groups:
  1. First-order word statistics: vocabulary size M, Zipf exponent c_N, selectivity s, bigram count B.
  2. Word-adjacency network metrics: assortativity r, diameter d, average shortest path L (and L̄ for top-50 words), clustering C, degree k, network motifs m_A–m_M.
  3. Intermittency I (coefficient of variation of word recurrence intervals; Poisson gives I ≈ 1).
  
  Each measurement normalized against shuffled versions of the same text. Reference corpora: New Testament in 15 languages; 15 English and 15 Portuguese books. Language identification by most-similar-language ranking.
- **Numeric results** (Table 1 text means, new/en/pt; OCR-approximate for some cells):
  - Vocabulary M: 5,809±2,665 (NT) / 4,720±922 (en) / 6,921±1,126 (pt).
  - Zipf exponent: 1.99±0.11 / 1.93±0.06 / 2.01±0.09.
  - Intermittency I: 1.30±0.07 / 1.29±0.14 / 1.27±0.06.
  - Assortativity r: 0.91±0.10 / 1.10±0.06 / 1.15±0.04.
  - Clustering C: 0.83±0.13 / 0.97±0.04 / 0.97±0.03.
  - Shortest path L: 1.04±0.05 / 0.99±0.02 / 0.97±0.01.
  - Bigram B: 0.18±0.15 / 0.05±0.04 / 0.10±0.05.

  Table 3 (VMS vs shuffled, informative measures, OCR-approximate): L 1.071 (VMS) vs 1.069 (shuffled); C 0.999 vs 0.981; I 1.433 vs 1.423; Ī 1.890 vs 1.875; B 2.637 vs 2.333 (range 2.940 in the table); k 0.949 vs 0.948; c_s 0.692 vs 0.617; m_D 0.940 vs 0.908; m_L 0.582 vs 0.549; m_M 0.801 vs 0.783.

  Authors: "Apart from C all measurements point to the VMS being different from shuffled texts." Table 4 (compatibility with natural languages): VMS compatible for most measurements. Exceptions: B (duplicated bigrams far above chance, "a particular feature of VMS") and I (higher than any natural language tested).

  Language-identification controls: the most-similar-language procedure failed to rank the correct language first for the English book (Greek and Russian ranked above English). Portuguese was ranked first as Greek, second as Portuguese. Significance vs chance: p = 4.3×10⁻⁵ (English), 1.0×10⁻⁷ (Portuguese).
  
  Keyword candidates (Table 5, intermittency × log N relevance): cthy, qokeedy, shedy, qokain, chor, lkaiin, qol, lchedy, sho, qokaiin, olkeedy, qokal, qotain, dchor, otedy.
- **Conclusion (as stated by authors):** "We show that it is mostly compatible with natural languages and incompatible with random texts." Final conclusion: the VMS "differs from a random sequence of words, being compatible with natural languages." The authors speculate that the VMS may be a compendium of texts on different topics, which would explain the elevated intermittency and bigram duplication.
- **Critiques / replications:** The compatibility conclusion depends on the reference set (NT translations, short books); the B and I exceptions are not explained in the paper. Timm (2016) and Timm & Schinner (2020) argue that the bigram and co-occurrence excess points to a generator rather than a natural language. No formal replication was read [UNVERIFIED].
- **Verification:** VERIFIED (full text read; Table 1 and Table 3 cells OCR-approximate; Table 4 cell-level values not extracted).

---

### Hauer & Kondrak, 2016 — Decoding Anagrammed Texts Written in an Unknown Language and Script
- **Citation:** Hauer, B. & Kondrak, G. (2016). *Transactions of the Association for Computational Linguistics* 4: 75–86. ACL Anthology Q16-1006.
- **URL / local PDF:** https://aclanthology.org/Q16-1006/ ; local `literature/pdfs/hauer_kondrak2016_anagrammed_tacl.pdf` (duplicate `hauer_kondrak_2016_tacl_anagrams.pdf` from another worker).
- **Evidence class:** (a) for the algorithm and benchmark results; (c) for the Voynich-language suggestions.
- **Method:** Monoalphabetic and anagram ciphers on known languages; language identification from decomposition-pattern and "alphagram" statistics; word-level decoding with language models. Voynich test set VMS-B: 43 pages, 17,597 words, 95,465 characters, 35 Currier characters. Five LMs: Bible in English, Italian, Latin; Tanach Hebrew; Quran Arabic.
- **Numeric results:**
  - Language identification of monoalphabetic ciphers: 97% over 380 languages (UDHR).
  - Anagram decoding: 93% word accuracy on 50 ciphertexts in 5 languages.
  - Vowel removal: 99% step accuracy (Table 3).
  - VMS top languages by decomposition-pattern method: Hebrew, Malay (Arabic script), Standard Arabic, Amharic.
  - Trial-decipherment average error: 2.5%.
  - Alphagram: VMS minimum alphagram distance is below half of Hebrew's. Expected/minimum ratio: <2 for natural languages, >4 for VMS.
  - Out-of-vocabulary rate on VMS-B: Hebrew 0.020 vs 0.176 and 0.245 for the other LMs (mapping of values to languages provisional in the source).
  - First-72-word unigram output on Herbal folios yields Hebrew-like tokens (הצר, איכר, אור, אויר, אש).
- **Conclusion (as stated by authors):** Language identification is possible with the method; the VMS is most similar to Semitic and Arabic-type languages. The authors state no decipherment is syntactically or semantically correct.
- **Critiques / replications:** Gorman, "Another pseudo-decipherment of the Voynich manuscript," `https://www.wellformedness.com/blog/another-pseudo-decipherment-voynich-manuscript/` (blog, not read) [UNVERIFIED body]. Kambhatla et al. (2018) reuse the method [UNVERIFIED].
- **Verification:** VERIFIED (source read).

---

### Timm, 2014 — How the Voynich Manuscript was Created
- **Citation:** Timm, T. (2014). arXiv:1407.6639 [cs.CR, cs.CL]. 24 Jul 2014.
- **URL / local PDF:** https://arxiv.org/pdf/1407.6639v3.pdf ; local `literature/pdfs/timm2014_how_voynich_created_arxiv1407.6639.pdf`.
- **Evidence class:** (a) for counts and positional statistics; (c) for the generation hypothesis.
- **Method:** Token-level analysis with an edit-distance similarity network (ED cost 1 for similar glyphs, 2 otherwise). Glyph-similarity sets: o/a, o/9, 8/e, e/p/X, N/X, s, h/k/g/j. Repeated-sequence search (sequences of ≥3 words appearing ≥3 times). Spelling-variant counts for the 8am-, oe-, and 1c89-series. Paragraph and line position statistics. Proposed generation rules I–IX: copy, add, delete, combine, split, copy-without-change, paragraph gallow rule.
- **Numeric results:**
  - More than 37,000 words.
  - Repeated-sequence table: 35 sequences (≥3 words, ≥3 occurrences); 5 keep fixed order; 24 of 35 contain similar or identical-spelled words.
  - Frequencies: daiin 863, ol 537, chedy 501. daiin series: daiin 863, aiin 469, dain 211, ain 89, dair 106, air 74.
  - Average word length 5.5 (Stolfi, cited in footnote).
  - Spelling variants: 384 (4.7%) for 8am-series; 997 (12.3%) for oe-series; 958 (11.8%) for 1c89-series.
  - p-glyph ends the line in 62% of its occurrences.
  - 617 of 716 paragraphs (86%) begin with an added gallow (g, f, h, k).
  - First word of a line starts with 9, o, 8 or s in 68% of line-initial cases vs 50% within lines.
  - 8,133 distinct glyph groups; 2,486 after excluding hapax legomena; about 100 encoding variants per plaintext letter (Trithemius-type code table discussed).
- **Conclusion (as stated by author):** The text was generated by similar-spelling variants of earlier words, with Currier B written after Currier A. The author argues for a rule-based generator, not a natural language.
- **Critiques / replications:** Rugg & Taylor (2016/2017) and Timm & Schinner (2020, 2023) address generation models. The positional statistics were disputed by Feaster (2022) as partly artefacts of positional bias (CEUR-WS Vol-3313 paper12; see Timm & Schinner 2023) [UNVERIFIED body of Feaster].
- **Verification:** VERIFIED (body read; key counts confirmed).

---

### Timm, 2016 — Co-Occurrence Patterns in the Voynich Manuscript
- **Citation:** Timm, T. (2016). arXiv:1601.07435 [cs.CL, cs.CR] (v2, 27 Jan 2016).
- **URL / local PDF:** https://arxiv.org/pdf/1601.07435v2.pdf ; local `literature/pdfs/timm2016_co_occurrence_arxiv1601.07435.pdf`.
- **Evidence class:** (a) for the co-occurrence measurements (the sampling choices are his own); (c) for the generative conclusion.
- **Method:** Tokens grouped by edit distance (ED1, ED2) and by the similar-glyph sets from Timm (2014). Co-occurrence proportions of tokens in a line-based window (positions n−9 to n+6). Comparison: Quran (Buckwalter transliteration).
- **Numeric results:**
  - VMS: identical-word co-occurrence 0.52%–1.07%; ED1 1.48%–2.82%; ED2 3.24%–5.08%; consecutive identical words 0.01%.
  - Quran: identical 0.20%–1.52%; ED1 0.23%–0.46%; consecutive identical 0.09%.
  - Text claim: natural languages "usually avoid using the same word twice in a row."
- **Conclusion (as stated by author):** The VMS word distribution is "not compatible with natural languages"; the co-occurrence pattern shows context dependence beyond linguistic expectation and points to a text-generation algorithm rather than a linguistic system.
- **Critiques / replications:** Quran comparison uses a single text in one transliteration; the window and similarity definitions are author-chosen. Timm & Schinner (2023) cite Caruana, Layfield & Abela (2022, "skewed pairs") and Feaster (2022) on related asymmetries [UNVERIFIED body].
- **Verification:** VERIFIED (full text read).

---

### Timm & Schinner, 2020 — A Possible Generating Algorithm of the Voynich Manuscript
- **Citation:** Timm, T. & Schinner, A. (2020). *Cryptologia* 44(1): 1–19. DOI 10.1080/01611194.2019.1596999. Online 25 May 2019.
- **URL / local PDF:** https://www.kereti.de/pdf/TTAS.pdf ; local `literature/pdfs/timm_schinner2020_generating_algorithm.pdf`.
- **Evidence class:** (a) for the measured entropies, Zipf fits and connectivity counts; (c) for the hoax-hypothesis conclusion.
- **Method:** Token network with edit-distance-1 links over the entire VMS. Line-distance metric M(ℓ) compared with Alice in Wonderland (first 10,000 tokens). Random-walk fluctuation F(ℓ) compared with ℓ^0.5. Generated text (~10,000 tokens) compared with VMS Recipes section on character, bigram and trigram entropy and word-length distribution. Algorithm: prefix add/remove (rules 1–20), combine/split (21–50), similar-glyph replacement (51–100), copy from same page or previous line at the same writing position. Zipf's laws cited from Li (1992). Parameter scan of the algorithm.
- **Numeric results:**
  - Network: 6,796 of 8,026 words connected (84.67%); longest path 21 steps; 1,081 of 1,092 isolated words occur once.
  - daiin: 36 neighbours at ED1.
  - Table 1 counts: daiin 863, aiin 469, dar 318, ar 350, chol 396, dy 270, chedy 501.
  - Table 2: Herbal A daiin 403, chol 228; Recipes B chedy 190, shedy 113, qokeedy 137; word count 10,673.
  - Entropy (generated vs VMS Recipes): character 3.79 (3.85) bits; bigram 6.00 (6.01); trigram 8.02 (7.92).
  - Word length, Gaussian fit: generated mean 5.73, width 3.02; VMS Recipes 6.09, 3.30.
  - F(ℓ) ≈ 0.51 ℓ^0.70 (VMS asymptote) vs ℓ^0.5 (random walk).
  - "About 10–20% of the parameter space yields excellent numerical conformity (~10% relative error)."
- **Conclusion (as stated by authors):** The results "support the so-called hoax hypothesis." The algorithm is "easily executable … even by a medieval scribe." Both Zipf's laws are fulfilled.
- **Critiques / replications:** Timm & Schinner (2023) acknowledge that the algorithm "does not reproduce some of the more subtle statistical observations." Parisel (2026) finds neither the slot generator nor Rugg's Cardan grille satisfies all four of his positional/directional criteria (see entry below). Layfield et al. (2020) and Bowern & Lindemann (2021) discuss the generator family in review.
- **Verification:** VERIFIED (body read).

---

### Timm & Schinner, 2023 — The Voynich Manuscript: Discussion of Text Creation Hypotheses
- **Citation:** Timm, T. & Schinner, A. (2023). *Cryptologia* 48(4): 305–322. DOI 10.1080/01611194.2023.2225716. Online 19 Jul 2023.
- **URL / local PDF:** https://lingbuzz.net/lingbuzz/007480/current.pdf ; local `literature/pdfs/timm_schinner2023_text_creation_hypotheses.pdf`.
- **Evidence class:** (a) for the cited measurements; (b) for the critical review; (c) for the self-reproduction conclusion.
- **Method:** Review of the ICVM 2022 proceedings. Folio-pair cosine similarity of word vectors. Critique of LDA and NMF topic models. Lindemann (2022) type–token MATTR comparison. Critique of positional-bias claims (Feaster 2022) and of token-autocorrelation claims (Hermes 2022, Polygraphia III).
- **Numeric results:**
  - Vocabulary ~7,000 words; 102 folios; 5,151 folio pairs.
  - Currier A 53% of folios, Currier B 39%. Cosine similarity of folio vectors shows a continuous A→B gradient (Fig. 1).
  - Lindemann (2022) MATTR (10,000-token windows): Latin Gallic War 0.61; Genesis 0.47 (MCW 0.32 vs 0.40; hapax 2,226 vs 1,600). Source of these numbers: Lindemann (2022), CEUR-WS Vol-3313 paper9 [UNVERIFIED body].
  - Feaster (2022): token changes up to 40 for <shedy> (~10%) under positional-bias correction.
  - Hermes (2022): token autocorrelation peaks absent; ~36,000 tokens need ≥270 columns to detect them.
  - Sterneck, Polish & Bowern (2021, arXiv:2107.02858): LDA allocates the entire VMS to one topic; NMF with two topics fails.
- **Conclusion (as stated by authors):** The most likely origin of the text "is still some kind of 'self reproduction process'." The Zipf and Heaps laws emerge from self-citation. The algorithm of Timm & Schinner (2020) "does not reproduce some of the more subtle statistical observations."
- **Critiques / replications:** This entry is itself a critique collection. Its cited critiques (Feaster 2022; Hermes 2022; Lindemann 2022; Caruana, Layfield & Abela 2022; Gaskell & Bowern 2022) are listed as [UNVERIFIED] unless separately entered below.
- **Verification:** VERIFIED (body read).

---

### Landini, 2001 — Evidence of Linguistic Structure in the Voynich Manuscript Using Spectral Analysis
- **Citation:** Landini, G. (2001). *Cryptologia* 25(4): 275–295. DOI 10.1080/0161-110191889932.
- **URL / local PDF:** https://doi.org/10.1080/0161-110191889932 (paywalled). No local copy.
- **Evidence class:** (a) for the spectral measurement as published; the linguistic-structure reading is (c).
- **Method:** Spectral (power-spectrum) analysis of the character sequence and of word-length and word-frequency distributions. Zipf's law on tokens.
- **Numeric results:** [UNVERIFIED] Body not read. Secondary sources: Montemurro & Zanette (2013) cite Landini for a smooth, approximately inverse rank–frequency (Zipf) relation for tokens. Timm & Schinner (2020) cite Landini for the Zipf law. Reddy & Knight (2011, ACL W11-1511) cite a word-length finding. Some preprints attribute a "99.86% of text represented by 27 basic characters" result to Landini [UNVERIFIED].
- **Conclusion (as stated by author):** [UNVERIFIED] The abstract reports evidence of linguistic structure.
- **Critiques / replications:** Montemurro & Zanette (2013) and Timm & Schinner (2020) use this result as a baseline. Author surname is G. Landini (University of Birmingham); "Giovanni Landini" in some 2026 preprints is an error.
- **Verification:** [UNVERIFIED] (abstract and secondary citations only).

---

### Schinner, 2007 — The Voynich Manuscript: Evidence of the Hoax Hypothesis
- **Citation:** Schinner, A. (2007). *Cryptologia* 31(2): 95–107. DOI 10.1080/01611190601133539. (Timm 2014 bibliography lists pp. 97–107; DOI record used here.)
- **URL / local PDF:** https://doi.org/10.1080/01611190601133539 (paywalled). No local copy.
- **Evidence class:** (a) for the random-walk measurements (as published); (c) for the hoax conclusion.
- **Method:** Random-walk mapping of the text; token and syllable repetition analysis.
- **Numeric results:** [UNVERIFIED] Exponents and fluctuation values not read.
- **Conclusion (as stated by author, from abstract):** The text is "generated by a stochastic process rather than by encoding or encryption." "Chinese theory now appears less convincing."
- **Critiques / replications:** Montemurro & Zanette (2013) cite it as ref. 2 (the hoax-hypothesis reference). Timm & Schinner (2020) cite its random-walk approach [UNVERIFIED].
- **Verification:** [UNVERIFIED] (abstract only).

---

### Rugg, 2004 — An Elegant Hoax? A Possible Solution to the Voynich Manuscript
- **Citation:** Rugg, G. (2004). *Cryptologia* 28(1): 31–46. DOI 10.1080/0161-110491892755. Popular version: Rugg, G. (2004b), *Scientific American* 291(1): 104–109, doi:10.1038/scientificamerican0704-104.
- **URL / local PDF:** https://doi.org/10.1080/0161-110491892755 (paywalled). No local copy.
- **Evidence class:** (c) — a proposed generative mechanism, not a measured result.
- **Method:** Table-based syllable generator modelled on a Cardan grille. Output is generated word-like tokens.
- **Numeric results:** [UNVERIFIED] Body not read.
- **Conclusion (as stated by author, from abstract/popular version):** A table-driven syllable generator could produce text with the observed structure and so offers a hoax solution.
- **Critiques / replications:** Pelham, *Cipher Mysteries*, 14 Sep 2016, `https://ciphermysteries.com/2016/09/14/gordon-rugg-man-cracked-mystery-voynich-manuscript-cracks-not` (blog, not read) [UNVERIFIED]. Rugg & Taylor (2017) extend the model. Parisel (2026) tests a Cardan-grille model against positional criteria and finds it fails some of them (see entry below).
- **Verification:** [UNVERIFIED] (citation confirmed; body not read).

---

### Rugg & Taylor, 2017 — Hoaxing Statistical Features of the Voynich Manuscript
- **Citation:** Rugg, G. & Taylor, M. (2017). *Cryptologia* 41(3): 247–268. DOI 10.1080/01611194.2016.1206753. Online 13 Sep 2016.
- **URL / local PDF:** https://doi.org/10.1080/01611194.2016.1206753 (paywalled). No local copy.
- **Evidence class:** (c) for the fabrication claim; (a) for the reproduction measurements, if the paper reports them.
- **Method:** Syllable tables used to generate text whose statistics are compared with the VMS. Per Timm & Schinner (2020): tables reproduce Zipf's first law and a binomial word-length distribution (p. 251). Table reuse produces finite-size correlation effects.
- **Numeric results:** [UNVERIFIED] Values not read.
- **Conclusion (as stated by authors, from abstract):** Statistical features of the VMS, including Zipf-like and word-length features, can be reproduced by a hoax generator.
- **Critiques / replications:** Timm & Schinner (2020, 2023) argue the reproduction is incomplete (subtle statistics missed). Parisel (2026) tests a Cardan-grille model against positional criteria [see entry].
- **Verification:** [UNVERIFIED] (citation confirmed; body not read).

---

### Herrmann, 2017 — The Voynich Manuscript is Written in Natural Language: The Pahlavi Hypothesis
- **Citation:** Herrmann, J. M. (2017). arXiv:1709.01634 [cs.CL], 6 Sep 2017.
- **URL / local PDF:** https://arxiv.org/abs/1709.01634 ; local `literature/pdfs/arxiv_1709.01634_herrmann_pahlavi.pdf` (saved by another worker).
- **Evidence class:** (c).
- **Method:** Claimed mapping of Voynich glyphs to upside-down or ligatured Pahlavi forms; transcriptions of illustration labels matched to Zoroastrian cosmology terms. No statistical measurement.
- **Numeric results:** None.
- **Conclusion (as stated by author, abstract):** The VMS is written in a natural language, Pahlavi-based.
- **Critiques / replications:** [UNVERIFIED] none read.
- **Verification:** VERIFIED (abstract read); body [UNVERIFIED].

---

### Gaskell & Bowern, 2022 — Gibberish-like statistical similarity (CEUR-WS Vol-3313 paper4)
- **Citation:** Gaskell, D. & Bowern, C. (2022). ICVM 2022 proceedings, CEUR-WS Vol-3313, paper 4.
- **URL / local PDF:** https://ceur-ws.org/Vol-3313/paper4.pdf ; local `literature/pdfs/ceur_vol3313_gaskell_bowern_gibberish.pdf`.
- **Evidence class:** (a) if the comparison is measured as stated; (c) for interpretation.
- **Method:** Comparison of VMS statistics with human-produced meaningless text. Body not read.
- **Numeric results:** [UNVERIFIED].
- **Conclusion (as stated in secondary citation):** VMS is statistically similar to human-produced meaningless text. Cited by Timm & Schinner (2023).
- **Verification:** [UNVERIFIED].

---

### Lindemann, 2022 — Type–token MATTR analysis (CEUR-WS Vol-3313 paper9)
- **Citation:** Lindemann, M. (2022). ICVM 2022 proceedings, CEUR-WS Vol-3313, paper 9.
- **URL / local PDF:** https://ceur-ws.org/Vol-3313/paper9.pdf ; local `literature/pdfs/ceur_vol3313_lindemann_mattr.pdf`.
- **Evidence class:** (a) for the MATTR measurement as stated.
- **Method:** Moving-average type–token ratio (MATTR) on 10,000-token windows. Comparison texts include Latin (Gallic War) and Genesis.
- **Numeric results (as cited by Timm & Schinner 2023):** Latin Gallic War 0.61; Genesis 0.47. Mean MATTR 0.32 vs 0.40; hapax 2,226 vs 1,600 [UNVERIFIED body].
- **Conclusion:** The VMS lexical-diversity profile is not explained by a single natural-language comparison [UNVERIFIED].
- **Verification:** [UNVERIFIED].

---

### Sterneck, Polish & Bowern, 2021 — Topic modeling of the Voynich manuscript
- **Citation:** Sterneck, R., Polish, E. & Bowern, C. (2021). arXiv:2107.02858.
- **URL / local PDF:** https://arxiv.org/abs/2107.02858 ; local `literature/pdfs/sterneck_polish_bowern_2021_topic_modeling_arxiv.pdf`.
- **Evidence class:** (a) for the topic-model result if reproduced; body not read.
- **Method:** LDA and NMF topic models on the VMS, by folio/section.
- **Numeric results:** [UNVERIFIED]. As cited by Timm & Schinner (2023): LDA assigns the whole VMS to one topic; NMF with two topics fails.
- **Verification:** [UNVERIFIED].

---

### Rozanova & Temerev, 2026 — A Glyph Is Not a Letter, a Token Is Not a Word, a Space Is Not a Space
- **Citation:** Rozanova, J. & Temerev, A. (2026). arXiv:2608.17096 [cs.CL], 17 Aug 2026.
- **URL / local PDF:** https://arxiv.org/abs/2608.17096 ; local `literature/pdfs/arxiv_2608.17096_rozanova_temerev_glyph_not_letter.pdf`.
- **Evidence class:** (c) — preprint; measurements are (a) if reproducible, but not peer-reviewed.
- **Method:** Zandbergen–Landini transliteration. Matched control texts in Latin, Italian and English. Glyph-level conditional entropy; token-identity predictability; mutual information at edge glyphs; blank-separator classifier (AUC); singleton-type proportions.
- **Numeric results (abstract):**
  - Glyph conditional entropy: 2.7 bits (VMS) vs ~3.5 bits (Latin, Italian, English).
  - Token identity predicts the next token for <1% of token entropy (controls 2–10%).
  - Edge-glyph mutual information: 0.2 bits.
  - Blank-separator AUC: 0.905.
  - Singleton types: 70% (VMS) vs 41% and 59–60% (controls).
- **Conclusion (as stated by authors, abstract):** Units of analysis (glyph, token, space) must be treated distinctly; the VMS differs from the controls at the glyph and token levels.
- **Critiques / replications:** None (preprint, 2026).
- **Verification:** [UNVERIFIED] (abstract read; body not read).

---

### Turenne, 2026 — A Generative Grammar Underlying the Voynich Manuscript, the Pastiche Hypothesis: Evidence from Large Language Models
- **Citation:** Turenne, N. (2026). arXiv:2609.20835 [cs.CL], 28 Jul 2026.
- **URL / local PDF:** https://arxiv.org/abs/2609.20835 ; no local copy.
- **Evidence class:** (c).
- **Method:** Position-dependent probabilistic grammars; phonetic alignment of the VMS to Hebrew and Arabic. Language-model evidence.
- **Numeric results:** None read [UNVERIFIED].
- **Conclusion (as stated by author, abstract):** Zipf-like distributions and a position-dependent grammar; closer phonetic alignment to Hebrew and Arabic.
- **Verification:** [UNVERIFIED] (abstract read; body not read).

---

### Parisel, 2026 — Evidence of Layered Positional and Directional Constraints in the Voynich Manuscript
- **Citation:** Parisel, S. (2026). arXiv:2604.19762 [cs.CL], 26 Mar 2026.
- **URL / local PDF:** https://arxiv.org/abs/2604.19762 ; local `literature/pdfs/arxiv2604.19762_layered_positional_directional_constraints.pdf`.
- **Evidence class:** (c).
- **Method:** Tests two generator families (a slot generator, and Rugg's 2004 Cardan-grille model) against a four-signature criterion for positional and directional constraints: right-to-left within words, left-to-right at word boundaries.
- **Numeric results:** None extracted from the abstract [UNVERIFIED].
- **Conclusion (as stated by author, abstract):** Positional constraints are layered; neither the slot generator nor the Cardan grille reproduces all four signatures.
- **Verification:** [UNVERIFIED] (abstract read; body not read).

---

### Lower-priority items (citation only, not read)
- Ferrer-i-Cancho & Elvevåg (2010), "Random texts do not exhibit the real Zipf's law-like rank distribution," *PLoS ONE* 5(12): e9411. [UNVERIFIED]. Used as baseline in Montemurro & Zanette (2013).
- Li, W. (1992), "Random texts exhibit Zipf's-law-like word frequency distribution," *IEEE Trans. Inf. Theory* 38(6): 1842–1845. [UNVERIFIED]. Cited by Timm & Schinner (2020).
- Lü, L. et al. (2010), *PLoS ONE* 5(12): e14139. [UNVERIFIED].
- Lindemann & Bowern (2021), arXiv:2010.14697 (local `lindemann_bowern_2010.14697.pdf`). [UNVERIFIED body].
- Bowern & Lindemann (2021), "The linguistics of the Voynich manuscript," *Annual Review of Linguistics* 7(1): 285–308. DOI 10.1146/annurev-linguistics-011619-030613. [UNVERIFIED].
- Timm & Schinner (2021), review of Bowern & Lindemann, *Cryptologia* 45(5): 434–438. DOI 10.1080/01611194.2021.1911875. [UNVERIFIED].
- Feaster (2022), CEUR-WS Vol-3313 paper12 (positional bias). [UNVERIFIED body].
- Caruana, Layfield & Abela (2022), CEUR-WS Vol-3313 paper8 (word-pair skew). [UNVERIFIED body].
- Hermes (2022), Polygraphia III (token autocorrelation). [UNVERIFIED body].
- Unchecked leads: arXiv:1412.3336, arXiv:1409.7336, Vonfelt (2013). Not opened; [UNVERIFIED] and of unknown relevance.

---

## Summary table

| Study | Metric | Voynich value | Comparison value(s) | Source |
|---|---|---|---|---|
| Montemurro & Zanette 2013 | Max information per word (scale-dependent) | Slightly above English; below Chinese (exact value in Fig. 1A, not captured) | Latin ~0.2 bits/word; Chinese ~0.6 bits/word; English between | PLoS ONE 8(6):e66344, doi:10.1371/journal.pone.0066344 |
| Montemurro & Zanette 2013 | Optimal scale | 807 words | Natural languages ~600–800 words | same |
| Montemurro & Zanette 2013 | Top informative word | shedy 0.00937 (optimal partition) | — | same |
| Amancio et al. 2013 | Intermittency I (VMS vs shuffled) | 1.433 (VMS) vs 1.423 (shuffled); Ī 1.890 vs 1.875 | Natural-language I (Table 1, OCR-approx.): en 1.29±0.14; pt 1.27±0.06; exception per Table 4 | PLoS ONE 8(7):e67310, doi:10.1371/journal.pone.0067310 |
| Amancio et al. 2013 | Bigram count B (VMS vs shuffled) | 2.637 (VMS) vs 2.333 (shuffled); range to 2.940 | NT 0.18±0.15; en 0.05±0.04; pt 0.10±0.05 (Table 1, OCR-approx.) | same |
| Amancio et al. 2013 | Clustering C | 0.999 (VMS) vs 0.981 (shuffled) | en 0.97±0.04; pt 0.97±0.03 | same |
| Amancio et al. 2013 | Zipf exponent c_N | not captured for the VMS from sources read | NT 1.99±0.11; en 1.93±0.06; pt 2.01±0.09 | same |
| Amancio et al. 2013 | Language-ID control p-value | — | p = 4.3×10⁻⁵ (English); 1.0×10⁻⁷ (Portuguese) | same |
| Hauer & Kondrak 2016 | Language-ID accuracy (monoalphabetic) | — | 97% across 380 languages | TACL 4:75–86, Q16-1006 |
| Hauer & Kondrak 2016 | Anagram word decoding | — | 93% word accuracy (50 ciphertexts, 5 languages) | same |
| Hauer & Kondrak 2016 | Alphagram distance ratio (expected/minimum) | >4 (VMS) | <2 (natural languages) | same |
| Hauer & Kondrak 2016 | VMS top language candidates | Hebrew, Malay, Standard Arabic, Amharic | — | same |
| Timm 2014 | p-glyph line-final rate | 62% | — | arXiv:1407.6639 |
| Timm 2014 | Paragraph gallow start | 617/716 (86%) | — | same |
| Timm 2014 | Line-initial 9/o/8/s | 68% (line start) | 50% (within line) | same |
| Timm 2014 | Distinct glyph groups | 8,133 (2,486 after hapax removal) | — | same |
| Timm 2016 | Identical-word co-occurrence | 0.52%–1.07% | Quran 0.20%–1.52% | arXiv:1601.07435 |
| Timm 2016 | Consecutive identical words | 0.01% | Quran 0.09% | same |
| Timm & Schinner 2020 | Network connectivity (ED1) | 6,796 / 8,026 words (84.67%) connected; longest path 21 | — | Cryptologia 44(1):1–19, doi:10.1080/01611194.2019.1596999 |
| Timm & Schinner 2020 | Character / bigram / trigram entropy (bits) | 3.85 / 6.01 / 7.92 (VMS Recipes) | Generated: 3.79 / 6.00 / 8.02 | same |
| Timm & Schinner 2020 | Word length (Gaussian mean, width) | 6.09, 3.30 (VMS Recipes) | Generated 5.73, 3.02 | same |
| Timm & Schinner 2020 | Random-walk fluctuation F(ℓ) | ≈0.51 ℓ^0.70 | Random walk ℓ^0.5 | same |
| Timm & Schinner 2023 | Folio-pair structure | 102 folios; 5,151 pairs; Currier A 53%, B 39% | — | Cryptologia 48(4):305–322, doi:10.1080/01611194.2023.2225716 |
| Timm & Schinner 2023 | MATTR (as cited, Lindemann 2022) | — | Latin Gallic War 0.61; Genesis 0.47 | same; primary: CEUR-WS Vol-3313 paper9 [UNVERIFIED] |
| Rozanova & Temerev 2026 | Glyph conditional entropy (bits) | 2.7 | ~3.5 (Latin, Italian, English) | arXiv:2608.17096 [UNVERIFIED body] |
| Rozanova & Temerev 2026 | Token predictability (share of entropy) | <1% | 2–10% (controls) | same |
| Rozanova & Temerev 2026 | Singleton types | 70% | 41% and 59–60% (controls) | same |
| Landini 2001 | Zipf / spectral | [UNVERIFIED] | — | Cryptologia 25(4):275–295, doi:10.1080/0161-110191889932 |
| Schinner 2007 | Random-walk fluctuation | [UNVERIFIED] | — | Cryptologia 31(2):95–107, doi:10.1080/01611190601133539 |
| Rugg 2004 | Generated word statistics | [UNVERIFIED] | — | Cryptologia 28(1):31–46, doi:10.1080/0161-110491892755 |
| Rugg & Taylor 2017 | Zipf and word-length reproduction | [UNVERIFIED] | Binomial word length (per Timm & Schinner 2020) | Cryptologia 41(3):247–268, doi:10.1080/01611194.2016.1206753 |


---

## Reddy/Bowern group: computational and structural studies

### Sravana Reddy & Kevin Knight, 2011 — What We Know About The Voynich Manuscript
- **Citation:** Reddy, S. & Knight, K. (2011). "What We Know About The Voynich Manuscript." Proceedings of the 5th ACL-HLT Workshop on Language Technology for Cultural Heritage, Social Sciences, and Humanities (LaTeCH 2011), Portland, OR. [UNVERIFIED: page range]
- **URL / local PDF:** local text /tmp/w3/reddy_knight_2011_latech.txt (read). PDF not saved to literature/pdfs.
- **Evidence class:** (a) for measurements; (b) for interpretation.
- **Method:** 43 pages (Biological, Stars, and other sections), 3,920 word types, 17,597 word tokens, 35 characters. Comparison corpora: first 28,551 words of the English WSJ corpus, 19,327 words of the Arabic Quran (Buckwalter transcription), 18,791 words of the Chinese Sinica Treebank. Tests: Zipf fit; unigram word entropy; vowel/consonant separation (Sukhotin on two Biological pages; two-state bigram HMM with EM, after Knight et al. 2006); gallows substitution (BESTSUB); punctuation test (word-edge-only characters); long-distance word correlation; page-level topic and word-length distributions.
- **Numeric results:**
  - Unigram word entropy (bits), Table 1: VMS B 9.666; English 10.07; Arabic 9.645; Chinese 10.31.
  - Word frequency distribution follows Zipf's law.
  - Two-state HMM: the last character of every word is emitted by one state and all other characters by the other, i.e. word grammar a\*b.
  - Currier K and L occur only at word edges, but removing them rarely yields a dictionary word; the authors conclude there is "most likely no punctuation."
  - Gallows: BESTSUB of a gallows is another gallows, not a lowercase letter.
  - Long-distance correlation table (T/Trand, column layout garbled in extraction): VMS B 38.8%, VMS All 15.6%, VMS B pages scrambled 0%, VMS All pages scrambled 0.444%, WSJ 1.34%. [UNVERIFIED: exact definition of the measure]
- **Conclusion (as stated):** Page-level topics and word/length frequency distributions "conform to natural language-like text" (quoted as such by Sterneck et al. 2021). The paper treats the script as likely non-alphabetic in several respects. [UNVERIFIED: exact wording of the final conclusion]
- **Critiques / replications:** Cited by Sterneck et al. (2021); Gaskell & Bowern (2022). No independent replication of the entropy numbers read.
- **Verification:** VERIFIED: Table 1 values, corpus sizes, Zipf and punctuation statements (read in text). [UNVERIFIED]: Table of long-distance correlation and exact conclusion wording.

### Claire L. Bowern & Luke Lindemann, 2021 — The Linguistics of the Voynich Manuscript (preprint)
- **Citation:** Bowern, C. L. & Lindemann, L. (2021). "The Linguistics of the Voynich Manuscript." Preprint (Yale Department of Linguistics). Journal/venue [UNVERIFIED].
- **URL / local PDF:** /tmp/w3/bowern_lindemann_2021_linguistics_voynich_preprint.txt (read in part).
- **Evidence class:** (b): review of linguistic evidence.
- **Method:** Review covering character entropy (h1 and conditional h2; Section 2.3.2), unsupervised morphological segmentation with Linguistica (Goldsmith), the "core-mantel-crust" model of Stolfi, and comparison with English, Arabic, Chinese, Hungarian and Hawaiian/Polynesian samples.
- **Numeric results:** Conditional character entropy h2 for Voynichese is lower than most natural-language samples and comparable to Hawaiian/Polynesian; Figure 4 shows h2 values per language [UNVERIFIED: figure values not extracted]. A segmentation comparison table lists values such as 8.85% (VMS B), 4.72% (English), 2.30% (VMS B), 2.50% (VMS B), 3.81% (Arabic), 16.5% (Chinese), 5.84% (Hungarian) [UNVERIFIED: column meanings]. Word-level structure statistics (m=1/2/3 and n=1/2 tables) [UNVERIFIED].
- **Conclusion (as stated):** Voynichese has low conditional entropy and strong positional regularity, unlike typical natural-language text; linguistic status is open.
- **Critiques / replications:** Internal (review article).
- **Verification:** [UNVERIFIED] for numbers; the h2 discussion (Section 2.3.2) was read.

### Daniel E. Gaskell & Claire L. Bowern, 2022 — Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text
- **Citation:** Gaskell, D. E. & Bowern, C. L. (2022). CEUR Workshop Proceedings. [UNVERIFIED: volume and workshop name]
- **URL / local PDF:** /tmp/w3/gaskell_bowern_2022_gibberish_ceur.txt (read).
- **Evidence class:** (a): peer-reviewed workshop paper.
- **Method:** 42 volunteers (2018 and 2019 classes, plus the authors) wrote short "gibberish" documents. Documents compared against meaningful texts across 42 metrics, including compression, conditional character entropy, repeated_chars/words, tripled_chars/words, charbias (character position in a line), wordbias (word position in a 200-word section), wordlen_autocorr, wordunique (mean normalised Levenshtein distance between vocabulary words), and zipf (LMZ statistic for Zipf fit; Urzúa 2000). Analysis: KDE density overlap (Jaccard index), per-metric probability that a sample falls within the 5–95% quantiles of meaningful text, and a random-forest classifier. Overlap rule: at least 5% overlap = "plausible"; at least 50% = "probable."
- **Numeric results:**
  - Gibberish reproduces meaningful text across all variables tested: 36 probable and 6 plausible matches (of 42).
  - Means differ significantly (p < 0.05) between gibberish and meaningful text. Gibberish has lower compression (information content), lower conditional character entropy, more repeated characters and words, higher charbias_mean and wordbias_mean, higher wordlen_autocorr, and less precise Zipf fit.
  - VMS vs meaningful text: plausibly resembles meaningful text on 38 of 42 metrics. VMS vs gibberish: plausibly resembles gibberish on 41 of 42. Exception: charbias_words_mean.
  - VMS and gibberish share all significant tendencies except charbias_mean, which does not differ significantly between VMS and meaningful text.
  - Random forest: all five VMS samples classed as closer to gibberish than meaningful text (score < 0.5), with low confidence. Top ten variables by importance, most to least: charbias_mean, wordbias_mean, wordbias_skew, wordbias_std, compression, repeated_words, repeated_chars, charbias_words_skew, charbias_std, wordlen_autocorr.
  - Word lengths: VMS shows positive autocorrelation (long-long-short-short), a pattern common in gibberish and in only a limited number of natural languages.
  - Contamination check: 2019 class vs 2018 class differed significantly only in charbias_mean +11%, charbias_skew −26%, chardist_shape −10%, unique_chars +6%. Omitting the authors' samples did not change conclusions.
- **Conclusion (as stated):** "While our results cannot conclusively establish whether the VMS is gibberish or not," Voynichese is statistically similar to human-produced meaningless text on most measured metrics.
- **Critiques / replications:** Positive word-length autocorrelation noted previously by one other publication (ref. [20] in the paper) [UNVERIFIED: identity].
- **Verification:** VERIFIED: numeric results above (read in text). [UNVERIFIED]: CEUR volume details, per-metric probability values beyond those stated.

### Claire L. Bowern & Daniel E. Gaskell, 2022 — Enciphered after all? Word-level text metrics are compatible with some types of encipherment
- **Citation:** Bowern, C. L. & Gaskell, D. E. (2022). CEUR Workshop Proceedings. [UNVERIFIED: volume and workshop name]
- **URL / local PDF:** /tmp/w3/gaskell_enciphered.txt (read in part; title confirmed in header).
- **Evidence class:** (a): workshop paper.
- **Method:** Word-level and character-level text metrics (same family as the gibberish paper) applied to Voynich EVA transcriptions and to manipulated versions of natural-language texts: enciphered and devowelled Latin (De Magia, Adso, Secreta Secretorum with scribal abbreviations), Uzbek, Turkish, Hawaiian; "No_vowel" condition; Timm & Schinner (2020) automatic composition as a control. Distance from the Voynich EVA basic sample (combined Currier A and B), with z-scored per-metric plots (Figure 3).
- **Numeric results:** [UNVERIFIED]: per-metric distances not extracted in this pass. Qualitative: several enciphered Latin texts and devowelled Uzbek/Turkish/Latin are among the closest matches; "no manuscript is as close as the other samples of Voynichese." De Magia closest on wordunique_skew but far on word-length metrics; devowelled Uzbek close on line word-bias but far on entropy measures.
- **Conclusion (as stated):** Encipherment approaches that merge phonemic contrasts gave the closest overall results. Removing vowels from Uzbek gives closer samples than from Hawaiian. "Aberrant character-level text metrics are not necessarily an indication that Voynich text is gibberish."
- **Critiques / replications:** None read.
- **Verification:** Title and authors VERIFIED from file header. Qualitative conclusions VERIFIED from Section 4 text. Numbers [UNVERIFIED].

### Sterneck, Polish & Bowern, 2021 — Topic Modeling in the Voynich Manuscript
- **Citation:** Sterneck, R., Polish, A. & Bowern, C. (2021). arXiv:2107.02858 [cs.CL], 6 July 2021. Yale University. [UNVERIFIED: later venue, if any]
- **URL / local PDF:** https://arxiv.org/abs/2107.02858 ; /tmp/w3/sterneck.txt (read). Code: github.com/rachelsterneck/voynich-topic-modeling.
- **Evidence class:** (c): exploratory computational study; preprint.
- **Method:** Latent Dirichlet Allocation (LDA), Latent Semantic Analysis (LSA), and Nonnegative Matrix Factorization (NMF) applied to page-level transcriptions of Beinecke MS 408. Topics compared against clusters derived from the illustrations and from paleographic (hand/scribe) analysis. Data from the Yale Beinecke digital library (brbl-dl.library.yale.edu).
- **Numeric results:** [UNVERIFIED]: topic counts and coherence scores not extracted. Qualitative: computationally derived clusters "match closely to a conjunction of scribe and subject matter (as per the illustrations)."
- **Conclusion (as stated):** The clusters provide "further evidence that the Voynich Manuscript contains meaningful text."
- **Critiques / replications:** Positions Amancio et al. (2013) as concluding Voynichese is compatible with natural languages; cites Reddy & Knight (2011) on page-level topics; cites Rugg (2004), Rugg & Taylor (2016), and Daruka (2020) on hoax text.
- **Verification:** VERIFIED: abstract and method (read). [UNVERIFIED]: numeric results.

### Massimiliano Zattera, 2022 — A New Transliteration Alphabet Brings New Evidence of Word Structure and Multiple "Languages" in the Voynich Manuscript
- **Citation:** Zattera, M. (2022). CEUR Workshop Proceedings. Independent researcher. [UNVERIFIED: volume and workshop name]
- **URL / local PDF:** /tmp/w3/zattera_2022_slot_alphabet_ceur.txt (read). Code: v4j library (github.com/mzattera/v4j); transcription file Interlinear_slot_ivtff_1.5.txt.
- **Evidence class:** (c): independent researcher; the grammar and the coverage numbers are directly checkable.
- **Method:** Proposes the "Slot alphabet" (transliteration from the Landini–Stolfi interlinear file). Non-regular word types are ignored. An ad-hoc algorithm builds a context-free grammar, pruned to maximise F1 on word types. Evaluation: precision, recall and F1 for each grammar (Table 2), compared against Roe, Palmer, Pelling, Vogt, Neal (NEAL_1a), and Stolfi grammars. Separate grammars are built per manuscript section.
- **Numeric results:**
  - 86.6% of Voynich tokens are classed as regular by the slot model. Only 1.5% of tokens are non-regular and appear at least twice.
  - The grammar generates over 96.5% of all tokens, but also about 1.4 × 10^20 non-Voynichese word types.
  - Table 2 (F1): Roe 0.043; Palmer 0; Pelling 0; Vogt (Recipes) 0.024; Neal_1a 0.012; Stolfi 0. The Slot grammar has the highest F1 of those compared.
- **Proposed 12-slot grammar (Figure 4, verbatim from the paper's rule listing; `->` is "generates", a comma separates alternatives, `<BEGIN>` and `<END>` are the initial and final rules):**

```
<BEGIN>:     -> 0_d, 0_q, 0_s, 1_o, 1_y, 2_l, 2_r, 3_tpkf, 4_C, 4_S, 5_TPK, 7_d, 8_a
0_d:         d -> 4_C, 4_S
0_q:         q -> 1_o
0_s:         s -> 4_C
1_o:         o -> 2_r, 3_tpkf, 4_C, 5_TPK, 6_eEB, 7_d, 8_a
1_y:         y -> 3_tpkf, 4_C, 4_S
2_l:         l -> 3_tpkf, 4_C, 4_S
2_r:         r -> 8_a
3_tpkf:      t, p, k, f -> 4_C, 6_eEB, 8_a, 8_o, 11_y
4_C:         ch -> 6_eEB, 8_a, 8_o, 10_d, 11_y
4_S:         sh -> 6_eEB, 8_o
5_TPK:       cth, cph, ckh -> 6_eEB, 8_a, 8_o
6_eEB:       e, ee, eee -> 7_s, 8_o, 10_d, 11_y, <END>
7_d:         d -> 8_a, 8_o
7_s:         s -> <END>
8_a:         a -> 9_iJ, 10_l, 10_m, 10_n, 10_r
8_o:         o -> 10_d, 10_l, 10_r, <END>
9_iJ:        i, ii -> 10_n, 10_r
10_d:        d -> 11_y, <END>
10_l:        l -> 11_y, <END>
10_m:        m -> <END>
10_n:        n -> <END>
10_r:        r -> <END>
11_y:        y -> <END>
<END>:
```

  Slot numbers 0–11 give 12 slots. In the paper's notation, slots 0–11 are the 12 slots; <BEGIN> and <END> are not slots.
- **Conclusion (as stated):** Voynich word types are described by a short slot structure, with a grammar that "outperforms, in terms of its F1 score, any other grammar proposed in the reviewed literature." Section-specific grammars suggest different "languages" (linked to Currier's A and B, which the author treats as "only a major distinction" among several).
- **Critiques / replications:** Compared against Stolfi's crust–mantle–core model, which the author says the slot model supersedes on regular tokens. Also compared to Cham's Curve-Line System (CLS), which the grammar "independently confirms." Edwards (Medium blog) links the slot model to D'Imperio's five-state HMM result [UNVERIFIED: read via search summary].
- **Verification:** VERIFIED: 86.6%, 1.5%, 96.5%, ~1.4 × 10^20, grammar rules (read in text). [UNVERIFIED]: Table 2 F1 values for Roe, Vogt and Neal were extracted from grep output; re-check before use.

### Lisa Fagin Davis, 2020 — How Many Glyphs and How Many Scribes? Digital Paleography and the Voynich Manuscript
- **Citation:** Davis, L. F. (2020). *Manuscript Studies: A Journal of the Schoenberg Institute for Manuscript Studies* 5(1), article 6. University of Pennsylvania Press. [UNVERIFIED: page range]
- **URL / local PDF:** /tmp/w3/davis2020.txt (read in part; abstract read).
- **Evidence class:** (b): paleographic analysis by an expert.
- **Method:** Digital paleography with DigiPal/Archetype and other annotation tools. Revisits paleographic analyses of Voynich glyphs. Target questions: how many letterforms there are, how many scribes can be identified, whether ligatures, majuscules and abbreviations occur.
- **Numeric results:** [UNVERIFIED]: glyph and scribe counts not extracted in this pass. Background facts stated in abstract (not numeric counts): parchment, ink and pigments dated to the early 15th century by forensic material evidence; provenance nearly unbroken from the 17th century.
- **Conclusion (as stated):** Abstract states the project "will revisit the paleographic analyses of the Voynich glyphs to propose answers" to the number of letterforms, scribe count, and scribal conventions, and discuss avenues for further research. The abstract says these questions "have never been satisfactorily answered." Final answers [UNVERIFIED].
- **Critiques / replications:** None read.
- **Verification:** VERIFIED: abstract text (read). [UNVERIFIED]: body numbers.

### Mary E. D'Imperio, 1978 — The Voynich Manuscript: An Elegant Enigma
- **Citation:** D'Imperio, M. E. (1978). *The Voynich Manuscript: An Elegant Enigma.* National Security Agency; reissued Aegean Park Press (1980). [UNVERIFIED: reissue details]
- **URL / local PDF:** https://www.govinfo.gov/content/pkg/GOVPUB-D-PURL-gpo58694/pdf/GOVPUB-D-PURL-gpo58694.pdf → literature/pdfs/dimperio1978_nsa_govinfo.pdf (141 pp.; scanned, poor OCR). The earlier literature/pdfs/dimperio1978.pdf is corrupt and was not overwritten.
- **Evidence class:** (b): historical survey by a government analyst.
- **Method:** Survey of Friedman, Tiltman, Currier, and later computer work. Describes:
  - Friedman's 1962–63 RCA computer study, at least 68,000 characters of text, with programs for word-length, character-position, and Markov-type statistics planned.
  - Krischer's 1969 Harvard study on a DEC PDP-1 with a light-pen transcription display. Krischer's statistical methods: an n-gram "redundancy" measure, an entropy-like "entropy" measure, and Markov analysis.
- **Numeric results (OCR-derived; [UNVERIFIED] until checked against the scan):** Krischer machine-read "approximately two percent, or 5,500 out of the 250,000 characters" of the manuscript. Krischer's own frequency counts total about 6,200 (D'Imperio notes this discrepancy and cannot account for it).
- **Conclusion (as stated):** Survey conclusion: the manuscript remains an unresolved puzzle; computer approaches so far have not produced a decipherment.
- **Critiques / replications:** Internal historical record.
- **Verification:** VERIFIED: PDF read (OCR text, 5,887 lines). Numbers OCR-derived [UNVERIFIED].

### Mary E. D'Imperio, 1979 — An Application of PTAH to the Voynich Manuscript
- **Citation:** D'Imperio, M. E. (ca. 1979). *National Security Agency Technical Journal* 24(2), pp. 65–91 (per Reeds' bibliography and voynich.nu). [UNVERIFIED]
- **URL / local PDF:** NSA URL https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/tech-journals/application-of-ptah.pdf returned an HTML page, not a PDF. Not saved. Declassified 2009 (DOCID 3562200, FOIA #58174) with redactions.
- **Evidence class:** (a) for the declassified original; (c) for interpretation of PTAH.
- **Method:** PTAH (identity: Zandbergen, voynich.nu, reports a hidden Markov model implementation). Runs on Voynich text at three levels (single symbols first). Comparison run on English text using a 12-state model. Final five-state transition matrix after 70 iterations. Training method presumably Baum–Welch [UNVERIFIED].
- **Numeric results:** Five-state transition matrix (values not read) [UNVERIFIED]. Qualitative: in English the five states move back and forth; in Voynichese they tend to form a single cyclic order.
- **Conclusion (as stated, via secondary sources):** The text "does not 'act like' natural language," and shows clear positional regularity of characters within words. D'Imperio saw this as supporting the Friedman–Tiltman view that an artificial language may underlie the text. D'Imperio credited an earlier HMM-style application to Krischer (1969) [UNVERIFIED: via voynich.nu].
- **Critiques / replications:** Acedo (2019) reports five-state results compatible with its own HMM, but comparison is hard because PTAH remains partly redacted [UNVERIFIED].
- **Verification:** [UNVERIFIED]: all details from search summaries (voynich.nu, Reeds' annotated bibliography, EMNLP 2022 "Sequence Models for Document Structure Identification", Edwards blog). Primary not read.

### Acedo, 2019 — A Hidden Markov Model for the Linguistic Analysis of the Voynich Manuscript
- **Citation:** Acedo, M. (2019). *Mathematical and Computational Applications* 24(1), article 14. https://www.mdpi.com/2297-8747/24/1/14
- **URL / local PDF:** mdpi.com returned HTTP 403 to fetch. Not read.
- **Evidence class:** (a): peer-reviewed.
- **Numeric results:** [UNVERIFIED]
- **Conclusion (as stated, via search summary):** Five-state results compatible with D'Imperio's PTAH results.
- **Verification:** [UNVERIFIED].

### Hauer & Kondrak, 2016 — Decoding Anagrammed Texts Written in an Unknown Language and Script (cross-reference; outside this slice)
- **Citation:** Hauer, B. & Kondrak, G. (2016). *Transactions of the Association for Computational Linguistics* 4, 75–86. Q16-1006.
- **URL:** https://aclanthology.org/Q16-1006/ ; https://transacl.org/ojs/index.php/tacl/article/view/821
- **Evidence class:** (a) for the method on known texts; (c) for the Voynich application.
- **Numeric results (from search summaries; [UNVERIFIED] primary):** 93% average decryption word accuracy on 50 ciphertexts in 5 languages. Voynich: 43 pages, 17,597 words, 95,465 characters, 35 characters (Currier alphabet). Hebrew is the single outlier in the leftmost bin of decomposition-pattern results; Malay second; Hebrew and Esperanto top by another measure. Over 80% of words are in a Hebrew dictionary (Kondrak, UAlberta news release).
- **Conclusion (as stated):** Results "could be interpreted either as tantalizing clues for Hebrew … or simply as artifacts of the combinatoric power of anagramming and language models."
- **Critiques:** Wellformedness blog (2018): untested assumption of anagramming plus substitution; confirmation bias; no likelihood check. Philologos (2018, Forward) rejects the Hebrew reading.
- **Verification:** [UNVERIFIED].

## Items not verified / not saved
- NSA PTAH PDF: URL returned HTML; not saved.
- Acedo 2019 (MDPI): HTTP 403; not read.
- Hauer & Kondrak 2016 primary: not downloaded (outside slice).
- Venues and page ranges for Bowern & Lindemann 2021, Bowern & Gaskell 2022, Gaskell & Bowern 2022, Zattera 2022, and Davis 2020 are [UNVERIFIED].
- Body numbers for Bowern & Lindemann (h2 by language, segmentation tables), Gaskell & Bowern "Enciphered" (per-metric distances), Sterneck (topic statistics), and Davis (glyph/scribe counts) are [UNVERIFIED].


---

# Part 4 — Word structure, word statistics and repetition

Scope: word-level structure (Stolfi's crust/mantle/core grammar; the Chinese/monosyllabic theory), word-length distribution, Zipf/rank-frequency, repetition and reduplication, minimal-pair and edit-distance networks, label statistics, word length vs. frequency, TTR/MATTR against comparison texts, and 2010–2026 word-level work.

Conventions: "EVA" = EVA tokens as in the cited transliteration. Each entry names its own unit. Stolfi's 2000 word lengths are in his own symbol alphabet and are not comparable to raw EVA token lengths. Timm's glyph-group units are not comparable to Stolfi's or EVA.

Evidence classes: (a) peer-reviewed or established measurement; (b) widely accepted expert inference; (c) contested or speculative.

Marking rule: `[UNVERIFIED]` on a number means the value was not re-checked against the source text in this pass. `[title UNVERIFIED]` / `[URL UNVERIFIED]` means the wording or address was not confirmed from a source read.

---

## Summary table

Numbers marked `[UNVERIFIED]` are secondary or not re-checked. Compare only within a row.

| statistic | Voynich value | comparison value(s) | source |
|---|---|---|---|
| Mean distinct-word length (Stolfi symbol alphabet) | 5.5 (max 10) | — | Stolfi 2000 (word length) |
| Mean word length, EVA tokens | ≈5.0–5.1 chars/word (ZL 38,805 tokens; GC 40,530) | — | Zandbergen a4_word (2025) |
| Currier A / B paragraph-mean word length (Timm units) | 4.9 / 5.2 | — | Timm 2014 (arXiv 1407.6639) |
| First line of paragraph vs other lines (Timm units) | 5.45 vs 5.07 | — | Timm 2014 |
| Paragraph-initial word length (Timm units) | 6.3 vs 5.0 overall | — | Timm 2014 |
| Word length with / without gallow (Timm units) | 5.74 / 4.5 | — | Timm 2014 |
| Crust dealers per word (Stolfi grammar) | mean 1.57 | — | Stolfi 2000 (word grammar) |
| Abnormal (grammar-rejected) words | 1,295 text tokens (3.7%); 127 label tokens (12.4%) | — | Stolfi 2000 |
| Grammar-accepted possible types vs manuscript types | ≈1.4×10^20 vs ≈4,500 | — | Stolfi 2000 |
| Regular / separable / unstructured tokens (of 38,469) | 86.6% / 10.4% / 3.0% | — | Zattera 2022 (CEUR paper 10) |
| Tiltman / Roe / Firth lists: text tokens found | 10,863 (30.15%) / 3,804 (10.6%) / 16,074 (44.6%) | — | Stolfi 2025 Part 2 |
| Word types and tokens (whole VMS, 225 pages, Reddy & Knight) | 8,114 / 37,919 (Reddy & Knight 2011); 8,343 / 38,469 (Zattera 2022); 7,022 / 32,747 (Rozanova & Temerev 2026, own tokenisation) | — | as listed |
| Unigram word entropy (bits) | VMS B 9.666 | English 10.07; Arabic 9.645; Chinese 10.31 | Reddy & Knight 2011 |
| Word predictability, unigram / bigram | VMS B 2.30% / 2.50% | English 4.72% / 11.9%; Arabic 3.81% / 14.2%; Chinese 16.5% / 19.8%; Hungarian 5.84% / 13.0% | Reddy & Knight 2011 |
| Single-word entropy (bits) | ≈10; first 8,000 words of stars 9.9 | — | Zandbergen wordent (2019) |
| Cumulative bits, first 1–4 characters | VMS stars 3.23 / 5.21 / 7.24 / 8.78 `[UNVERIFIED]` | Dante 4.03 / 6.32 / 7.98 / 8.66; Pliny 4.06 / 6.47 / 8.41 / 9.37 `[UNVERIFIED]` | Zandbergen wordent (2019) |
| Zipf exponent | not measured in sources read | — | — |
| Full-word reduplication | A 0.84%, B 0.94% | corpus samples 0.02–4.8% (average 0.63%); Germanic 0.37%, Romance 0.36%, Iranian 0.25%, Semitic 0.36% | Bowern & Lindemann 2021 |
| Top word share, A | daiin 4.5%, chol 2.5% | — | Bowern & Lindemann 2021 |
| Top word share, B | chedy 2.1%, ol 1.8%, shedy 1.8% | — | Bowern & Lindemann 2021 |
| Hapax share of types | 69.7% (control max 67.7%) | Naibbe 41–42% (as reported by Rozanova) | Rozanova & Temerev 2026 |
| Hapax share, distinct words | 70.2% = 5,886 of 8,383 `[UNVERIFIED]` | — | Turenne 2026 |
| Adjacent-token MI excess over token entropy | 0.79% | controls 2.02–9.72% `[UNVERIFIED]` | Rozanova & Temerev 2026 |
| Edit-distance-1 ratio, observed / shuffled | 1.12 | prose 0.28–0.56 `[UNVERIFIED]` | Rozanova & Temerev 2026 |
| Conditional char entropy h2 (words) | A 2.17; B 2.01; without qo-/-dy 2.23 / 2.24 | Latin ≈3.5 (glyph level, Rozanova; different unit); Naibbe 2.323 (CUVA glyph conditional entropy, mean of 20 reference ciphertexts; Greshko CSVs) | Bowern & Lindemann 2021; Rozanova & Temerev 2026; Greshko 2025 CSVs |
| Repetition share, glyphs in words (Sproat measure) | ZL 0.591 | — | Zhang & Sheng 2026 |
| Repetition share, words in lines | ZL 0.201 | — | Zhang & Sheng 2026 |
| Label words on own page vs random pages | 0.144 vs 0.123–0.146 (p = 0.09) | — | Zhang & Sheng 2026 |
| Symbol-reuse ACF: lags significant | VMS 90.4% of 760 lags; 90.1% significant and positive | English fiction ≈88% not significant | Matlach et al. 2022 |
| Symbol-reuse ACF, mean per text | VMS most extreme of 21 samples; Timm–Schinner generator nearest | — | Matlach et al. 2022 (Table 4 values `[UNVERIFIED]`) |
| Direction gap ∆ (LTR − RTL), n = 2 / 3 / 4 | 0.0653 / 0.0167 / 0.0058 | English and French LTR: negative | Parisel 2025 (not peer-reviewed) |
| Boundary cross-MI, A / B | 0.586 / 0.498 | — | Parisel 2026a |
| E→S rate, all | 80.6% | — | Parisel 2026a |
| Currier A/B classification | 89.2% held-out accuracy; A/B explains 29% of variance | — | Parisel 2026b |
| MATTR (window 1000) | VMS between Germanic/Romance and Semitic/Slavic (figure values `[UNVERIFIED]`) | 160 languages in 10 families | Lindemann 2022 |
| MATTR (window 500) | VMS between Latin and Middle Dutch (graph `[UNVERIFIED]`) | — | Gheuens 2019 |
| Label h2 / share of text | 2.309 (labels) vs 1.973 (B text); labels 13% of text | — | Lindemann & Bowern 2021 |
| Consecutive same-word repetition (Timm) | not extracted | — | Timm 2016 |

---

## 1. Word grammar and the Chinese/monosyllabic theory

### Stolfi, 2000 — Word grammar (crust, mantle, core)
- **Citation:** J. Stolfi, word-grammar note, 14 June 2000. Web note; not peer-reviewed. Title `[title UNVERIFIED]`.
- **URL / local PDF:** `[URL UNVERIFIED]` (Stolfi's site, EXPORT 00-06-07). The same model is described in `literature/pdfs/stolfi_2025_properties_part2_word_structure.pdf`.
- **Evidence class:** (a) for the counts; (c) for the grammar as a model of word formation. Stolfi calls the mantle structure "probably the weakest part of our paradigm".
- **Method:** Stolfi's symbol alphabet. Each word is split into crust (initial/final gallows and dealers), mantle (medial glyphs) and core. Words the grammar rejects are "abnormal" and counted separately.
- **Numeric results:**
  - Initial gallows: k 7,084 (0.39876), t 4,162 (0.23428), p 1,159 (0.06524), f 299 (0.01683).
  - Abnormal: 1,295 text tokens (3.7%); 127 label tokens (12.4%).
  - Crust dealers per word: mean 1.57.
  - The grammar accepts about 1.4×10^20 types vs about 4,500 in the manuscript.
  - Normal-word percentages, abnormal-class breakdown and dealer distribution `[UNVERIFIED]`.
- **Conclusion (as stated by author):** The word structure can be described by a small grammar; the mantle is the weakest part of the model.
- **Critiques / replications:** Zattera (2022) criticises the mantle model (see below). Parisel (2026a) finds positional and directional constraints that a finite grammar does not capture by itself.
- **Verification:** VERIFIED for the headline counts; secondary figures `[UNVERIFIED]`.

### Stolfi, 2002 — "Chinese redux" (monosyllabic comparison)
- **Citation:** J. Stolfi, "Chinese redux", web note, January 2002. Follows his 1997 "Generalized Chinese theory" note. Not peer-reviewed. Title `[title UNVERIFIED]`.
- **URL / local PDF:** `[URL UNVERIFIED]`.
- **Evidence class:** (c). A monosyllabic/Chinese-like hypothesis based on word counts.
- **Method:** Word counts for the VMS against Vietnamese, English and Latin texts.
- **Numeric results:** VMS 35,027 tokens, 6,525 distinct. Comparison counts as Stolfi gives them: Vietnamese 1,706; English 4,869; Latin 6,634. Whether these are distinct-word or token counts for the comparison texts was not re-checked `[UNVERIFIED]`.
- **Conclusion (as stated by author):** The VMS profile is compatible with a monosyllabic, Chinese-like language, presented as a hypothesis.
- **Critiques / replications:** Reddy & Knight (2011) find VMS word entropy (9.666 bits) below Chinese (10.31) and English (10.07). Montemurro & Zanette (2013) find VMS information per word well below Chinese. No peer-reviewed replication of the Chinese reading was located.
- **Verification:** VERIFIED for the VMS counts. Stolfi's 1997 "Generalized Chinese theory" note returned HTTP 404 → `[UNVERIFIED]`.

### Stolfi, 2025 — Properties of the Voynich manuscript, Part 2: word structure (revision 2025-04-25)
- **Citation:** J. Stolfi, Part 2 of "Properties of the Voynich manuscript", revision 25 April 2025. Not peer-reviewed.
- **URL / local PDF:** `literature/pdfs/stolfi_2025_properties_part2_word_structure.pdf`
- **Evidence class:** (b) for the counts; (c) for the generation model.
- **Method:** Grammar-generated word forms compared against Tiltman, Roe and Firth word lists found in the text.
- **Numeric results:**
  - Tiltman: 240 generated; 149 found in VMS; 10,863 tokens (30.15%).
  - Roe: 78 generated; 3,804 tokens (10.6%).
  - Firth: 496 generated; 366 found in text; 16,074 tokens (44.6%).
  - Percentage columns in the PDF are blank placeholders in this revision; token percentages are as in the text.
- **Conclusion (as stated by author):** Coverage differs strongly across candidate lists; Firth gives the largest token coverage.
- **Critiques / replications:** None located in sources read.
- **Verification:** VERIFIED (PDF read).

### Zattera, 2022 — slot-based transliteration and word structure (CEUR Vol-3313, paper 10)
- **Citation:** M. Zattera, CEUR-WS Vol-3313, paper 10 (ICVMS 2022). Title `[title UNVERIFIED]`.
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_zattera_slot_alphabet.pdf`; author's note 006 (https://mzattera.github.io/v4j/006/) `[URL UNVERIFIED]`.
- **Evidence class:** (a) for the counts (conference paper); (c) for the multi-language reading.
- **Method:** Slot-based alphabet over the full text. Words classed as regular (fit grammar), separable (decomposable), or unstructured. Decision tree for the classification.
- **Numeric results:** 38,469 tokens; 8,343 types.
  - Regular 27,114 tokens (86.6%); separable 3,249 (10.4%); unstructured 954 (3.0%).
  - By type: regular 51.3%, separable 37.1%, unstructured 11.7%.
  - Decision tree 92% accuracy vs 54% for a random-group control.
  - Per-class type counts `[UNVERIFIED]`.
- **Conclusion (as stated by author):** Word structure is strongly regular; the data suggest more than one underlying "language" or sub-system.
- **Critiques / replications:** Criticises Stolfi's mantle model. The multiple-language reading is not established.
- **Verification:** VERIFIED (paper and note read).

---

## 2. Word-length distribution

### Stolfi, 2000 — Word length distribution
- **Citation:** J. Stolfi, word-length note, December 2000. Title `[title UNVERIFIED]`.
- **URL / local PDF:** `[URL UNVERIFIED]`.
- **Evidence class:** (a) for the observed distribution; (c) for the binomial as an explanation.
- **Method:** Lengths of distinct words in Stolfi's symbol alphabet, fitted to a binomial model.
- **Numeric results:** Distinct-word length ≈ binomial(9, k−1)/2^9; mean 5.5; max 10.
- **Conclusion (as stated by author):** The distribution is centred and nearly symmetric, which the author treats as unusual for natural language.
- **Critiques / replications:** Timm (2016) cites the mean 5.5. Greshko (2025) reports a quasi-binomial for the Naibbe cipher (`[UNVERIFIED]`, see §9).
- **Verification:** VERIFIED (source read).

### Zandbergen, 2025 (a4_word) and 2019 (wordent)
- **Citation:** R. Zandbergen, voynich.nu pages "a4_word" (updated 24 May 2025) and "wordent" (2019). Web; not peer-reviewed.
- **URL / local PDF:** https://www.voynich.nu/a4_word.html ; https://www.voynich.nu/wordent.html `[URL UNVERIFIED]`
- **Evidence class:** (a) for counts; (b) for entropy calculation.
- **Method:** Word and character counts by transliteration (ZL, GC, TT). Cumulative entropy by first 1–4 characters of each word.
- **Numeric results:**
  - ZL: 194,570 characters.
  - Word tokens: GC 40,530 / 38,071 (with / without quote symbols); ZL 38,805 / 36,072; TT — / 36,940.
  - Word types: GC 9,814 / 10,553; ZL 8,412 / 9,467; TT — / 8,545.
  - Mean ≈5.0–5.1 characters/word.
  - Single-word entropy ≈10 bits; first 8,000 words of stars 9.9 bits.
  - Cumulative bits `[UNVERIFIED]` (see summary table).
- **Conclusion (as stated by author):** VMS word starts are more constrained than the Dante and Pliny samples on the same measure.
- **Critiques / replications:** Not located.
- **Verification:** VERIFIED for counts; cumulative-bit values `[UNVERIFIED]`. Quote-symbol tokens are private-use glyphs in the source and are not reproduced.

### Timm, 2014 — arXiv 1407.6639
- **Citation:** T. Timm, arXiv:1407.6639, 2014. Preprint. Title `[title UNVERIFIED]`.
- **URL / local PDF:** https://arxiv.org/abs/1407.6639 ; `literature/pdfs/timm_2014_arxiv_1407.6639.pdf`
- **Evidence class:** (a) for glyph-group counts; (c) for the generation hypothesis.
- **Method:** Timm's glyph-group units. Word lengths by paragraph and line position; words with and without gallows.
- **Numeric results (Timm units):** Currier A paragraph mean 4.9 vs B 5.2; first line of paragraph 5.45 vs others 5.07; paragraph-initial 6.3 vs overall 5.0; words with gallow 5.74 vs without 4.5.
- **Conclusion (as stated by author):** Word length depends on position and on gallows, which points to a generation rule.
- **Critiques / replications:** Timm (2016) builds on these figures.
- **Verification:** VERIFIED (source read) for the length figures; series counts below `[UNVERIFIED]`.

### Turenne, 2026 — pastiche hypothesis (arXiv 2609.20835 v1) `[title UNVERIFIED]`
- **Citation:** N. Turenne, arXiv:2609.20835v1, 2026. Preprint; not peer-reviewed.
- **URL / local PDF:** https://arxiv.org/abs/2609.20835 ; `literature/pdfs/turenne_2026_pastiche_arxiv_2609.20835.pdf`
- **Evidence class:** (c).
- **Method:** Word lengths in the generator are a uniform input over {3, 4, 5}. Corpus counts: 8,383 distinct words; hapax 5,886 (70.2%) `[UNVERIFIED]`; top words B1A3G1 (849) and A1B2 (558) `[UNVERIFIED]`.
- **Numeric results:** Zipf: "closely follows" a power law; slope not in the text read.
- **Conclusion (as stated by author):** A pastiche-type generator reproduces the word-level profile.
- **Critiques / replications:** The uniform {3, 4, 5} length input is an assumption. It does not match the measured mean of about 5.0–5.5 glyphs and is not validated against the measured length distribution.
- **Verification:** VERIFIED (source read) for method; counts `[UNVERIFIED]`.

---

## 3. Zipf and rank-frequency

No source read gave a fitted Zipf exponent for the VMS.

### Landini, 2001 — spectral analysis of linguistic structure
- **Citation:** G. Landini, Cryptologia 25(4):275–295 (2001), doi:10.1080/0161-110191889932. Title `[title UNVERIFIED]`.
- **URL / local PDF:** none. Publisher returned HTTP 403.
- **Evidence class:** (a) peer-reviewed; numbers `[UNVERIFIED]`.
- **Method (secondary sources):** Spectral analysis of the text with spaces removed; Zipf-type fit described as "smooth, approximate".
- **Numeric results:** A 99.86% representation claim by 27 characters is attributed to this paper in secondary sources only `[UNVERIFIED]`.
- **Conclusion (as stated by author, secondary):** Linguistic structure detectable by spectral analysis.
- **Critiques / replications:** None verified.
- **Verification:** [UNVERIFIED].

### Ponnaluri, 2024 — "The Voynich Manuscript was written in a single, natural language" `[title UNVERIFIED]`
- **Citation:** Ponnaluri, Cryptologia 49(6):505–524 (2024), doi:10.1080/01611194.2024.2414128.
- **URL / local PDF:** https://doi.org/10.1080/01611194.2024.2414128 (HTTP 403); no local PDF.
- **Evidence class:** (c) for the "single natural language" conclusion.
- **Method (abstract/snippets only):** Word types, tokens, rank-frequency, Zipf's law, Brevity law, Heaps' law; A/B and scribe splits.
- **Numeric results:** `[UNVERIFIED]`.
- **Conclusion (as stated by author, from snippets):** The text obeys word-level laws of natural language and is consistent with a single language.
- **Critiques / replications:** Zhang & Sheng (2026) argue that such tests do not separate language from copying.
- **Verification:** [UNVERIFIED].

### Rozanova & Temerev, 2026 — arXiv 2608.17096 `[title UNVERIFIED]`
- **Citation:** L. Rozanova & A. Temerev, arXiv:2608.17096, 2026. Preprint.
- **URL / local PDF:** https://arxiv.org/abs/2608.17096 ; `literature/pdfs/arxiv_2608.17096_rozanova_temerev_glyph_not_letter.pdf`
- **Evidence class:** (a) for counts; (c) for interpretation.
- **Method:** 32,747 tokens in 3,950 lines. Natural-prose, catalogue and shuffled controls. Measures: h2, type/token ratio, singleton share, adjacent-token MI, edit-distance-1 ratio.
- **Numeric results:** h2 2.69 (Latin ≈3.5); 7,022 distinct forms; singletons 69.7% of types (control max 67.7%); adjacent-token MI excess 0.79% of token entropy; edit-1 ratio observed/shuffled VMS 1.12, prose 0.28–0.56 `[UNVERIFIED]`. Naibbe h2 2.71.
- **Conclusion (as stated by authors):** VMS units (glyph, token, space) are not the letter/word/space units of natural language; word-level statistics do not by themselves decide between language and a non-linguistic generator.
- **Critiques / replications:** Not peer-reviewed.
- **Verification:** VERIFIED (source read) for headline values; control ranges `[UNVERIFIED]`.

### Parisel, 2025 — directionality (arXiv 2509.10573 v4) `[title UNVERIFIED]`
- **Citation:** C. Parisel, arXiv:2509.10573 v4, September 2025. Preprint; not peer-reviewed.
- **URL / local PDF:** https://arxiv.org/abs/2509.10573 ; `literature/pdfs/parisel_2025_directionality_arxiv_2509.10573.pdf`
- **Evidence class:** (c).
- **Method:** Laplace-smoothed n-gram perplexity, LTR vs RTL. ∆ = X_LTR − X_RTL. English and French LTR as controls.
- **Numeric results (VMS):** ∆ n=2 ≈ 0.0653; n=3 ≈ 0.0167; n=4 ≈ 0.0058. English and French LTR give negative ∆. Confidence intervals `[UNVERIFIED]`.
- **Conclusion (as stated by author):** VMS is more predictable RTL than LTR, consistent with a right-to-left-optimised script.
- **Critiques / replications:** Control set is small (two languages).
- **Verification:** VERIFIED (source read) for the ∆ values.

### Zhang & Sheng, 2026 — calibrated tests on the VMS (arXiv 2610.34499 v2) `[title UNVERIFIED]`
- **Citation:** Zhang & Sheng, arXiv:2610.34499 v2, November 2026. Preprint.
- **URL / local PDF:** https://arxiv.org/abs/2610.34499 (HTML read; no local PDF).
- **Evidence class:** (c) for the conclusion; (a) for the measurement design as described.
- **Method:** Calibrated tests on plaintext and encrypted reference corpora: conditional entropy, classifier, repetition measure (Sproat 2014 share of repeats of the immediately preceding unit; 0.10 threshold for nonlinguistic), Yule's K.
- **Numeric results (ZL):** glyphs in words 0.591; words in lines 0.201; label words on own page 0.144 vs 0.123–0.146 on random pages (p = 0.09). Plaintext ranges and other table values `[UNVERIFIED]`.
- **Conclusion (as stated by authors):** Copying cannot be separated from language by entropy, classifier, repetition or Yule's K. This disputes the Tanaka-Ishii & Aihara (2015) placement of VMS among natural languages `[UNVERIFIED]`.
- **Critiques / replications:** Not peer-reviewed; calibration sets are the main point of contention.
- **Verification:** VERIFIED for the values listed; others `[UNVERIFIED]`.

---

## 4. Repetition and reduplication

### Timm, 2014 — arXiv 1407.6639 (repetition section)
- **Citation:** see §2.
- **Evidence class:** (a) counts; (c) hypothesis.
- **Method:** Similarly spelled word series and recurrence within a few lines, in Timm's glyph-group units.
- **Numeric results (Timm units):** Daiin series ≈15% of words; ol series 33%; chedy series 31%. Words occurring 7 times: 120 of 140 cases (85%) have a similar word within three lines. Spelling-variant counts `[UNVERIFIED]`.
- **Conclusion (as stated by author):** Similar words cluster near each other.
- **Critiques / replications:** Timm (2016) extends the analysis.
- **Verification:** VERIFIED for the percentages above.

### Timm, 2016 — co-occurrence patterns (arXiv 1601.07435) `[title UNVERIFIED]`
- **Citation:** T. Timm, arXiv:1601.07435, 2016. Preprint. Journal version not confirmed `[UNVERIFIED]`.
- **URL / local PDF:** https://arxiv.org/abs/1601.07435 ; `literature/pdfs/timm2016_co_occurrence_arxiv1601.07435.pdf`
- **Evidence class:** (a) for the measurements as printed; (c) for the "not natural language" reading.
- **Method:** Co-occurrence of identical and similar word types by line and position. Comparison texts and method details `[UNVERIFIED]`.
- **Numeric results:**
  - Consecutive identical word: 0.95% of VMS word pairs (`[UNVERIFIED]`; Quran comparison value `[UNVERIFIED]`).
  - Paragraph-initial words carry an extra gallow in 86% of cases.
  - Line-initial word starts with 9, o, 8 or s in 68% of paragraph cases vs 50% within lines `[UNVERIFIED]`.
  - Second word of a line shorter than the first in 48% of lines; longer in 32%.
  - Example: 1c89 "chedy" (501) / 2c89 "shedy" (426) `[UNVERIFIED]`.
  - Words occurring at least four times can be transformed into one another by a single glyph substitution, addition or deletion.
- **Conclusion (as stated by author):** Similar word types co-occur in a distribution "not compatible with natural languages".
- **Critiques / replications:** Montemurro & Zanette (2013) read a similar effect as linguistic. Language Log (September 2024) reports Timm's objection that 4.8% full-word reduplication is "far too high for natural languages" (Timm & Schinner, p. 318) `[UNVERIFIED]`.
- **Verification:** VERIFIED (source read) for the conclusion and the 86%, 48% and 32% figures; other numbers `[UNVERIFIED]`.

### Timm & Schinner, 2020 — "A Possible Generating Algorithm of the Voynich Manuscript" (Cryptologia 44(1):1–19; doi:10.1080/01611194.2019.1596999)
- **Citation:** T. Timm & A. Schinner, Cryptologia 44(1):1–19 (2020).
- **URL / local PDF:** `literature/pdfs/timm_schinner2020_generating_algorithm.pdf`. Generator code on Zenodo `[URL UNVERIFIED: DOI 10.5281/zenodo.2531632]`.
- **Evidence class:** (c). The generator is a model.
- **Method:** A scribe copies an earlier word, often nearby, changing a glyph or two.
- **Numeric results:** Not extracted in this slice.
- **Conclusion (as stated by authors):** The generator reproduces key VMS properties at character and word level.
- **Critiques / replications:** Rozanova & Temerev (2026) port it: 62% singletons vs VMS 54% `[UNVERIFIED]`. Matlach et al. (2022) find its symbol-reuse ACF is the nearest text to the VMS.
- **Verification:** VERIFIED (mechanism and venue from paper read in an earlier session).

### Timm & Schinner, 2024 — "The Voynich manuscript: discussion of text creation hypotheses" (Cryptologia 48(4):305–322; doi:10.1080/01611194.2023.2225716)
- **Citation:** T. Timm & A. Schinner, Cryptologia 48(4):305–322 (2024). The peer file is named 2023 (accepted manuscript).
- **URL / local PDF:** `literature/pdfs/timm_schinner2023_text_creation_hypotheses.pdf`; https://lingbuzz.net/lingbuzz/007480 `[URL UNVERIFIED]`
- **Evidence class:** (c) for the argument.
- **Method:** Discussion of Gaskell & Bowern (2022) and the generator hypothesis.
- **Numeric results:** The 4.8% reduplication figure (p. 318, via Language Log) was not located in the accepted manuscript as read `[UNVERIFIED]`. Other figures `[UNVERIFIED]`.
- **Conclusion (as stated by authors):** Gaskell & Bowern's bias result does not decide gibberish vs non-gibberish; the generator reproduces key VMS properties.
- **Critiques / replications:** Bowern & Gaskell (2022) respond that repetition ratios alone do not decide the question.
- **Verification:** VERIFIED for the argument; numbers `[UNVERIFIED]`.

### Bowern & Lindemann, 2021 — "The linguistics of the Voynich manuscript" (Annual Review of Linguistics 7:285–308; doi:10.1146/annurev-linguistics-011619-030613; preprint arXiv 2010.14697)
- **Citation:** C. Bowern & L. Lindemann, Annual Review of Linguistics 7:285–308 (2021).
- **URL / local PDF:** https://doi.org/10.1146/annurev-linguistics-011619-030613 ; `literature/pdfs/bowern_lindemann_linguistics_of_voynich.pdf`
- **Evidence class:** (a) for measurements; (b) for conclusions.
- **Method:** Word and character statistics on Currier A and B; top-word lists; full-word reduplication against natural-language samples.
- **Numeric results:**
  - h2: A 2.17, B 2.01; without qo-/-dy affixes 2.23 and 2.24.
  - Top words A: daiin 4.5%, chol 2.5%. Top words B: chedy 2.1%, ol 1.8%, shedy 1.8%. Further entries in the top-10 lists `[UNVERIFIED]`.
  - Full-word reduplication: A 0.84%, B 0.94%; corpus samples 0.02%–4.8%, average 0.63%; Germanic 0.37%, Romance 0.36%, Iranian 0.25%, Semitic 0.36%.
- **Conclusion (as stated by authors):** Voynichese shows word- and character-level predictability without a known parallel; the review does not settle whether it encodes a natural language.
- **Critiques / replications:** Timm's 4.8% objection (see Timm & Schinner 2024). Note: this is a full-word reduplication rate, a different measure from Timm's identical-neighbour counts.
- **Verification:** VERIFIED (review and preprint read in an earlier session); extended top-word lists `[UNVERIFIED]`.

### Lindemann & Bowern, 2021 — arXiv 2010.14697 v2 (18 May 2021) — character entropy `[title UNVERIFIED]`
- **Citation:** L. Lindemann & C. Bowern, arXiv:2010.14697v2, 2021. Preprint.
- **URL / local PDF:** https://arxiv.org/abs/2010.14697 ; `literature/pdfs/lindemann_bowern_2010.14697.pdf`
- **Evidence class:** (a).
- **Method:** Character entropy and word statistics for VMS A, B and labels against modern and historical texts.
- **Numeric results:** Voynich B: 145,745 characters; 32 glyphs; 23,226 words; 4,947 types; h2 1.973. Labels h2 2.309 (13% of text). Other label rows and column mapping `[UNVERIFIED]`.
- **Conclusion (as stated by authors):** VMS is an outlier in character entropy among historical European texts; word-level measures are less extreme `[UNVERIFIED]`.
- **Critiques / replications:** Lindemann (2022) builds on these metrics.
- **Verification:** VERIFIED for the B-text values; label rows `[UNVERIFIED]`.

### Gaskell & Bowern, 2022 — CEUR Vol-3313, paper 4 `[title UNVERIFIED]`
- **Citation:** D. E. Gaskell & C. L. Bowern, CEUR-WS Vol-3313, paper 4 (ICVMS 2022).
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_gaskell_bowern_gibberish.pdf`; code `[URL UNVERIFIED]`.
- **Evidence class:** (a) for the paper; (b) for the classifier inference.
- **Method:** 42 volunteers wrote gibberish; 75 meaningful texts (about 5.6 million words); 42 metrics including repeated words and characters; word-length autocorrelation.
- **Numeric results:** VMS classed like gibberish on 41 of 42 metrics. Per-metric values `[UNVERIFIED]`.
- **Conclusion (as stated by authors):** Human gibberish shows more repetition than meaningful text; VMS resembles gibberish on these metrics.
- **Critiques / replications:** Timm & Schinner (2024). Bowern & Gaskell (2022) respond with cipher manipulations.
- **Verification:** VERIFIED for counts and the 41/42 result as read; figures `[UNVERIFIED]`.

### Bowern & Gaskell, 2022 — CEUR Vol-3313, paper 6 `[title UNVERIFIED]`
- **Citation:** C. L. Bowern & D. E. Gaskell, CEUR-WS Vol-3313, paper 6.
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_bowern_gaskell_enciphered.pdf`
- **Evidence class:** (a) for manipulations; (b) for the inference.
- **Method:** 22 manipulations of Latin text, scored with the paper-4 metrics.
- **Numeric results:** Crema cipher and bigraph encodings bring Latin conditional entropy to VMS levels. Other values `[UNVERIFIED]`.
- **Conclusion (as stated by authors):** Several encipherments produce VMS-like word-level metrics.
- **Critiques / replications:** Timm & Schinner (2024) reject the reading.
- **Verification:** VERIFIED for the manipulation count and the Crema/bigraph result; figures `[UNVERIFIED]`.

### Matlach, Janečková & Dostál, 2022 — symbol-reuse autocorrelation (PLOS ONE 17(1):e0260948) `[title UNVERIFIED]`
- **Citation:** Matlach, Janečková & Dostál, PLOS ONE 17(1):e0260948 (2022).
- **URL / local PDF:** DOI `[UNVERIFIED]`; no local PDF.
- **Evidence class:** (a).
- **Method:** Autocorrelation function (ACF) of symbol reuse over 40 lags; 21 samples including VMS, the Timm–Schinner generator output, natural-language texts and encrypted samples.
- **Numeric results:**
  - English fiction (one book): about 88% of lags not significant.
  - VMS: 90.4% of 760 lags significant; 90.1% significant and positive.
  - VMS has the most extreme mean ACF of the 21 samples; Timm–Schinner generator nearest. Table 4 cell values `[UNVERIFIED]`.
  - Multidimensional scaling explains 96.8% of variance.
- **Conclusion (as stated by authors):** The VMS has an autoregressive symbol-reuse pattern unlike the natural-language and encrypted samples tested; the nearest is a pseudorandom generator.
- **Critiques / replications:** Not located.
- **Verification:** VERIFIED for 90.4%, 90.1%, 96.8% and English 88%; Table 4 `[UNVERIFIED]`.

---

## 5. Minimal-pair and edit-distance-1 networks

### Rozanova & Temerev, 2026
- Edit-1 ratio observed / shuffled: VMS 1.12; prose 0.28–0.56 `[UNVERIFIED]`. Adjacent-token MI excess 0.79%. (See §3.)

### Timm, 2014
- Edit distance: "cc" vs "1" (ee/ch) counted as 2; daiin / aiin / dain / ain at edit distance 0 / 1 / 1 / 2 `[UNVERIFIED]`.

### Timm & Schinner, 2020 and 2024
- Edit-distance networks as in §4; no separate numbers extracted.

### Caruana, Layfield & Abela, 2022 — word-pair relationships (CEUR Vol-3313, paper 8) `[title UNVERIFIED]`
- **Citation:** A. Caruana, C. Layfield & J. Abela, CEUR-WS Vol-3313, paper 8.
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_caruana_word_pairs.pdf`
- **Evidence class:** (a) for the paper; figures `[UNVERIFIED]`.
- **Method:** Skewed word-pair measure against English and Italian baselines.
- **Numeric results:** Stop-word top share: English 0.001%; Italian 0.002%; VMS in the average range `[UNVERIFIED]`. VMS normal-vs-shuffled skewed-pair ratio "slightly more than double" `[UNVERIFIED]`.
- **Conclusion (as stated by authors):** Pair skew differs from natural-language baselines but is smaller than some encipherment controls `[UNVERIFIED]`.
- **Critiques / replications:** None located.
- **Verification:** VERIFIED for the paper's existence and method; numbers `[UNVERIFIED]`.

### Montemurro & Zanette, 2013 — "Keywords and co-occurrence patterns in the Voynich manuscript" (PLOS ONE 8(6):e66344)
- **Citation:** M. A. Montemurro & D. H. Zanette, PLOS ONE 8(6):e66344 (2013), doi:10.1371/journal.pone.0066344.
- **URL / local PDF:** https://doi.org/10.1371/journal.pone.0066344 ; `literature/pdfs/montemurro_zanette2013_voynich_keywords.pdf`
- **Evidence class:** (a).
- **Method:** Information per word and keyword co-occurrence along the text; Latin, Chinese and English comparisons.
- **Numeric results:** Information per word: Latin ≈0.2 bits/word; Chinese ≈0.6 bits/word; VMS slightly above English. VMS bits/word value `[UNVERIFIED]`.
- **Conclusion (as stated by authors):** Related words co-occur along the text (e.g., chol–chor), suggesting genuine linguistic structure.
- **Critiques / replications:** Timm (2016) argues the context-dependence exceeds what a language requires. Rozanova & Temerev (2026): adjacent-token MI excess only 0.79% of token entropy.
- **Verification:** VERIFIED (paper read); bits/word value `[UNVERIFIED]`.

### Amancio, Altmann, Rybski, Oliveira & Costa, 2013 — "Probing the statistical properties of unknown texts: application to the Voynich manuscript" (arXiv 1303.0347)
- **Citation:** D. R. Amancio et al., arXiv:1303.0347, 2013. Journal venue `[UNVERIFIED]` (PLoS ONE 8(7):e67310 suggested in secondary sources; not confirmed).
- **URL / local PDF:** https://arxiv.org/abs/1303.0347 ; `literature/pdfs/arxiv_1303.0347_probing_statistical_properties.pdf`
- **Evidence class:** (a).
- **Method:** Network and statistical metrics compared between VMS and reference texts.
- **Numeric results (Table III, X values for VMS):** L* 1.071; C* 0.999; I 1.433; I* 1.890; B 2.637; k 0.949; γs 0.692; mG 0.796; mF 0.751; mJ 0.798; mD 0.940; mI 0.733; mM 0.801; mA 0.739; mL 0.582.
- **Conclusion (as stated by authors):** Method for probing unknown texts; VMS result reported against reference texts in Table III.
- **Critiques / replications:** None located.
- **Verification:** VERIFIED (Table III read).

---

## 6. Label statistics

### Zandbergen, c. 2025 — labels page
- **Citation:** R. Zandbergen, voynich.nu labels page (c. 2025).
- **URL / local PDF:** https://www.voynich.nu/extra/labels.html
- **Evidence class:** (a) for counts; (b) for reading.
- **Method:** Label words compared with running text; frequency distribution.
- **Numeric results (as on page):** 299 zodiac labels; 297 loose words; 195 plant-part labels. Other category counts `[UNVERIFIED]`.
  - Label words have a flat frequency distribution and a vocabulary distinct from running text.
  - daiin, chedy and chol do not appear as labels.
- **Conclusion (as stated by author):** Labels form a distinct register.
- **Critiques / replications:** MarcoP (voynich.ninja thread-833): about 70% of label words match words in the main corpus `[UNVERIFIED]`. Definitions of "label" differ.
- **Verification:** VERIFIED (page read) for the counts listed.

### Schwartz, 2026 — label-register proposal (bootloops.ai/voynich.pdf)
- **Citation:** Schwartz, 2026. Preprint. Title `[UNVERIFIED]`.
- **URL / local PDF:** https://bootloops.ai/voynich.pdf (not stored locally).
- **Evidence class:** (c).
- **Method (snippets only):** Label-register proposal.
- **Numeric results:** 44% of labels never occur in running text (snippet) `[UNVERIFIED]`.
- **Conclusion (as stated by author, snippets):** Labels form a generated register.
- **Critiques / replications:** None located.
- **Verification:** [UNVERIFIED] (snippets only).

---

## 7. Word length vs. frequency

No quantitative correlation between word length and frequency was found in the sources read.

- Stolfi (2000): token lengths are shifted toward shorter words relative to types (no coefficient).
- Gaskell & Bowern (2022): positive word-length autocorrelation in VMS and gibberish `[UNVERIFIED]`.
- Timm (2014): gallow words are longer (5.74 vs 4.5 Timm units); not a frequency analysis.
- Turenne (2026): length input is uniform {3, 4, 5}; not measured.

**Status:** Not found as a correlation in sources read. No Spearman correlation on the Takahashi transcription was computed in this section.

---

## 8. TTR and MATTR against comparison texts

### Lindemann, 2022 — "Crux of the MATTR: Voynichese Morphological Complexity" (CEUR Vol-3313)
- **Citation:** L. Lindemann, "Crux of the MATTR: Voynichese Morphological Complexity", CEUR-WS Vol-3313 (ICVMS 2022).
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_lindemann_mattr.pdf`
- **Evidence class:** (a) for method; figure values `[UNVERIFIED]`.
- **Method:** Samples of 10,000 words from Wikipedia-derived text in 160 languages (ten families) and historical manuscripts. MATTR window 1000. MCW = top-70 word ranks. VMS: Takahashi transcription via Landini–Stolfi interlinear gloss, running text only.
- **Numeric results:** Figure values `[UNVERIFIED]`. Deleting 45% of running text changes MATTR by 8.4% and MCW by −6.5%.
- **Conclusion (as stated by author):** VMS sits between the Germanic and Romance averages and the Semitic and Slavic averages. Author describes the evidence as "compelling" that VMS encodes meaningful text.
- **Critiques / replications:** Gheuens (2019) uses window 500 and a different placement; ranking depends on the window.
- **Verification:** VERIFIED (paper read) for method and the deletion sensitivity; figures `[UNVERIFIED]`.

### Gheuens, 2019 — MATTR blog (4 May 2019)
- **Citation:** Gheuens, blog post, 4 May 2019. Not peer-reviewed.
- **URL / local PDF:** `[URL UNVERIFIED]`
- **Evidence class:** (c).
- **Method:** MATTR window 500, following Kettunen (2014; not read `[UNVERIFIED]`).
- **Numeric results:** Graph only → `[UNVERIFIED]`.
- **Conclusion (as stated by author):** VMS sits between Latin and Middle Dutch.
- **Critiques / replications:** Lindemann (2022) uses window 1000 and a different placement.
- **Verification:** text claim VERIFIED; graph values `[UNVERIFIED]`.

### Derived unnormalised TTR (computed here from published counts; not source values)
| Text | Types | Tokens | Types/tokens | Count source |
|---|---|---|---|---|
| Reddy & Knight VMS | 8,114 | 37,919 | 0.214 | Reddy & Knight 2011 |
| Zattera VMS | 8,343 | 38,469 | 0.217 | Zattera 2022 |
| Rozanova & Temerev VMS | 7,022 | 32,747 | 0.214 | Rozanova & Temerev 2026 |

Unnormalised TTR depends on length; use MATTR (Lindemann 2022) for comparison.

---

## 9. Word-level papers, 2010–2026

### Reddy & Knight, 2011 — LaTeCH 2011 (ACL W11-1511)
- **Citation:** S. Reddy & K. Knight, Proceedings of LaTeCH 2011, ACL W11-1511.
- **URL / local PDF:** https://aclanthology.org/W11-1511/ ; `literature/pdfs/reddy_knight_2011_what_we_know.pdf`
- **Evidence class:** (a).
- **Method:** 225 pages; 8,114 types; 37,919 tokens. Unigram entropy; unigram vs bigram predictability. Comparison: English, Arabic, Chinese, Hungarian.
- **Numeric results:** Unigram entropy (bits): VMS B 9.666; English 10.07; Arabic 9.645; Chinese 10.31. Predictability as in the summary table.
- **Conclusion (as stated by authors):** VMS word-level predictability differs from English, Arabic and Chinese.
- **Critiques / replications:** Bowern & Lindemann (2021) cite these results.
- **Verification:** VERIFIED (paper read).

### Parisel, 2026a — layered positional and directional constraints (arXiv 2604.19762 v2) `[title UNVERIFIED]`
- **Citation:** C. Parisel, arXiv:2604.19762v2, 2026. Preprint.
- **URL / local PDF:** https://arxiv.org/abs/2604.19762 ; `literature/pdfs/arxiv2604.19762_layered_positional_directional_constraints.pdf`
- **Evidence class:** (c).
- **Method:** Word-boundary grapheme distributions; positional constraints; cross-boundary MI; comparison with the Naibbe cipher.
- **Numeric results:** 37,016 words; E→S rate 80.6%; cross-boundary MI A 0.586, B 0.498; Naibbe scores 1 of 4 criteria.
- **Conclusion (as stated by author):** Constraints are layered and directional; hard to produce with simple cipher-like mechanisms.
- **Critiques / replications:** Greshko (2025) disputes; see §9 below.
- **Verification:** VERIFIED (source read) for counts and MI; per-Currier rates `[UNVERIFIED]`.

### Parisel, 2026b — Currier A/B quantitative distinction (arXiv 2604.25979 v2) `[title UNVERIFIED]`
- **Citation:** C. Parisel, arXiv:2604.25979v2, 2026. Preprint.
- **URL / local PDF:** https://arxiv.org/abs/2604.25979 (not stored locally).
- **Evidence class:** (c).
- **Method:** Beta-Binomial mixture on character-pair substitution ratios; held-out evaluation. Number of ratios (eleven) `[UNVERIFIED]`.
- **Numeric results:** Held-out accuracy 89.2%; A/B label explains 29% of variance; template identity 92%.
- **Conclusion (as stated by author):** The Currier A/B split is detectable quantitatively.
- **Critiques / replications:** None located.
- **Verification:** VERIFIED (source read in part).

### Greshko, 2025 — Naibbe cipher (Cryptologia; doi:10.1080/01611194.2025.2566408)
- **Citation:** Greshko, Cryptologia (2025), doi:10.1080/01611194.2025.2566408.
- **URL / local PDF:** https://doi.org/10.1080/01611194.2025.2566408 (HTTP 403); supplementary `literature/pdfs/greshko2025_naibbe_supplementary_1-4.pdf` (not read in this slice).
- **Evidence class:** (c) for the claim that Naibbe reproduces VMS statistics.
- **Method (as reported by Rozanova & Temerev and Parisel):** Naibbe reproduces VMS B token and conditional entropy; word length quasi-binomial.
- **Numeric results (as reported by others):** h2 2.71; hapax 41–42%. Parisel: 1 of 4 criteria. Timm: about 45% of VMS B word types `[UNVERIFIED]`.
- **Conclusion (as reported):** Greshko concedes the cipher is "almost certainly not the way that the manuscript was constructed" `[UNVERIFIED]`.
- **Critiques / replications:** Parisel 2026a; Timm; Rozanova & Temerev 2026.
- **Verification:** [UNVERIFIED] (article not read).

---

## Gaps and unverified items

- Landini 2001: full text not read; numbers and title `[UNVERIFIED]`.
- Ponnaluri 2024: publisher HTTP 403; numbers `[UNVERIFIED]`.
- Greshko 2025: publisher HTTP 403; figures as reported `[UNVERIFIED]`.
- Matlach et al. 2022: Table 4 values, title wording and DOI `[UNVERIFIED]`.
- Schwartz 2026: snippets only `[UNVERIFIED]`.
- Stolfi 1997 "Generalized Chinese theory": HTTP 404 `[UNVERIFIED]`.
- Stolfi 2000 and 2002 web-note titles and URLs `[UNVERIFIED]`.
- CEUR figure values (Gaskell & Bowern; Bowern & Gaskell; Caruana et al.) and paper titles: `[UNVERIFIED]`.
- Gheuens (2019) graph values and Lindemann (2022) figure values: `[UNVERIFIED]`.
- Montemurro & Zanette (2013) VMS bits/word: `[UNVERIFIED]`.
- Timm & Schinner (2024) 4.8% and 2.79% figures: `[UNVERIFIED]`.
- Timm (2016) matrix percentages and Quran comparison value: `[UNVERIFIED]`.
- Word length vs frequency coefficient: not found (§7).
- Zipf exponent for the VMS: no measured slope in sources read. Note: β = 1 + 1/α (arXiv 1509.04486) relates the two exponents if one is later reported.
- Sproat (2014), Tanaka-Ishii & Aihara (2015), Kettunen (2014): cited through secondary sources; not read `[UNVERIFIED]`.
- Amancio et al. (2013) journal venue: `[UNVERIFIED]`.
- Blog-level claims (voynichattacks 11 Aug 2024; voynich.ninja thread-4944: deleting back-to-back repeats removes 88% of 51,503 words, about 43% of vocabulary): not peer-reviewed; `[UNVERIFIED]`.


---

# Part 5: International Conference on the Voynich Manuscript 2022 (VOY2022), CEUR-WS Vol-3313

**Source:** CEUR-WS.org Vol-3313, <https://ceur-ws.org/Vol-3313/>. ISSN 1613-0073, URN urn:nbn:de:0074-3313-0, CC BY 4.0.
**Conference:** VOY2022, virtual, Qrendi, Malta. Nov 30 – Dec 1, 2022, University of Malta, Faculty of ICT. Editors: Colin Layfield, John Abela. Submitted 2022-12-16; published 2023-01-06. Preface: 32 submissions, 16 accepted.
**Count:** 16 papers (paper1–paper16). Two keynotes are listed separately and are not counted.

Evidence classes: (a) peer-reviewed or established measurement; (b) widely accepted expert inference; (c) contested or speculative. All 16 papers are peer-reviewed conference papers. The class below refers to the paper's main claim or measurement, not to publication status.

## 1. Compact index (all 16 papers)

| # | Authors | Title (short) | Field | Class | PDF |
|---|---|---|---|---|---|
| 1 | Boxer | Fingerprinting Gibberish: Voynich vs Sloane MS 3188 | Statistics | (b) | saved |
| 2 | Gheuens & Rapaport | Above and Beyond Voynich Canopies: Tents as a Recurring Motif | Art history | (c) | listed |
| 3 | Brewer | "…suppress this chapter…": emotions of encipherment in late-medieval gynaecology | Codicology / history of sexuality | (c) | listed |
| 4 | Gaskell & Bowern | Gibberish after all? Voynichese is statistically similar to human-produced meaningless text | Statistics / hoax test | (a) measurements; (c) inference | saved |
| 5 | Farrugia, Layfield & van der Plas | Demystifying the scribes behind the Voynich Manuscript using computational linguistic techniques | ML / palaeography | (b) | saved |
| 6 | Bowern & Gaskell | Enciphered after all? Word-level text metrics are compatible with some types of encipherment | Statistics / cipher test | (b)/(c) | saved |
| 7 | Hermes | Polygraphia III: the cipher that pretends to be an artificial language | Cipher simulation | (c) | saved |
| 8 | Caruana, Layfield & Abela | An Analysis of the Relationship between Words within the Voynich Manuscript | Statistics (word pairs) | (c) | saved |
| 9 | Lindemann | Crux of the MATTR: Voynichese Morphological Complexity | Statistics (MATTR) | (c) | saved |
| 10 | Zattera | A New Transliteration Alphabet Brings New Evidence of Word Structure and Multiple "Languages" | ML / grammar | (c) | saved |
| 11 | Painter & Bowern | Examining the history of Voynich glyphs using phylogenetic methods | Quantitative palaeography | (a) | saved |
| 12 | Feaster | Rightward and Downward Grapheme Distributions in the Voynich Manuscript | Positional statistics | (a) measurements; (c) interpretation | saved |
| 13 | Stafford | Seven Habits of Highly Eccentric Paragraphs | Positional statistics (gallows) | (a) | saved |
| 14 | Katz | From Voynich to the Beinecke: The Trail of Ownership | Provenance (documents) | (a) | listed |
| 15 | Dunin & Schmeh | The Voynich Manuscript Compared with Other Encrypted Books | Comparative survey | (b) | listed |
| 16 | Guzy | Book Transactions of Emperor Rudolf II, 1576–1612: Earliest Ownership of the Voynich Manuscript | Provenance (archives) | (c) | listed |

Keynotes (not counted; CEUR index lists them separately):
- **K1. René Zandbergen**, "Transliteration of the Voynich MS text", 17 pp. Abstract read; the full text was not analysed in this slice. [Abstract VERIFIED; body not read]
- **K2. Lisa Fagin Davis**, "Voynich Paleography", 11 pp. Abstract read: applies Latin palaeography principles to identify individual scribes. [Abstract VERIFIED; body not read]

## 2. Compact entries (all 16 papers)

**Paper 1 — Boxer, "Fingerprinting Gibberish: A Quantitative Comparison of the Voynich and Sloane MS 3188"** (9 pp.) — <https://ceur-ws.org/Vol-3313/paper1.pdf>. Class (b). VMS hapax fraction resembles natural language, not Enochian (86% hapax in Enochian). Numbers in §3.1. VERIFIED.

**Paper 2 — Gheuens & Rapaport, "Above and Beyond Voynich Canopies: Tents as a Recurring Motif in Beinecke MS 408"** — <https://ceur-ws.org/Vol-3313/paper2.pdf>. Class (c). Canopy structures (f76v; Rosettes foldout) are argued to reference 15th-century parasol-roofed tents, with the Wenceslas Bible as a comparison. No numbers. VERIFIED (abstract and introduction only).

**Paper 3 — Brewer, "'I beg your grace that you suppress this chapter or else allow it to be written in secret letters': The emotions of encipherment in late-medieval gynaecology"** — <https://ceur-ws.org/Vol-3313/paper3.pdf>. Class (c). Argues the illustrations (naked women; objects at genitalia, e.g. 80r) fit a German "women's secrets" context of self-censorship and encipherment, e.g. Johannes Hartlieb (c. 1410–1468). Provenance clues cited: crown on 72v, swallowtail merlons, German marginalia (4r, 29r). No numbers. VERIFIED (abstract and opening only).

**Paper 4 — Gaskell & Bowern, "Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text"** (9 pp.) — <https://ceur-ws.org/Vol-3313/paper4.pdf>. Class (a) measurements; (c) hoax inference. 42 metrics, 200-word excerpts. VMS resembles meaningful text on 38/42 metrics and gibberish on 41/42. Numbers in §3.2. VERIFIED.

**Paper 5 — Farrugia, Layfield & van der Plas, "Demystifying the scribes behind the Voynich Manuscript using Computational Linguistic Techniques"** (9 pp.) — <https://ceur-ws.org/Vol-3313/paper5.pdf>. Class (b). Tests Davis's five-scribe split with character n-gram classifiers; best trigram accuracy SVM 90.3%. Numbers in §3.3. VERIFIED.

**Paper 6 — Bowern & Gaskell, "Enciphered after all? Word-level text metrics are compatible with some types of encipherment"** (8 pp.) — <https://ceur-ws.org/Vol-3313/paper6.pdf>. Class (b)/(c). 22 text manipulations on Latin, constructed languages and gibberish, scored against Voynichese on 42 metrics. Numbers in §3.4. VERIFIED.

**Paper 7 — Hermes, "Polygraphia III: The cipher that pretends to be an artificial language"** (9 pp., Univ. Cologne) — <https://ceur-ws.org/Vol-3313/paper7.pdf>. Class (c). Trithemius P.III with restricted columns produces text whose h1−h2 and minimal-pair statistics approach VMS. Numbers in §3.5. VERIFIED.

**Paper 8 — Caruana, Layfield & Abela, "An Analysis of the Relationship between Words within the Voynich Manuscript"** (9 pp.) — <https://ceur-ws.org/Vol-3313/paper8.pdf>. Class (c). Skewed word-pair analysis (T=5, window 3) on VMS and natural-language corpora. The text states VMS normal-to-shuffled ratio is "only slightly more than double". Figure values not extracted. Numbers in §3.6. VERIFIED (text); figure numbers [UNVERIFIED].

**Paper 9 — Lindemann, "Crux of the MATTR: Voynichese Morphological Complexity"** (9 pp., GWU) — <https://ceur-ws.org/Vol-3313/paper9.pdf>. Class (c). MATTR and most-common-word ranks against 160 Wikipedia languages in 10 families. Numbers in §3.7. VERIFIED.

**Paper 10 — Zattera, "A New Transliteration Alphabet Brings New Evidence of Word Structure and Multiple 'Languages' in the Voynich Manuscript"** (9 pp., independent) — <https://ceur-ws.org/Vol-3313/paper10.pdf>. Class (c). New transliteration alphabet with ML-based grammar: Regular 86.6% of tokens, Separable 10.4%, Unstructured 3.0%. Numbers in §3.8. VERIFIED.

**Paper 11 — Painter & Bowern, "Examining the history of Voynich glyphs using phylogenetic methods"** (9 pp., Yale) — <https://ceur-ws.org/Vol-3313/paper11.pdf>. Class (a). NeighborNet on 52 manuscripts (c. 700–1500) and 110 paleographic characters. Voynich does not cluster with any single tradition. Numbers in §3.9. VERIFIED.

**Paper 12 — Feaster, "Rightward and Downward Grapheme Distributions in the Voynich Manuscript"** (9 pp., Griffonage.com) — <https://ceur-ws.org/Vol-3313/paper12.pdf>. Class (a) for positional statistics; (c) for interpretation. Mean relative rightwardness per glyph/bigram, ZL v1.7, paragraphs only. Numbers in §3.10. VERIFIED.

**Paper 13 — Stafford, "Seven Habits of Highly Eccentric Paragraphs"** (9 pp.) — <https://ceur-ws.org/Vol-3313/paper13.pdf>. Class (a) measurements. Gallows (p, t, k, f) positions by Davis scribes 1–3. Seven "habits"; no single mechanism explains all of them. Numbers in §3.11. VERIFIED.

**Paper 14 — Katz, "From Voynich to the Beinecke, The Trail of Ownership"** (Clark Hill PLC) — <https://ceur-ws.org/Vol-3313/paper14.pdf>. Class (a) for document-based provenance. Wilfrid Voynich's will (60% Ethel, 40% Anne Nill); 1961 sale to H.P. Kraus for $24,500; Kraus donation to Beinecke 1969. Contradicts earlier ownership accounts by Prinke & Zandbergen (2017), D'Imperio (1978), Kennedy & Churchill (2006), and Hunt (2016). No statistical content. VERIFIED (abstract and intro; key figures are from the abstract).

**Paper 15 — Dunin & Schmeh, "The Voynich Manuscript Compared with Other Encrypted Books"** (9 pp.) — <https://ceur-ws.org/Vol-3313/paper15.pdf>. Class (b). Comparison of 118 encrypted books; concludes the VMS is most likely a knowledge book or hoax. Numbers in §3.12. Comparative/categorical, not statistical. PDF listed, not saved. VERIFIED.

**Paper 16 — Guzy, "Book Transactions of Emperor Rudolf II, 1576–1612: New Findings on the Earliest Ownership of the Voynich Manuscript"** (English abstract) — <https://ceur-ws.org/Vol-3313/paper16.pdf>. Class (c). From ~6,900 journal entries, 126 book transactions (1576–1612) were identified. A 1599 purchase of alchemical manuscripts for 600 florin from Carl Widemann is proposed as a possible route for the VMS. Not statistical; the claim rests on a plausibility argument. VERIFIED (abstract and intro only).

## 3. Statistical and linguistic papers in detail

Papers 1, 4–13, and 15 are detailed below. Paper 15 is included for its counts. Papers 2, 3, 14, and 16 have no statistics and are covered in §2.

### 3.1 Boxer, 2022 — Fingerprinting Gibberish: A Quantitative Comparison of the Voynich and Sloane MS 3188
- **Citation:** Alexander Boxer, "Fingerprinting Gibberish: A Quantitative Comparison of the Voynich and Sloane MS 3188", in: Layfield & Abela (eds.), Proc. VOY2022, CEUR-WS Vol-3313, paper 1, 9 pp. (2023). <https://ceur-ws.org/Vol-3313/paper1.pdf>
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_boxer_fingerprinting_gibberish.pdf`
- **Evidence class:** (b)
- **Method:** Voynich transcription with 197 block-text pages used (36 omitted); 33,669 word-like tokens; 147,485 characters. Comparison text: Enochian passages transcribed by Dee & Kelley, Sloane MS 3188 (Whitby 1988 transcription): 4,079 words, 19,087 letters. Metrics: hapax fraction, epizeuxis (immediate repetition), top-token frequencies.
- **Numeric results:** Enochian: 2,716 unique tokens; 86% hapax; epizeuxis 0.15% of token pairs. VMS: epizeuxis "nearly 1%" of token pairs; 10 epizeuxis triples. Top VMS tokens: "8,a,m" 794 (2.36%); "cc,c,8,9" 487 (1.45%); "o,x" 485 (1.44%).
- **Conclusion (as stated by authors):** The VMS hapax and repetition profile resembles natural language rather than Enochian, so the two are statistically distinguishable.
- **Critiques / replications:** None checked within this slice. Paper 4 (§3.2) tests a related gibberish-vs-language question with a different method.
- **Verification:** VERIFIED.

### 3.2 Gaskell & Bowern, 2022 — Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text
- **Citation:** Daniel E. Gaskell & Claire L. Bowern, "Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text", Proc. VOY2022, CEUR-WS Vol-3313, paper 4, 9 pp. (2023). <https://ceur-ws.org/Vol-3313/paper4.pdf>
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_gaskell_bowern_gibberish.pdf`
- **Evidence class:** (a) measurements; (c) hoax inference
- **Method:** 42 volunteers (39 Yale students, 3 public, 3 authors) wrote meaningless text. Meaningful comparison corpus: 75 texts, 5.6M words. 42 metrics on 200-word excerpts, averaged over 100 iterations. Welch bootstrapped t-tests (α=0.05). KDE overlap: ≥5% = plausible, ≥50% = probable. Random forest classifier on VMS samples.
- **Numeric results:** Human gibberish matches meaningful text on all variables (36 probable, 6 plausible). VMS resembles meaningful text on 38/42 metrics and gibberish on 41/42. Random forest puts all 5 VMS samples nearer the gibberish class (score <0.5), with low confidence.
- **Conclusion (as stated by authors):** Voynichese is statistically similar to human-produced meaningless text, so the statistics do not separate it from gibberish. The authors read this as consistent with a hoax or automatic writing (glyptolalia).
- **Critiques / replications:** Paper 6 (§3.4) follows up on this and adds a caveat about circularity. Paper 6 footnote 3 acknowledges the circularity risk.
- **Verification:** VERIFIED.

### 3.3 Farrugia, Layfield & van der Plas, 2022 — Demystifying the scribes behind the Voynich Manuscript using computational linguistic techniques
- **Citation:** Kevin Farrugia, Colin Layfield, Lonneke van der Plas, Proc. VOY2022, CEUR-WS Vol-3313, paper 5, 9 pp. (2023). <https://ceur-ws.org/Vol-3313/paper5.pdf>
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_farrugia_scribes_ml.pdf`
- **Evidence class:** (b)
- **Method:** Tests Davis's five-scribe split (Davis, Manuscript Studies 5(1):164–180, 2020; cited as 2021 in Stafford's bibliography). Uses Zandbergen v1r transcription. Scribes 4 and 5 dropped; balanced to 31 pages per scribe (scribes 1–3). Character bigram and trigram features; classifiers: DNN, multinomial NB (MNB), SVM, decision tree (DT).
- **Numeric results:** Trigram accuracy: DNN 83.9%, MNB 88.2%, SVM 90.3%, DT 73.1%. Bigram accuracy: DNN 67.7%, MNB 84.9%, SVM 84.9%, DT 65.6%. Pages misclassified by all four models: 7 (trigrams), 6 (bigrams).
- **Conclusion (as stated by authors):** The page-level character sequences carry enough scribal signal to distinguish the three remaining hands, which supports the palaeographic split.
- **Critiques / replications:** Restricted to three scribes; scribes 4 and 5 were excluded. Compare with Davis 2020 (palaeography) and Painter & Bowern (paper 11).
- **Verification:** VERIFIED.

### 3.4 Bowern & Gaskell, 2022 — Enciphered after all? Word-level text metrics are compatible with some types of encipherment
- **Citation:** Claire L. Bowern & Daniel E. Gaskell, "Enciphered after all? Word-level text metrics are compatible with some types of encipherment", Proc. VOY2022, CEUR-WS Vol-3313, paper 6, 8 pp. (2023). <https://ceur-ws.org/Vol-3313/paper6.pdf>
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_bowern_gaskell_enciphered.pdf`
- **Evidence class:** (b)/(c)
- **Method:** 22 text manipulations of Latin, constructed languages and gibberish (including encipherments). 42 word-level metrics. Euclidean distance on z-scores; 893 pairwise comparisons. Bigraph encoding applied to Latin.
- **Numeric results:** Currier B matches the enciphered controls more closely than Currier A. Bigraph encoding lowers Latin character entropy to Voynichese levels. Exact per-manipulation distances are in the paper's tables and were not transcribed here.
- **Conclusion (as stated by authors):** Word-level metrics that Schinner (2007) and Rugg & Taylor (2016) used to argue against natural language are compatible with some encipherment types. Voynichese is therefore not ruled out as enciphered natural language.
- **Critiques / replications:** Paper footnote 3 acknowledges circularity risk: the manipulations were chosen to resemble the VMS. Responds to Schinner 2007 (Cryptologia 31:95–107) and Rugg & Taylor 2016 (Cryptologia 41.3); both are cited in the paper but not read here.
- **Verification:** VERIFIED (paper); Schinner and Rugg & Taylor [UNVERIFIED] (not read here).

### 3.5 Hermes, 2022 — Polygraphia III: The cipher that pretends to be an artificial language
- **Citation:** Jürgen Hermes, "Polygraphia III: The cipher that pretends to be an artificial language", Proc. VOY2022, CEUR-WS Vol-3313, paper 7, 9 pp. (2023). Univ. Cologne. <https://ceur-ws.org/Vol-3313/paper7.pdf>. Code: github.com/hermesj/R_Voynich_Stats
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_hermes_polygraphia3.pdf`
- **Evidence class:** (c)
- **Method:** Trithemius Polygraphia III (P.III) applied with restricted columns as a random procedure. Compared with Dee, Dante, Paracelsus, VMS sections A and B, and P.III full and small. Entropy measures on words and glyph tokens; minimal-pair counts.
- **Numeric results (Table 3; h_words; h0; h1; h2; h1−h2):**
  - Dee: 9.27; 5.36; 4.10; 3.29; 0.81
  - Dante: 9.66; 4.59; 3.93; 3.11; 0.82
  - Paracelsus: 8.93; 4.95; 4.04; 3.14; 0.90
  - VMS A: 9.88; 4.46; 3.85; 2.17; 1.68
  - VMS B: 9.89; 4.46; 3.88; 2.01; 1.87
  - P.III big: 10.74; 4.52; 4.00; 2.90; 1.10
  - P.III small: 6.52; 4.00; 3.57; 1.90; 1.67
  - (Table 4, minimal pairs per text) VMS A 35.32; VMS B 30.25; Dee 5.53; Dante 2.61; Paracelsus 6.40. P.III small 222.23 (far above VMS).
- **Conclusion (as stated by authors):** A historical random cipher procedure (P.III) can mimic the VMS statistical profile. This supports the view that the VMS could be a cipher-generated text.
- **Critiques / replications:** The author notes that P.III small matches the h1−h2 values but not the minimal-pair counts (222.23 vs 30–35). Timm's generating algorithm (arXiv:1407.6639, 2014) is related, but not compared in this slice.
- **Verification:** VERIFIED.

### 3.6 Caruana, Layfield & Abela, 2022 — An Analysis of the Relationship between Words within the Voynich Manuscript
- **Citation:** Andrew Caruana, Colin Layfield & John Abela, "An Analysis of the Relationship between Words within the Voynich Manuscript", Proc. VOY2022, CEUR-WS Vol-3313, paper 8, 9 pp. (2023). Univ. of Malta. <https://ceur-ws.org/Vol-3313/paper8.pdf>
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_caruana_word_pairs.pdf`
- **Evidence class:** (c)
- **Method:** Skewed word-pair analysis with T=5 and window 3, comparing normal and shuffled orderings. Corpora: King James Bible, Dante, Shakespeare (NLTK), and VMS (ZL v1r via the `voynich` Python library). The text names Old English and Old Italian as the two comparison languages.
- **Numeric results:** Exact values appear only in figures, which were not extracted. The text states the VMS normal-to-shuffled skewed-pair ratio is "only slightly more than double".
- **Conclusion (as stated by authors):** The VMS shows some word-pair structure, but it is weaker than in the natural-language comparison texts.
- **Critiques / replications:** None checked.
- **Verification:** Text VERIFIED; figure values [UNVERIFIED].

### 3.7 Lindemann, 2022 — Crux of the MATTR: Voynichese Morphological Complexity
- **Citation:** Luke Lindemann, "Crux of the MATTR: Voynichese Morphological Complexity", Proc. VOY2022, CEUR-WS Vol-3313, paper 9, 9 pp. (2023). George Washington University. <https://ceur-ws.org/Vol-3313/paper9.pdf>
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_lindemann_mattr.pdf`
- **Evidence class:** (c) for the claim that the VMS encodes meaningful text; the measurement is (a).
- **Method:** Wikipedia corpora from Lindemann & Bowern arXiv:2010.14697: 160 languages in 10 families; 100 samples of 10,000 words per family. Metrics: MATTR (moving-average type–token ratio, window 1000) and most-common-word (MCW) rank profiles (top 70 ranks).
- **Numeric results:** For each historical text, the correct family ranks in the top three. About one third of families are excluded. Full VMS top-ranked families: Iranian, Germanic, Indic, Romance (ordering as reported).
- **Conclusion (as stated by authors):** Quote as reported: "compelling evidence that Voynich does … encode meaningful text". This is the author's wording and is stronger than the measurements alone support.
- **Critiques / replications:** The word-level family ranking is sensitive to corpus choice and the MATTR window. Not checked against other corpora in this slice.
- **Verification:** VERIFIED.

### 3.8 Zattera, 2022 — A New Transliteration Alphabet Brings New Evidence of Word Structure and Multiple "Languages" in the Voynich Manuscript
- **Citation:** Massimiliano Zattera, "A New Transliteration Alphabet Brings New Evidence of Word Structure and Multiple 'Languages' in the Voynich Manuscript", Proc. VOY2022, CEUR-WS Vol-3313, paper 10, 9 pp. (2023). Independent researcher. <https://ceur-ws.org/Vol-3313/paper10.pdf>
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_zattera_slot_alphabet.pdf`
- **Evidence class:** (c)
- **Method:** New transliteration alphabet learned with ML techniques. Corpus: 31,317 tokens, 5,105 types. Token classes: Regular, Separable, Unstructured. Slot-machine grammar fitted to tokens. Page-section classifier.
- **Numeric results:** Regular 86.6% of tokens / 51.3% of types; Separable 10.4% / 37.1%; Unstructured 3.0% / 11.7%. Grammar covers ~96.5% of tokens (~1.4×10^20 possible word types). Slot machine: precision 0.358, recall 0.216, F1 0.270 (1,113 types). Section classifier accuracy 92% on pages.
- **Conclusion (as stated by authors):** Word structure is rule-governed, and the text may comprise multiple "languages" or registers.
- **Critiques / replications:** The F1 values are low, and the 96.5% token coverage is a generative claim, not a test of meaning. Not checked against other transliterations in this slice.
- **Verification:** VERIFIED.

### 3.9 Painter & Bowern, 2022 — Examining the history of Voynich glyphs using phylogenetic methods
- **Citation:** Katie Painter & Claire Bowern, "Examining the history of Voynich glyphs using phylogenetic methods", Proc. VOY2022, CEUR-WS Vol-3313, paper 11, 9 pp. (2023). Yale University. <https://ceur-ws.org/Vol-3313/paper11.pdf>
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_painter_bowern_phylogenetic_glyphs.pdf`
- **Evidence class:** (a)
- **Method:** NeighborNet network over 52 Latin manuscripts (c. 700–1500, Yale Beinecke and Cushing collections). 110 paleographic characters; 10 Latin-like glyphs. The VMS is coded by Davis's five hands. Robustness: bootstrapped neighbour-joining tree and subsampling (footnote 2); results unchanged.
- **Numeric results:** VMS hands cluster nearest to Uncial, which the authors call an artifact of the clustering. The VMS has fewer serifs than all other scripts, and fewer ligatures except Uncial. Closest to Beneventan in shape.
- **Conclusion (as stated by authors):** The VMS does not cluster clearly in any single Latin script tradition.
- **Critiques / replications:** The authors state the Uncial clustering is an artifact. The method has no statistical test beyond NeighborNet and the robustness checks.
- **Verification:** VERIFIED.

### 3.10 Feaster, 2022 — Rightward and Downward Grapheme Distributions in the Voynich Manuscript
- **Citation:** Patrick Feaster, "Rightward and Downward Grapheme Distributions in the Voynich Manuscript", Proc. VOY2022, CEUR-WS Vol-3313, paper 12, 9 pp. (2023). Griffonage.com. <https://ceur-ws.org/Vol-3313/paper12.pdf>. Earlier version: Feaster 2021, griffonagedotcom.wordpress.com (cited in Stafford).
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_feaster_grapheme_distributions.pdf`
- **Evidence class:** (a) for positional statistics; (c) for interpretation
- **Method:** ZL v1.7 transliteration, paragraphs only. Measures "rightwardness" (position within a line, 0 = left, 1 = right) and "downwardness" (position within a paragraph). Pairs of tokens with ≥60 occurrences.
- **Numeric results:**
  - [Sh] mean rightwardness 0.434 (2,456 tokens) vs [ch] 0.514 (4,050); mid-line 0.433 vs 0.481. 21 pairs ≥60 tokens, all conform; 19 of 21 mid-line.
  - [qo] 0.468 (4,461) vs [o] 0.534 (5,161); 23 pairs, 19 mid-line.
  - [k] 0.488 (7,177) vs [t] 0.523 (4,423); mid-line 0.490 vs 0.541; 16/22 all, 20/22 mid-line.
  - Aeneid comparison: [es] 0.399 vs [ibus] 0.708.
- **Conclusion (as stated by authors):** Glyph and word distributions show systematic positional bias within lines and paragraphs. This is a property of the text and/or scribal writing practice.
- **Critiques / replications:** Discusses Timm & Schinner (Cryptologia 44.1, 2020) and a self-citation hypothesis. Not checked against the source.
- **Verification:** VERIFIED.

### 3.11 Stafford, 2022 — Seven Habits of Highly Eccentric Paragraphs
- **Citation:** Tavi Stafford, "Seven Habits of Highly Eccentric Paragraphs", Proc. VOY2022, CEUR-WS Vol-3313, paper 13, 9 pp. (2023). <https://ceur-ws.org/Vol-3313/paper13.pdf>
- **URL / local PDF:** `literature/pdfs/ceur_vol3313_stafford_gallows_paragraphs.pdf`
- **Evidence class:** (a) measurements
- **Method:** Gallows glyphs (p, f, k, t) by Davis scribes 1–3, on ZL transcription. Positions: paragraph start (PS), top row (TR), rest of paragraph/line-start (Rest-LS). Paragraph breaks filtered out. Small samples; counts given in each table.
- **Numeric results:**
  - Paragraph-initial share of gallows: S1 p 34.9% (37/106), t 26.4%; S2 p 53.9% (62/115), t 23.5%; S3 p 52.1% (138/265), t 23.8%.
  - Top-row shares: p 58.4%, f 68.4%, k 15.7%, t 20.3%.
  - Habit 4: p word-initial at PS 96.2% (254/264); mid-word in top row 86.5% (550/636).
  - Habit 5 (Fig. 10): p+PS pairs: po 37.8% and pc 37.4%; together 75% of p pairs at PS. pc is 55.8% of top-row p pairs; po falls to 7.0%. Sample sizes listed per cell.
  - Habit 6 (Fig. 11): op ~two thirds of top-row p pairs, falling below half in Rest-LS; cp rises from 15% (TR) to over 38% (Rest-LS).
  - Habit 7 (Fig. 12–13): Scribe 1's gallows-pair preference differs from scribes 2 and 3. Across all scribes, gallows + o pairs are frequent at paragraph start and less frequent in the top row; pc is more common in the top row and cph outside it. Small samples: the author says "cannot draw significant conclusions with certainty".
- **Conclusion (as stated by authors):** No single mechanism explains all seven habits. Combinations of formatting, cosmetic, cipher, or stylistic mechanisms are needed. Scribe-level differences are the clearest clue.
- **Critiques / replications:** Sample sizes are small in many cells, which the author acknowledges. Cites Smith & Ponzi 2019 (Cryptologia 43.6), Davis 2021 (Manuscript Studies 5(1), art. 6), and Timm & Schinner 2020 (Cryptologia 44.1).
- **Verification:** VERIFIED.

### 3.12 Dunin & Schmeh, 2022 — The Voynich Manuscript Compared with Other Encrypted Books
- **Citation:** Elonka Dunin & Klaus Schmeh, "The Voynich Manuscript Compared with Other Encrypted Books", Proc. VOY2022, CEUR-WS Vol-3313, paper 15, 9 pp. (2023). <https://ceur-ws.org/Vol-3313/paper15.pdf>
- **URL / local PDF:** Listed, not saved (comparative/categorical, not statistical).
- **Evidence class:** (b)
- **Method:** Survey of 118 encrypted books in the authors' virtual collection (117 used for handwriting and cipher-method classifications). Categories by purpose and by creation time, handwriting or print, broken or unbroken, cipher method, number of authors, disguise.
- **Numeric results:**
  - Categories: 40 diaries; 23 secret-society treatises; 11 knowledge books; 8 puzzles; 7 hoaxes (4 modern); 8 art; others.
  - Creation dates (Table 1): 15th c. 6; 16th c. 5; 17th c. 7; 18th c. 11; 19th c. 27; 20th c. 36; 21st c. 19; unknown 6.
  - Handwritten: 78 of 117.
  - Alphabet: 32 standard, 81 secret, 4 unknown, 1 mixed (sum 118).
  - Unbroken: 15 of 118.
  - Cipher method (Table 2): monoalphabetic substitution 62; abbreviation 17; code 1; algorithm 1; random 2; other 12; unknown 22 (sum 117).
  - Authors: single author for 75 books (8 women; all female-authored works are diaries); author count unknown for 44.
- **Conclusion (as stated by authors):** The authors judge a notebook "very unlikely" and puzzle books "extremely unlikely"; secret-society, religious, and literary categories are poor fits. The paper concludes the VMS "can be narrowed down with some certainty" to a knowledge book or a hoax.
- **Critiques / replications:** The paper treats the "disguised book" hypothesis (illustrations as misdirection) in a separate section and weighs it against the high illustration count. No external critiques checked.
- **Verification:** VERIFIED.

## 4. Non-statistical papers: scope notes

Papers 2, 3, 14, and 16 are art-history, codicology, or provenance studies. They are covered in §2 with abstract-level findings. Their PDFs were not saved, per the slice plan. Paper 14 (Katz) has the most verifiable factual content (ownership and transactions), and its class is (a) because it rests on documents. Paper 16 (Guzy) is a plausibility argument about a 1599 transaction (class c).

## 5. Developments after VOY2022 (2024–2026) — search snippets only [UNVERIFIED]

These items come from one web search. I did not open the sources, so each is [UNVERIFIED]. The Recent2023to2026 slice should confirm them.
- Zhang & Sheng, arXiv:2610.34499 (snippet dated 25 Oct 2026; title "Does the Voynich Manuscript Mean Anything? Calibrated Tests Find Little Trace of Language"). Snippet only; figures not recorded.
- Rozanova & Temerev, arXiv:2608.17096 ("A Glyph Is Not a Letter, a Token Is Not a Word, a Space Is Not a Space"). Snippet only.
- Parisel, arXiv:2509.10573 ("Directionality of the Voynich Script"). Snippet only.
- Parisel, arXiv:2604.19762 ("Evidence of Layered Positional and Directional Constraints…"). Snippet only.
- arXiv:2609.20835 "A Generative Grammar Underlying the Voynich Manuscript, the Pastiche Hypothesis" (LLM-based, speculative).
- Greshko, Cryptologia (Nov 2025): Naibbe cipher reproduces many VMS statistics. Supplementary files already present in `literature/`.
- Kinnison, "The Voynich Manuscript's positional entropy collapse", Cryptologia (online 2026), DOI 10.1080/01611194.2026.2697318. Snippet only.
- Layfield & Davis (2026), LSA on singulions. Source not located.

Items the search surfaced without a usable source (arXiv:2505.02261 "Structured Decoding"; a Preprints.org compression hypothesis; an unnamed 2026 GitHub repository): excluded.

## 6. Cross-paper tensions (for the lead's "Open disagreements" section)

- **Gibberish vs language:** Paper 4 (Gaskell & Bowern) and Paper 1 (Boxer) point in different directions on how gibberish-like the VMS is. Paper 6 reopens the cipher question by showing word-level metrics are compatible with encipherment.
- **Scribal structure:** Paper 5 supports Davis's three-scribe split (90.3% trigram accuracy, SVM), while Paper 11 finds the hands cluster ambiguously (Uncial artifact).
- **Purpose:** Paper 15 concludes "knowledge book or hoax" from comparative categories. Paper 7 shows a historical random cipher (P.III) can match some statistics, supporting the cipher-generation hypothesis, but P.III small's minimal-pair count (222.23) sits far above the VMS (30–35).
- **Language claim:** Paper 9's "compelling evidence" wording is stronger than its measured family ranking supports.

## 7. Verification summary

- VERIFIED (full text read): papers 1, 4, 5, 6, 7, 9, 10, 11, 12, 13, 15.
- VERIFIED (text read; numeric figure values not extracted): paper 8 (figure values [UNVERIFIED]).
- VERIFIED (abstract and intro only): papers 2, 3, 14, 16. Keynote abstracts K1, K2 (bodies not read).
- [UNVERIFIED]: all items in §5; Schinner 2007; Rugg & Taylor 2016; Timm & Schinner 2020 (as cited, not read); Davis 2020/2021 (cited, not read); Prinke & Zandbergen 2017; D'Imperio 1978; Kennedy & Churchill 2006; Hunt 2016; Smith & Ponzi 2019 (cited, not read).

## 8. PDFs saved to `literature/pdfs/`

Saved (11): `ceur_vol3313_boxer_fingerprinting_gibberish.pdf`, `ceur_vol3313_gaskell_bowern_gibberish.pdf`, `ceur_vol3313_farrugia_scribes_ml.pdf`, `ceur_vol3313_bowern_gaskell_enciphered.pdf`, `ceur_vol3313_hermes_polygraphia3.pdf`, `ceur_vol3313_caruana_word_pairs.pdf`, `ceur_vol3313_lindemann_mattr.pdf`, `ceur_vol3313_zattera_slot_alphabet.pdf`, `ceur_vol3313_painter_bowern_phylogenetic_glyphs.pdf`, `ceur_vol3313_feaster_grapheme_distributions.pdf`, `ceur_vol3313_stafford_gallows_paragraphs.pdf`.

Not saved (listed only): papers 2, 3, 14, 15, 16 (non-statistical or comparative). Keynote PDFs not fetched.


---

## Part 6 — Developments 2023–2026 (statistics and linguistics of the Voynich text)

Scope: items first published or first discussed 2023–2026, plus the 2023–2026 critiques of older statistical claims. Dates are YYYY-MM. Evidence key: (a) peer-reviewed or established measurement; (b) widely accepted expert inference; (c) contested/speculative (includes all arXiv/SSRN/blog/forum items). "VERIFIED" = source text read by this worker; "[UNVERIFIED]" = known only from a search snippet, secondary summary, or memory.

**Search log:** web_search on Naibbe/Greshko; Bowern 2024; arXiv 2025 Voynich statistics; LLM/transformer 2025; Voynich Manuscript Day 2025 talks; arXiv 2025 entropy; pastiche/generative grammar; neural LM 2025; VMD 2025 schedule; Schwartz 2026; Timm 2026 Cryptologia; Layfield & Davis LSA 2026; positional entropy 2026; Izumo 2026; "positional entropy collapse" Voynich ΔBPC. Direct reads: arxiv abs/html for 2509.10573, 2604.19762, 2604.25979, 2608.17096, 2610.34499; Naibbe GitHub API README and entropy CSVs; Bowern's Yale page. tandfonline returned HTTP 403 for every Cryptologia DOI tried.

### Dated index

- 2024-09 — Atlantic feature "Decoding the Voynich Manuscript" (press; not a study) [UNVERIFIED]
- 2024 (date unclear) — "The Voynich Manuscript was written in a single, natural language," Cryptologia, DOI 10.1080/01611194.2024.2414128 (print vol. 49 no. 6, 2025) [UNVERIFIED]
- 2024 (date unclear) — WordLift embedding blog post (Italian embedding nearest neighbours) [UNVERIFIED]
- 2025-02 — Bowern quoted in Yale News (ling.yale.edu/posts/2025-02-28-claire-bowern-quoted-in-yale-news-focal-point) [UNVERIFIED]
- 2025-03 — "GPT-0" blog, oklo.org/2025/03/02/the-voynich-manuscript/ (~150K-parameter transformer on a 228K-character text) [UNVERIFIED]
- 2025-04 — arXiv:2505.02261 "Voynich Manuscript Structured Decoding Pre-Print" (cs.SC; Fibonacci/golden-ratio/plant-cipher claims) [UNVERIFIED]
- 2025-08 — Voynich Manuscript Day 2025 announced; held Sunday, 12:00–17:00 CEST, Zoom. Forum threads 4603, 4827 (schedule), 4852 (recording); YouTube ByARtG-GUPo
- 2025-09 — Parisel, arXiv:2509.10573 "Directionality of the Voynich Script" (published 2025-09-11; v4 24 Sep 2025) — VERIFIED
- 2025-09 — Zenodo "EVA–Romance" lexicon, zenodo.org/records/17070155 (reduced-entropy claim) [UNVERIFIED]
- 2025-09 — preprints.org/manuscript/202509.0403 "compression-based hypothesis" [UNVERIFIED]
- 2025-09-26 — Lisa Fagin Davis lecture, Toronto, "The Materiality of the Voynich Manuscript" (not statistical) [UNVERIFIED]
- 2025-10-10 — Yale Linguistics colloquium: Colin Layfield & Lisa Fagin Davis, "The Application of Latent Semantic Analysis to the Voynich Manuscript" (medieval.yale.edu/events/2025-10-10-linguistics-colloquium-on-the-voynich-manuscript) [UNVERIFIED]
- 2025-11 — Greshko, "The Naibbe cipher," Cryptologia, DOI 10.1080/01611194.2025.2566408 (press dated Nov 2025) — publication VERIFIED via repo README; paper text NOT read (HTTP 403)
- 2025-12 — Schneier on Security blog, "Substitution Cipher Based on The Voynich Manuscript" (press/blog) [UNVERIFIED]
- 2025-12 — La Brújula Verde (press on Naibbe) [UNVERIFIED]
- 2026-01 — The Art Newspaper (2026-01-07) and Archaeology Mag (2026/01) on Naibbe (press) [UNVERIFIED]
- 2026 (date unclear) — GitHub Workwrite-Niidome/voynich-manuscript-analysis: multi-agent AI project, "33 hypotheses tested, 18 eliminated, 10 validated" (hobbyist; (c)) [UNVERIFIED]
- 2026-03 — Parisel, arXiv:2604.19762 "Evidence of Layered Positional and Directional Constraints…" (metadata Published 2026-03-26 despite the 2604 ID; date discrepancy reported as-is) — abstract VERIFIED
- 2026-04 — Parisel, arXiv:2604.25979 "A Quantitative Confirmation of the Currier Language Distinction" (published 2026-04-28) — abstract VERIFIED
- 2026-07 — Turenne, arXiv:2609.20835 "A Generative Grammar Underlying the Voynich Manuscript, the Pastiche Hypothesis" (submission date per search summary ~2026-07-28) [UNVERIFIED]
- 2026-08 — Rozanova & Temerev, arXiv:2608.17096 (published 2026-08-17) — abstract VERIFIED
- 2026-08 — Izumo, physical machine reproducing word lengths and low-order glyph transitions; paper/code on SSRN (per secondary summary) [UNVERIFIED]
- 2026-08-08/09 — Cryptologia, "The Voynich Manuscript's positional entropy collapse: comparative evidence from languages and ciphers," DOI 10.1080/01611194.2026.2697318 (Vol 0 No 0; ResearchGate Sep 2026; Voynich Ninja thread by Torsten, 08-09-2026, 29 replies). Author per search summary: Rod Kinnison (independent researcher) [UNVERIFIED]
- 2026 — Timm, "The Challenge of Analyzing a Dynamic Text," Cryptologia, DOI 10.1080/01611194.2026.2693462 (cited in LessWrong secondary; not opened) [UNVERIFIED]
- 2026-10 — Schwartz, "How the Voynich Manuscript was written," bootloops.ai/voynich.pdf (preprint dated 1 Oct 2026; AI-assisted, self-described partly unvalidated) [UNVERIFIED]
- 2026-10-25 — Zhang & Sheng, arXiv:2610.34499 "Can Statistics Tell Whether an Undeciphered Text Is Language? Calibrated Tests on the Voynich Manuscript" (published 2026-10-25; v2 04 Nov 2026) — abstract and tables VERIFIED
- 2026 — Ou 2026 (cited in Zhang & Sheng and Schwartz; unidentified) [UNVERIFIED]
- 2026 — Timm 2026a (per Schwartz: attributes copying to a single writer building each page) [UNVERIFIED]

Not found (searched, nothing relevant): Bowern statistical papers 2023–2026 (Bowern's Voynich listing stops at 2022); 2023–2026 corrections to Hauer & Kondrak 2016 specifically; any Voynich Manuscript Day 2025 statistical talk (confirmed talks listed below are non-statistical).

---

### Greshko, 2025 — The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext

- **Citation:** Greshko, M. A. (2025). *Cryptologia*. DOI 10.1080/01611194.2025.2566408. Print pagination per earlier search: pp. 1–37 [UNVERIFIED].
- **URL / local PDF:** https://doi.org/10.1080/01611194.2025.2566408 (tandfonline HTTP 403, paper text not read). Code: https://github.com/greshko/naibbe-cipher (MIT). Excel implementations: https://doi.org/10.5281/zenodo.16415087. Preprint discussion: https://www.voynich.ninja/thread-4848.html. ResearchGate: researchgate.net/publication/398028327.
- **Evidence class:** (a) for peer-reviewed publication status; the cipher's statistical claims are (c) until checked against the paper.
- **Method:** Verbose homophonic substitution: each plaintext letter maps to a 1–2-letter chunk chosen by dice; the substitution table is selected by a playing-card draw (52-card variant); prefix/suffix affix model (type-1/type-2) building on Zattera (2022). Designed to be executed by hand with 15th-century materials. Applied to Latin (De bello Gallico, Natural History excerpts, Divine Comedy/Italian, end-of-paper text). Entropy analysis compares ciphertexts against the Voynich in CUVA transcription.
- **Numeric results** (computed by this worker from repo CSVs; not the paper's own table):
  - `figure_utils/entropy/entropy_results_voyb.csv` (Voynich, row-wise per the repo's own definition): EVA: character entropy 3.860 bits, conditional character entropy 1.954 bits. CUVA: 3.899 bits, 2.255 bits.
  - `entropy_results_naibberef_cuva.csv` (20 Naibbe reference ciphertexts, CUVA): character entropy 3.916–3.924 bits (mean 3.921); conditional character entropy 2.311–2.339 bits (mean 2.323).
  - The secondary summary (Kinnison 2026 search snippet) gives Naibbe 3.92 ± 0.01 and 2.32 ± 0.01 vs Voynich B 3.90 and 2.25 — consistent with the CSVs [UNVERIFIED as a paper quotation].
  - Interpretation: Naibbe matches CUVA character entropy and comes close to Voynich-B conditional entropy; it does not reach EVA's 1.954 conditional value. Whole-manuscript vs Currier-B comparison is not in the CSVs.
- **Conclusion (as stated by authors):** "The Naibbe cipher is almost certainly not the way that the manuscript was constructed" (Greshko, quoted in Live Science, 2026-01). README: the ciphertext hypothesis "remains viable"; Latin/Italian ciphertexts "remain fully decipherable and also reliably reproduce many key statistical properties of the Voynich Manuscript at once." Naibbe does not fully match Currier B (secondary).
- **Critiques / replications:** Voynich Ninja thread 4848 (preprint discussion). Kinnison (2026) reports a Latin verbose cipher reproduces the Voynich profile under his tests [UNVERIFIED]. Zhang & Sheng (2026) treat Naibbe-type verbose ciphers as "Cipher-N"-class and report that their tests fail Cipher-N on held-out statistics (see Zhang & Sheng entry). Rozanova & Temerev (2026) state that "a published Voynich-imitating cipher" reproduces low entropy and unit scale but not the edge-glyph coupling or hapax-rich vocabulary (inference: this refers to Naibbe).
- **Verification:** README and entropy CSVs VERIFIED (GitHub API). Paper body: [UNVERIFIED]. Numbers marked as CSV-derived above.

---

### Parisel, 2025 — Directionality of the Voynich Script

- **Citation:** Parisel, C. (2025). "Directionality of the Voynich Script." arXiv:2509.10573 [cs.CR], v4 24 Sep 2025 (published 2025-09-11). Not peer reviewed.
- **URL / local PDF:** https://arxiv.org/abs/2509.10573 ; html https://arxiv.org/html/2509.10573 ; data and code on Kaggle (cited in the paper).
- **Evidence class:** (c).
- **Method:** Character-level n-gram perplexity for LTR and RTL reading, Laplace smoothing (Kneser-Ney in Appendix A). Δ = X_LTR − X_RTL (cross-entropy in nats). Corpora: RF1b-e EVA transcription; controls: Moby Dick and Monte Cristo (LTR; English, French), Big Arabic Corpus and SVLM Hebrew Wikipedia (RTL; Arabic, Hebrew). Voynich and LTR controls tokenised in "baseline" mode; Arabic/Hebrew in "visual" mode (reversed graphemes within words, words reversed). Paired sentence bootstrap, B = 1000.
- **Numeric results (VERIFIED from html):**
  - Voynich: n=2 Δ ≈ +0.0653 (95% CI 0.0631–0.0677); n=3 Δ ≈ +0.0167 (0.0158–0.0176); n=4 Δ ≈ +0.0058 (0.0056–0.0060). Positive = RTL lower perplexity.
  - English: n=2 −0.0296; n=3 −0.0132; n=4 −0.0033.
  - French: n=2 −0.1197; n=3 −0.0448; n=4 −0.0068.
  - Arabic: n=2 −0.0359; n=3 +0.0068; n=4 +0.0003.
  - Hebrew: n=2 +0.0460; n=3 −0.0265; n=4 −0.0020.
  - The Kaggle-era figures quoted in search snippets (Δ>0 at n=2,3; 73.9% at n=4; shuffle controls 148–325×) do NOT appear in the arXiv v4 html read; treat as [UNVERIFIED].
- **Conclusion (as stated by authors):** "Consistent positive Δ … at n=2 to n=4" supports RTL optimisation; the authors state "we cannot exclude the RTL signal could be a byproduct of a cipher or a scribal artifact"; suggests scribes wrote physically LTR while encoding RTL sequences. Also: Gini and entropy metrics "unsuitable for measuring directionality in texts with Zipfian character distributions."
- **Critiques / replications:** The paper's own RTL controls are mixed (Arabic n=3,4 and Hebrew n=2 differ in sign); the author attributes this to morphology. Rozanova & Temerev (2026) test ordering at token edges and find order at edge/boundary level, not in token succession (see below) — partly compatible with a directional signal located at boundaries; Parisel (2026a) builds on it. No independent replication found.
- **Verification:** VERIFIED (arXiv html and abstract read).

---

### Parisel, 2026a — Evidence of Layered Positional and Directional Constraints in the Voynich Manuscript: Implications for Cipher-Like Structure

- **Citation:** Parisel, C. (2026). arXiv:2604.19762 [cs.CL]. Metadata: Published 2026-03-26 (ID prefix 2604 — discrepancy noted).
- **URL / local PDF:** https://arxiv.org/abs/2604.19762 ; https://arxiv.org/pdf/2604.19762
- **Evidence class:** (c).
- **Method:** (from abstract) Positional and directional constraints tested against English, French, Hebrew, Arabic; slot-based generator and Cardan grille (Rugg 2004) generators tested against a four-signature joint criterion across full parameter spaces.
- **Numeric results:** Not extracted from abstract. [UNVERIFIED] for any figures.
- **Conclusion (as stated in abstract):** RTL optimisation is word-internal; LTR dependency at word boundaries. Neither the slot-based generator nor the Cardan grille reproduces all four signatures jointly across the parameter spaces tested. "Implications for cipher-like structure."
- **Critiques / replications:** None found.
- **Verification:** Abstract VERIFIED; body [UNVERIFIED].

---

### Parisel, 2026b — A Quantitative Confirmation of the Currier Language Distinction

- **Citation:** Parisel, C. (2026). arXiv:2604.25979 [cs.CR, cs.CL], published 2026-04-28.
- **URL / local PDF:** https://arxiv.org/abs/2604.25979
- **Evidence class:** (c).
- **Method:** Beta-Binomial mixture on character-pair substitution ratios across 185 folios, unlabelled; BIC selects 2 classes; held-out folio-label prediction. Second stage: two-state binomial mixture on a per-folio "switch" governing the vowel after ch and sh; word-template analysis.
- **Numeric results (VERIFIED abstract):** BIC selects 2 classes; held-out folio-label accuracy 89%; two-state mixture ΔAIC = 2,549 over single-state; 195 of 197 folios assigned unambiguously; template identity accounts for 92% of variance. Note: abstract gives 185 folios in stage 1 and 197 folios in stage 2 — unexplained difference, flag for lead.
- **Conclusion (as stated by author):** The Currier A/B distinction is genuine; A/B is "a low-resolution projection of a higher-dimensional generative system"; a boolean per-folio switch governs the vowel after ch/sh.
- **Critiques / replications:** None found. Zhang & Sheng (2026) report the glyph-pair Currier A/B divergence as 0.093 bits (see below) — a different measure.
- **Verification:** Abstract VERIFIED.

---

### Rozanova & Temerev, 2026 — A Glyph Is Not a Letter, a Token Is Not a Word, a Space Is Not a Space: What the Units of Voynichese Are Not

- **Citation:** Rozanova, L. & Temerev, A. (2026). arXiv:2608.17096 [cs.CL], published 2026-08-17.
- **URL / local PDF:** https://arxiv.org/abs/2608.17096 ; https://arxiv.org/pdf/2608.17096
- **Evidence class:** (c).
- **Method:** Tests three assumptions (glyphs = letters; strings between blanks = words; every blank = word space) against the Zandbergen–Landini transliteration, with matched prose, cipher and pseudo-text controls and quire-level resampling. Conditional entropy of glyphs; token-identity prediction of next token as fraction of token entropy; edge-glyph mutual information; separator classification from image coordinates (AUC) plus a blind ink audit; learned units with spaces erased; singleton-type proportions.
- **Numeric results (VERIFIED abstract):**
  - Glyph conditional entropy 2.7 bits for Voynichese vs about 3.5 bits for Latin, Italian and English matched plaintexts.
  - Token identity predicts the next token by under 1% of token entropy (below every matched control, 2–10%).
  - Glyphs at token edges share 0.2 bits mutual information, more than in any prose control.
  - Separators that transcribers marked uncertain: AUC 0.905 from independent image coordinates (narrower on the page), same sign in a small blind ink audit.
  - Singleton types: 70% for Voynichese vs 41% and 59–60% for the two comparison corpora/controls named in the abstract.
  - Search snippet from the PDF (not verified in body): Pliny (botanical Latin) marginal entropy 4.01, conditional 3.51; Celsus and Caesar 3.99/3.47; within-token transitions only: 2.43 bits Voynichese vs 3.10–3.21 bits controls [UNVERIFIED].
- **Conclusion (as stated by authors):** "None holds." Order sits at token edges and graded boundaries, not in token succession. A published Voynich-imitating cipher and a self-citation text generator reproduce low entropy, unit scale, weak token order and the null result of a calibrated substitution attack, but not the edge-glyph coupling or the open, hapax-rich vocabulary.
- **Critiques / replications:** Zhang & Sheng (2026) cite this paper as a recent test. Parisel (2026a) addresses a related layered-constraint claim. Not yet replicated.
- **Verification:** Abstract VERIFIED; PDF numbers in snippet [UNVERIFIED].

---

### Zhang & Sheng, 2026 — Can Statistics Tell Whether an Undeciphered Text Is Language? Calibrated Tests on the Voynich Manuscript

- **Citation:** Zhang, X. & Sheng, V. S. (2026). arXiv:2610.34499 [cs.CL, cs.CR]. Texas Tech University. Published 2026-10-25; v2 04 Nov 2026. Not peer reviewed in this version.
- **URL / local PDF:** https://arxiv.org/abs/2610.34499 ; html https://arxiv.org/html/2610.34499
- **Evidence class:** (c) (preprint); the methodology (calibration on known-answer texts) is the contribution.
- **Method:** Two accounts written as programs filling pages and lines word by word: (i) copying (Timm & Schinner 2020 rules; plus word-level copying variants Copy-W, Copy-N, Copy-T); (ii) ciphers (Cipher-W, Cipher-N, Cipher-W2, Cipher-C, Cipher-M2, Cipher-MN; letter, word, one-key, two-key nomenclator, word-class variants). Same word-model budget and search budget; fit on part of the statistics, judged on held-out statistics. Traces of language tested by whether word pairs that share a line in one half of the book also share lines in the other, calibrated on 28 texts in 16 natural languages and on ciphers with known miscopy rates. Four published measures tested (Rao et al. 2009; Lee, Jonathan & Ziman 2010; Tanaka-Ishii & Aihara 2015; Sproat 2014). Planted messages test a short-message bound.
- **Numeric results (VERIFIED from read of html, Table 3, ZL transliteration; values "first / second search"):**
  - Copy-T (Timm & Schinner rules): best distance 0.48 / 0.49; held-out covered 9 of 15; largest |z| 4.1 / 4.9; Mahalanobis 7.0 / 8.3.
  - Cipher-W: best distance 0.50 / 0.52; held-out largest |z| 101 / 147.
  - Cipher-N: 0.36 / 0.37; largest |z| 219 / 188.
  - Copy-W: 0.69 / 0.65; Mahalanobis 27 / 27.
  - Copy-N: 0.47 / 0.49; |z| 107 / 77.
  - Cipher-W2: 0.52 / 0.56; |z| 5.2 / 4.0; Mahalanobis 9.9 / 8.2.
  - Cipher-C: 0.55 / 0.61; held-out p = 0.32 / 0.59.
  - Cipher-M2: 0.54 / 0.58; held-out p = 0.17 / 0.41; "within 1.6 SD."
  - Cipher-MN: 0.32 / 0.35; |z| 196 / 186.
  - Glyph-pair Currier A/B divergence: 0.093 bits; Copy-T predicts about one third of this; Cipher-W and Cipher-N predict 0.003–0.005 bits.
  - Abstract: 28 texts in 16 languages; the same word pairs share a line in the manuscript "at half the strength of the weakest" natural-language text.
- **Conclusion (as stated by authors):** Copying (Timm & Schinner) predicts held-out statistics better than any single-key cipher; ciphers with two keys, or encoding only word classes of a real text, do equally well. Four published measures cannot decide. The one surviving cipher is a two-key nomenclator that writes frequent words whole and spells the rest, with a scribe who miscopies more than half of words; the tests exclude it in all languages except Arabic and Hebrew. Solvers on enciphered controls find nothing readable under letter ciphers, word codes or one-word-per-letter/syllable codes. A short planted message could still hide.
- **Critiques / replications:** Self-contained preprint; directly tests Timm & Schinner (2020) and rebuts the use of Rao et al. (2009) and Lee et al. (2010) entropy measures as language tests (their argument follows Sproat 2010). Cites Parisel (2026), Rozanova & Temerev (2026) and Schwartz (2026) as recent tests.
- **Verification:** VERIFIED (abstract and Table 3, html read via the shake log).

---

### Schwartz, 2026 — How the Voynich Manuscript was written

- **Citation:** Schwartz, M. D. (2026). Preprint, bootloops.ai/voynich.pdf, dated 1 Oct 2026. Harvard affiliation per secondary. Not peer reviewed.
- **URL / local PDF:** https://bootloops.ai/voynich.pdf ; forum thread on Voynich Ninja (~90 replies); Science news coverage 9 Oct 2026 (secondary).
- **Evidence class:** (c). The document states that it was produced with Claude / BootLoops software, funded by Anthropic, and that "some content remains AI-generated and is still being validated."
- **Method (per secondary summaries):** Keyless copying and self-citation procedure; readings scored on pages held back from the fit (held-out pages).
- **Numeric results:** [UNVERIFIED].
- **Conclusion (per secondary):** No hidden message is needed; a keyless copying procedure fits; self-citation is not excluded; Timm (2026a) attributes copying to a single writer building each page.
- **Critiques / replications:** Zhang & Sheng (2026) cite it as a recent test; Zhang & Sheng's Copy-T is a related but distinct procedure (Timm & Schinner rules). Forum critique thread (Voynich Ninja) — not read.
- **Verification:** [UNVERIFIED] (secondary and tool-summary only).

---

### Kinnison, 2026 — The Voynich Manuscript's positional entropy collapse: comparative evidence from languages and ciphers

- **Citation:** Kinnison, R. (2026). *Cryptologia* Vol 0 No 0. DOI 10.1080/01611194.2026.2697318. Sep 2026 per ResearchGate. Author identity from search summary [UNVERIFIED].
- **URL / local PDF:** https://www.tandfonline.com/doi/full/10.1080/01611194.2026.2697318 (HTTP 403, not read). Voynich Ninja thread by Torsten, 08-09-2026 (29 replies).
- **Evidence class:** (a) publication status [UNVERIFIED]; statistical claims pending.
- **Method (search-snippet abstract, [UNVERIFIED]):** Leakage-free, folio-segmented, character-level analysis; bigram and trigram bits per character; ΔBPC (gain from second-order context); positional cross-entropy within words; local lexical overlap under minimal edit distance; recto/verso separated; shuffle controls.
- **Numeric results:** Not available to this worker. Search snippet (secondary) says within-word transitions only: 2.43 bits Voynichese vs 3.10–3.21 bits controls (that figure came from the Rozanova & Temerev PDF snippet, not from Kinnison — do not conflate). Latin verbose-cipher reproduction claimed "with high fidelity" [UNVERIFIED].
- **Conclusion (per abstract snippet):** Voynichese shows a pronounced collapse of medial positional entropy and small ΔBPC, robust across sections and transcription layers; natural and constructed languages do not reproduce it under identical conditions; a Latin verbose substitution cipher does; randomising within-word order destroys the profile.
- **Critiques / replications:** Rozanova & Temerev (2026) find that a Voynich-imitating cipher and a self-citation generator reproduce low entropy but not the edge-glyph coupling. Timm (2026, Cryptologia, DOI 10.1080/01611194.2026.2693462) addresses why conventional statistics struggle with self-referencing text [UNVERIFIED].
- **Verification:** [UNVERIFIED] throughout.

---

### Timm, 2026 — The Challenge of Analyzing a Dynamic Text

- **Citation:** Timm, T. (2026). *Cryptologia*, DOI 10.1080/01611194.2026.2693462 [UNVERIFIED].
- **Evidence class:** (c)/(b) — author is the proponent of the self-referencing copying account.
- **Numeric results / method:** [UNVERIFIED]. Cited (secondary) as addressing why conventional statistical methods struggle with text produced by a self-referencing process.
- **Verification:** [UNVERIFIED]. Not opened.

---

### Turenne, 2026 — A Generative Grammar Underlying the Voynich Manuscript, the Pastiche Hypothesis: Evidence from Large Language Models

- **Citation:** Turenne, N. (2026). arXiv:2609.20835 (submission ~2026-07-28 per search summary) [UNVERIFIED].
- **URL / local PDF:** https://arxiv.org/abs/2609.20835 (not opened).
- **Evidence class:** (c).
- **Method (snippet):** LLM image–text alignment for botanical correspondences; word lengths syllabic-like; "symbols behave as letters" (author's claim); closer to Hebrew/Arabic than Indo-European.
- **Numeric results:** [UNVERIFIED].
- **Verification:** [UNVERIFIED].

---

### Izumo, 2026 — physical machine reproducing Voynich statistics

- **Citation:** Izumo (2026). SSRN preprint (per secondary summary). [UNVERIFIED]
- **Method / results:** Physical mechanical machine reproducing word lengths and low-order glyph transitions. [UNVERIFIED].
- **Evidence class:** (c).

---

### Cryptologia, 2024/2025 — The Voynich Manuscript was written in a single, natural language

- **Citation:** *Cryptologia* Vol 49 No 6 (2025), DOI 10.1080/01611194.2024.2414128. Author not identified in this worker's search (not Bowern) [UNVERIFIED].
- **Method (snippet):** Zipf, Brevity and Heaps' laws; examines Currier's two-language claim and Davis's five-scribe claim.
- **Conclusion (snippet):** No evidence for two languages. [UNVERIFIED].
- **Critiques:** Voynich Ninja thread 4401. [UNVERIFIED].
- **Verification:** [UNVERIFIED].

---

### Minor items (2023–2026)

- **arXiv:2505.02261 (2025-04), "Voynich Manuscript Structured Decoding Pre-Print"** — Fibonacci/golden-ratio and plant-cipher claims; not peer reviewed; (c); [UNVERIFIED].
- **Zenodo "EVA–Romance" lexicon, zenodo.org/records/17070155 (2025-09)** — claims reduced entropy after mapping; no validation; (c); [UNVERIFIED].
- **preprints.org/manuscript/202509.0403 (2025-09)** — "compression-based hypothesis"; (c); [UNVERIFIED].
- **oklo.org "GPT-0" (2025-03-02)** — ~150K-parameter transformer on a 228K-character text; claims Voynich is easier to predict than English; blog; (c); [UNVERIFIED].
- **WordLift embedding post (~2024)** — nearest-neighbour analysis of Italian embeddings; blog; (c); [UNVERIFIED].
- **GitHub Workwrite-Niidome/voynich-manuscript-analysis (2026)** — multi-agent AI; "33 tested, 18 eliminated, 10 validated"; hobbyist; (c); [UNVERIFIED].
- **Schneier on Security (2025-12)** — blog on Naibbe-type substitution cipher; press; [UNVERIFIED].

---

### Talks and events 2023–2026

- **Voynich Manuscript Day 2025 (2025-08 announced; event on a Sunday in August 2025, 12:00–17:00 CEST, Zoom hosted by Koen G.).** Confirmed talks: Zandbergen, "The probable sale of the manuscript to Rudolf II" (sale most probably 1599; seller most probably Karl Widemann; voynich.nu/notice.html); Tavi, "Hanging with the Voynich Gallows…"; handwriting analysis of marginalia (YouTube 7tDr9zbtgKY). No statistical talk confirmed. Recording: https://www.youtube.com/watch?v=ByARtG-GUPo [UNVERIFIED for talk details beyond titles].
- **2025-09-26** — Lisa Fagin Davis lecture, Toronto, "The Materiality of the Voynich Manuscript" (not statistical) [UNVERIFIED].
- **2025-10-10** — Yale Linguistics colloquium: Colin Layfield & Lisa Fagin Davis, "The Application of Latent Semantic Analysis to the Voynich Manuscript" [UNVERIFIED].
- **2026-01** — press coverage of Naibbe (Live Science, The Art Newspaper 2026-01-07, Archaeology Mag, Sci.News) [UNVERIFIED].

---

### Bowern group — 2023–2026 status

- No 2023–2026 statistical paper by Bowern or Lindemann was found. Bowern's own Voynich page (campuspress.yale.edu/clairebowern/voynich) lists items only to 2022.
- Items from the 2020–2022 period cited by 2023–2026 work: Lindemann & Bowern 2020, "Character Entropy in Modern and Historical Texts…" (LingBuzz 005522; arXiv 2010.14697); Bowern & Lindemann 2021, "The Linguistics of the Voynich Manuscript," *Annual Review of Linguistics* 7(1): 285–308 [identifier from bibliographies; (b)]; Sterneck, Polish & Bowern 2021, "Topic Modeling in the Voynich Manuscript" (arXiv) [identifier as found]; Gaskell & Bowern 2022, "Gibberish after all?…", Proc. ICVM 2022 Malta (42 volunteers); Bowern & Gaskell 2022, "Enciphered after all? Word-level text metrics are compatible with some types of encipherment," CEUR-WS Vol-3313 paper6, https://ceur-ws.org/Vol-3313/paper6.pdf (22 text-manipulation methods; several encipherment types reduce conditional entropy). Full entries for these are in the CEUR-WS and Reddy/Bowern group sections above.

---

### Critiques of older statistical claims, 2023–2026

- **Timm & Schinner (2020) copying account:** Zhang & Sheng (2026) test it directly; Copy-T predicts held-out statistics better than one-key ciphers but ciphers with two keys match it. Rozanova & Temerev (2026) and Parisel (2026a) test related generator/grid claims (Rugg 2004 Cardan grille fails their joint criterion).
- **Hauer & Kondrak (2016), decipherment and language ID:** no 2023–2026 correction found in this worker's searches. [UNVERIFIED that none exists; search only.]
- **Lindemann & Bowern (2020) character entropy:** not re-examined by any 2023–2026 study located; the 2026 entropy papers (Kinnison; Rozanova & Temerev; Parisel 2026a) work with the same family of measures and reach different conclusions about whether the low entropy indicates a cipher.
- **Rao et al. (2009) and Lee, Jonathan & Ziman (2010) entropy-based language tests:** Zhang & Sheng (2026) show these cannot decide between language and copying/ciphers (their four-measure result).
- **Currier A/B:** Parisel (2026b) confirms the distinction with unlabelled clustering (89% held-out); Zhang & Sheng (2026) measure the A/B glyph-pair divergence at 0.093 bits and show Cipher-W/N predict almost none of it.
- **Naibbe (Greshko 2025) against Currier B:** Greshko's own statement is that it is almost certainly not the construction method; Rozanova & Temerev (2026) and Zhang & Sheng (2026) reject a substantial class of verbose ciphers on held-out or edge-coupling grounds.

---

### Open disagreements (2023–2026 only)

1. Cipher vs. copying: Greshko (2025) and Kinnison (2026, [UNVERIFIED]) find verbose Latin ciphers reproduce the profile; Zhang & Sheng (2026) and Rozanova & Temerev (2026) find that they do not reproduce the held-out statistics or the edge-glyph coupling. (c)
2. Units: Rozanova & Temerev (2026) reject glyph=letter, token=word, space=word space; Parisel (2025, 2026a) work at the character/word-boundary level; Zhang & Sheng treat units as given. (c)
3. Direction: Parisel (2025) finds RTL optimisation; its own controls are sign-mixed. No replication. (c)
4. Language signal: Zhang & Sheng (2026) find a trace of language (shared-line word pairs) at half the weakest natural-language strength, but within the copying and two-key cipher range. Schwartz (2026, [UNVERIFIED]) claims keyless copying fits held-out pages. (c)
5. Currier A/B: Parisel (2026b) confirms A/B as genuine; Zhang & Sheng (2026) find copying predicts about a third of the A/B glyph-pair divergence. (c)

### Unverified items (summary)

Greshko paper body and its numeric values (only repo CSVs read); Kinnison 2026 (all numbers); Timm 2026; Schwartz 2026 (all content); Izumo 2026; Turenne 2026 (body and numbers); Cryptologia 2024/2025 single-language article; arXiv 2505.02261; Zenodo EVA–Romance; preprints.org 202509.0403; GPT-0; WordLift; Workwrite GitHub; press items; VMD 2025 talk content beyond titles; Parisel 2026a body; Rozanova & Temerev PDF snippet numbers; Parisel 2025 Kaggle-era snippet numbers (73.9%, 148–325×). PDFs saved: none.


---

# Synthesis

## Statistical facts any solution must explain

Reference values are the ones cited in the entries above. Each value is tied to its transcription and unit. Compare only within a row. Items 1–12 are measurements. Items 13–20 are structural findings whose interpretation is contested.

1. **Corpus size.** About 37,900–38,500 word tokens in EVA transcription (Reddy & Knight 2011: 37,919 tokens; Zattera 2022: 38,469 tokens). Rozanova & Temerev 2026 count 32,747 tokens under their own tokenisation. Source: papers as cited. Class (a) for counts; the spread shows that tokenisation matters.
2. **Word types and hapax share.** About 7,000–8,400 types (Rozanova & Temerev 2026: 7,022 types, 32,747 tokens; Reddy & Knight 2011: 8,114 types). Hapax share is 69.7% of types in Rozanova & Temerev 2026 (control max 67.7%) and 70.2% (5,886 of 8,383) in Turenne 2026 `[UNVERIFIED]`. Naibbe is reported at 41–42% `[UNVERIFIED]`. Class (c) for the cipher comparison.
3. **Unigram word entropy, VMS B.** 9.666 bits (Reddy & Knight 2011, LaTeCH 2011). Comparisons: English 10.07, Arabic 9.645, Chinese 10.31 (same paper). Class (a).
4. **Word predictability.** VMS B unigram 2.30%, bigram 2.50% (Reddy & Knight 2011). Comparisons: English 4.72% / 11.9%; Arabic 3.81% / 14.2%; Chinese 16.5% / 19.8%. Class (a).
5. **Conditional character entropy h2 (word-internal context).** Lindemann & Bowern arXiv:2010.14697 (VERIFIED): Maximal 2.114 bits (45-character transcription), Minimal 2.475, Language A 2.122, Language B 1.973, English Wikipedia 3.403–3.406, Hawaiian 2.765, Chinese 6.142. Sampling SD about 0.05 at 5,000 words and 0.12–0.15 at 50 words. Stallings 1998 (VERIFIED): English KJV h2 3.083; Latin Vulgate 3.309; Herbal-A EVA 1.990. Class (a). Different transcriptions and tokenisations give different values; compare only within one study.
6. **Character entropy.** Greshko repository CSVs (computed by this slice from the repo files, VERIFIED): EVA 3.860 bits; CUVA 3.899; Naibbe reference ciphertexts (CUVA, n=20) 3.916–3.924. Timm & Schinner 2020 (VERIFIED): char entropy 3.85 (VMS Recipes) vs 3.79 (generated). Class (a) for the measurement; the cipher-match claim is (c).
7. **Currier A/B difference.** Parisel 2026b (abstract VERIFIED): unlabelled beta-binomial clustering with BIC selects 2 classes; held-out folio-label accuracy 89%. Zhang & Sheng 2026 (VERIFIED, Table 3): glyph-pair A/B divergence 0.093 bits. Conditional entropy h2 by Currier language: Hermes 2022 (CEUR paper 7, VERIFIED, Table 3) VMS A 2.17, VMS B 2.01; Lindemann & Bowern arXiv:2010.14697 (VERIFIED) Language A 2.122, Language B 1.973 under a different transcription and segmentation. Class (a) for the split as a measurement; (b) for its being a genuine difference.
8. **Word length.** Mean EVA word length about 5.0–5.1 characters (Zandbergen a4_word 2025 `[UNVERIFIED]`: ZL 38,805 tokens; GC 40,530). Timm 2014 figures as reported in the worker drafts `[UNVERIFIED]`: Currier A / B paragraph means 4.9 / 5.2; paragraph-initial words 6.3 vs 5.0 overall; word length with / without gallow 5.74 / 4.5. Timm & Schinner 2020 (VERIFIED): mean 6.09 vs 5.73 generated; width 3.30 vs 3.02. Class (a); units differ between studies.
9. **Repetition.** Full-word reduplication A 0.84%, B 0.94% (Bowern & Lindemann 2021 `[UNVERIFIED]`). Timm 2016 (VERIFIED): identical-word co-occurrence VMS 0.52–1.07% vs Quran 0.20–1.52%; consecutive identical words VMS 0.01% vs Quran 0.09%. Class (a).
10. **Word-scale mutual information.** Montemurro & Zanette 2013 (PLoS ONE 8(6):e66344, VERIFIED): optimal scale 807 words; natural languages cluster around 600–800. Top informative VMS word "shedy" at 0.00937. Class (a). VMS bits/word values are in a figure and were not captured.
11. **Intermittency, clustering, bigram.** Amancio et al. 2013 (PLoS ONE 8(7):e67310, VERIFIED): VMS intermittency I 1.433 vs shuffled 1.423; clustering C 0.999 vs 0.981; bigram B 2.637 vs 2.333. Class (a).
12. **Zipf exponent.** Natural-language reference (Amancio et al. 2013, VERIFIED): NT 1.99±0.11, English 1.93±0.06, Portuguese 2.01±0.09. A VMS Zipf exponent was not captured from any source read; no comparison is possible yet. Class (a) for references.
13. **Language identification.** Hauer & Kondrak 2016 (TACL 4:75–86, VERIFIED): 97% language-ID accuracy over 380 languages; anagram-decoding accuracy 93%. Alphagram ratio above 4 for the VMS vs below 2 for natural languages. VMS-B top candidates: Hebrew, Malay, Standard Arabic, Amharic. Class (a) for the measurement; the decipherment-candidate list is (c).
14. **Paragraph and gallow structure.** Timm 2014 (VERIFIED): 617 of 716 paragraphs (86%) begin with a gallow; p-glyph line-final rate 62%; 37,000+ words; 8,133 glyph groups (2,486 after hapax removal). Stafford 2022 (CEUR paper 13, VERIFIED): paragraph-initial p 34.9% / 53.9% / 52.1% by scribes 1–3; p word-initial at paragraph start 96.2% (254/264). Class (a).
15. **Word-structure coverage.** Zattera 2022 (CEUR paper 10, VERIFIED): 86.6% of tokens regular, 51.3% of types; separable 10.4%; unstructured 3.0%; coverage about 96.5%; about 1.4×10^20 possible types under the slot grammar. Stolfi 2000 (grammar, VERIFIED for headline counts): 1,295 text tokens (3.7%) abnormal; crust dealers mean 1.57 per word. Class (a) for the counts; (c) for the grammar as a model.
16. **Symbol-reuse autocorrelation.** Matlach et al. 2022: 90.4% of 760 lags significant in VMS vs about 88% not significant in English fiction `[UNVERIFIED]`. Class (a) if confirmed.
17. **Directional asymmetry.** Parisel 2025 (arXiv v4, VERIFIED): Δ = X_LTR − X_RTL at n=2 / 3 / 4 is +0.0653 / +0.0167 / +0.0058 for VMS; English −0.0296 / −0.0132 / −0.0033; French −0.1197 / −0.0448 / −0.0068; Arabic and Hebrew sign-mixed. Not peer-reviewed; no independent replication located. Class (c).
18. **Token-internal order and edge coupling.** Rozanova & Temerev 2026 (abstract VERIFIED): glyph conditional entropy 2.7 bits (VMS) vs about 3.5 (Latin, Italian, English); token identity predicts the next token by under 1% of token entropy (controls 2–10%); edge-glyph mutual information 0.2 bits. Class (c) (preprint).
19. **Copying signal.** Timm & Schinner 2020 (VERIFIED): 6,796 of 8,026 words (84.67%) connected in the copying graph. Zhang & Sheng 2026 (VERIFIED, Table 3): Copy-T best distance 0.48 / 0.49 vs Cipher-N 0.36 / 0.37; cipher with two keys matches Copy-T on held-out statistics. Class (c).
20. **Scribal structure.** Davis 2020 (Manuscript Studies 5(1), abstract VERIFIED): five-scribe hypothesis; Farrugia et al. 2022 (CEUR paper 5, VERIFIED): trigram SVM accuracy 90.3% on three scribes (31 pages each); MNB 88.2%, DNN 83.9%, DT 73.1%. Class (a)/(b).

## Open disagreements

1. **Meaningful text or gibberish.** Gaskell & Bowern 2022 (CEUR paper 4): human-written gibberish matches meaningful text on 36 probable + 6 plausible of 42 metrics. The VMS plausibly resembles meaningful text on 38 of 42 metrics and gibberish on 41 of 42; the random forest puts all five VMS samples nearer gibberish, at low confidence. Bowern & Gaskell 2022 (CEUR paper 6, VERIFIED): word-level metrics are compatible with several encipherment types; Currier B closer to enciphered controls than A. Class (a) for the measurements; the interpretation is (c). Confirm the counts against the paper text before quoting.
2. **Cipher versus copying.** Greshko 2025 (repository and CSVs VERIFIED; paper body not read): Latin verbose cipher reproduces many profile statistics; the author states it is "almost certainly not the way that the manuscript was constructed." Zhang & Sheng 2026 (VERIFIED): verbose ciphers fail held-out statistics and two-key ciphers match copying. Rozanova & Temerev 2026: Voynich-imitating cipher reproduces low entropy but not edge coupling or hapax-rich vocabulary. Kinnison 2026 `[UNVERIFIED]`: Latin verbose cipher reproduces the profile. Class (c).
3. **Units.** Rozanova & Temerev 2026 reject glyph = letter, token = word, space = word space. Parisel (2025, 2026a) work at character and boundary level; Zhang & Sheng treat units as given. Results on one unit do not transfer to another. Class (c).
4. **Direction.** Parisel 2025 finds an RTL signal at n=2 and n=3, sign-mixed in its own controls. No replication located. Class (c).
5. **Language signal.** Zhang & Sheng 2026 find a trace of language (shared-line word pairs) at half the strength of the weakest natural-language text, within the range of copying and two-key ciphers. Schwartz 2026 (preprint, AI-assisted, `[UNVERIFIED]`) claims keyless copying fits held-out pages. Class (c).
6. **Currier A/B.** Parisel 2026b treats A/B as genuine. Zhang & Sheng 2026 find copying predicts about one third of the A/B glyph-pair divergence (0.093 bits) and Cipher-W and Cipher-N predict 0.003–0.005 bits. Class (c) for the causal reading; (a) for the split.
7. **Chinese/monosyllabic theory.** Stolfi 2002 is a hypothesis from word counts `[UNVERIFIED comparison counts]`. Reddy & Knight 2011 unigram entropy (VMS B 9.666) lies below Chinese (10.31), so the entropy comparison does not favour Chinese-like structure. Class (c).
8. **Zipf and Heaps.** A 2024 Cryptologia article (vol. 49 no. 6, 2025; author not identified in the notes) argues for a single natural language using Zipf, Brevity and Heaps' laws `[UNVERIFIED]`. Its paper text was not read. Class (c).
9. **Entropy values depend on transcription.** Greshko's CSVs give EVA conditional entropy 1.954 and CUVA 2.255 for the same manuscript. Lindemann & Bowern's h2 is 1.973–2.122 for the A/B and hand splits. Do not mix transcriptions in a comparison.

## Known inconsistencies in the source notes

- Greshko 2025 Naibbe conditional entropy: an earlier source note gives "h2 2.71 (per Rozanova)"; the Greshko CSVs give 2.311–2.339 (mean 2.323) for CUVA. Rozanova's 2.7 is the VMS glyph conditional entropy, not Naibbe's. The 2.71 figure is dropped. Use the CSV value, and confirm against the Greshko paper body.
- Gaskell & Bowern 2022 counts: 36 probable + 6 plausible of 42 metrics, as recorded in the source notes. Confirm against the paper text; the 38/42 figure for the VMS (see Open disagreements OD1) is a separate count.
- Gaskell & Bowern 2022 volunteer count: 42 in the notes. The components given in one entry (39 Yale students + 3 public + 3 authors) sum to 45. Confirm against the paper.
- Bowern & Gaskell 2022 ("Enciphered after all?") and Gaskell & Bowern 2022 ("Gibberish after all?") are two papers with reversed author order. Cite with the author order from the CEUR listing.
- Parisel 2026b: 185 folios in stage 1, 197 folios in stage 2 of the abstract.
- arXiv:2604.19762 and arXiv:2604.25979: the 2604 prefix conflicts with the published dates (2026-03-26 and 2026-04-28) in the metadata. Reported as-is.
- arXiv:2609.20835 (Turenne 2026) has a 2609 prefix; submission dated about 2026-07-28 per search summary `[UNVERIFIED]`.
- Duplicate PDFs in `literature/pdfs/`: `hauer_kondrak2016_anagrammed_tacl.pdf` and `hauer_kondrak_2016_tacl_anagrams.pdf`; `timm2014_how_voynich_created_arxiv1407.6639.pdf`, `timm2014_arxiv1407.6639.pdf` and `timm_2014_arxiv_1407.6639.pdf`; `zandbergen2021_arxiv2104.12548_cardan_grille.pdf` and `zandbergen_2021_cardan_grilles.pdf`; `gaskell_bowern_enciphered_after_all_2022_ceur.pdf` (paper title "enciphered after all" is Bowern & Gaskell); `zattera_2022_slot_alphabet_ceur.pdf` and `ceur_vol3313_zattera_slot_alphabet.pdf`; `gaskell_bowern_2022_gibberish_ceur.pdf` and `ceur_vol3313_gaskell_bowern_gibberish.pdf`; `bowern_lindemann_linguistics_of_voynich.pdf` and `bowern_lindemann_2021_linguistics_voynich_preprint.pdf`; `reddy_knight_2011_what_we_know.pdf` and `reddy_knight_2011_latech.pdf`; `dimperio1978_nsa_govinfo.pdf` and `dimperio1978_nsa_elegant_enigma.pdf` (both poor OCR).
- Greshko 2025 body, Landini 2001, Schinner 2007 (Cryptologia 31:95–107), Ponnaluri 2024, Kinnison 2026, Schwartz 2026, Izumo 2026, Timm 2026 and Turenne 2026 were not read in full (paywalled or secondary). Every number from them is `[UNVERIFIED]`.
- Zhang & Sheng 2026 Table 3 values are from the arXiv HTML. Each cell gives the "first / second search" pair, as printed.
