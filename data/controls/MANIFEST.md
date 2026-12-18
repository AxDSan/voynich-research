# Control corpora manifest

Compiled 2026-11-10. Normalised files live in `data/controls/`. Raw clones and downloads live under `external/`. Status values: **obtained** (normalised file present), **reference** (kept in an external clone, not copied), **partial**, **not found**.

Normalisation, unless stated otherwise: UTF-8; CRLF→LF; BOM removed; internal whitespace collapsed; leading/trailing blank lines removed; one original line per output line; lowercased (see per-item exceptions for symbol transcriptions).

## 1. Gaskell & Bowern 2022 (gibberish) — obtained

- Source: https://github.com/danielgaskell/voynich (full clone, HEAD `d076a7d`) → `external/gaskell_bowern_2022/`, 34 MB.
- Licence: modified MIT; citation required. Participant metadata and scans withheld by the authors.
- **Normalised:** `data/controls/gibberish_gb2022/<ID>.txt`, 38 files (`DA_01`, `DA_02`, `DC_01`, `DC_03`–`DC_06`, `DC_08`–`DC_12`, `DC_15`, `DC_16`, `DC_18`, `DC_20`–`DC_42`). Totals: 1,802 lines; 10,095 whitespace tokens of which 50 are page-break tokens (10,045 word tokens); 50,391 non-space characters; 135 empty lines.
- Raw transcriptions: `external/gaskell_bowern_2022/unzipped_txt/` (38 files, CRLF, original names) and `external/gaskell_bowern_2022/data/gibberish_transcriptions.zip` (unmodified).
- Representation: handwritten pen transcriptions of participant-written gibberish; lowercase Latin alphabet; no punctuation in most files. Page-break lines `__________` are kept (lead can filter). Long unbroken lines in DC_40 (542 chars) and DC_32 (383 chars). Some files contain non-English words, accents, hyphens, periods, commas, `*`, `+`, `'` and a digit `2`. DC_05 mixes German and English with punctuation. Capitals were lowercased.
- **Not transcribed in repo** (listed in `results/metadata.csv`, no text): DA_03, DC_02, DC_07, DC_13, DC_14, DC_17, DC_19.
- Other items in the clone, not normalised:
  - `external/gaskell_bowern_2022/data/meaningful.zip`: 72 meaningful-language texts (not gibberish).
  - `external/gaskell_bowern_2022/data/voynichese.zip`: 5 EVA transcriptions (`Currier A`, `Currier B`, `EVA Basic`, `EVA Full`, `v101`).
  - `results/metadata.csv` (45 entries), `results/metrics_enciphered.csv`, `results/metrics_paperv1.csv`, `README.md`, `stats.py`, `rstats.r`.
- Literature copy: `literature/pdfs/gaskell_bowern_2022_gibberish_ceur.pdf`.

## 2. Rozanova & Temerev (voynich-units) — reference

- Source: https://github.com/lrozanova/voynich-units, pinned at `66f8ada` (the commit cited by Main) → `external/voynich-units/` (21 MB). Default `main` HEAD is `956a7c4`, which descends from 66f8ada.
- `external/voynich-units-head/`: `git archive` of `main` HEAD (not a git repo), 17 MB. Contains controls absent at 66f8ada.
- Licence: MIT for code. Data keep third-party terms (see `DATA_SOURCES.md`). Third-party Latin controls (Tesserae/Perseus `.tess`, Pliny, Columella, Caesar, Celsus), Italian Gutenberg 26166/27608, Culpeper (public domain) and `english_corpus.txt` (yardstick only) are **referenced by path, not copied**.
- Latin Linnaeus-like controls: at HEAD, `external/voynich-units-head/voynich_decipherment_repro_bundle/decipherment_attack_v5/latin_controls/species1.txt` (228,908 B) and `species2.txt` (427,414 B), plus `caesar_la.txt` and `caesar_la2.txt`. The path cited in the brief (`decipherment_attack_v5/latin_controls/`) does not exist at 66f8ada. The Species Plantarum files are Gutenberg texts of the same kind as item 7 but are not byte-identical to ours. Reference only.
- Naibbe controls at HEAD (`external/voynich-units-head/data/controls/naibbe/`): `greshko_nathist_output_ciphertext.txt` (1,640 lines, 34,764 tokens, 181,966 EVA glyphs), `greshko_nathist_pre_encryption_respaced_plaintext.txt`, `naibbe_caesar_ciphertext_lines.txt`, `naibbe_tables.json`, `greshko_naibbe_tables.csv`, `PROVENANCE.md`, `LICENSE_greshko.txt` (modified MIT). Source github.com/greshko/naibbe-cipher; Cryptologia doi 10.1080/01611194.2025.2566408. Overlaps the existing `external/naibbe/` clone (not duplicated).
- Self-citation controls at HEAD (`external/voynich-units-head/data/controls/selfcitation/`): `selfcite_seed1.txt` (244,359 B), `selfcite_seed2.txt` (232,426 B), `selfcite_seed3.txt` (241,702 B). Overlaps the existing `external/selfcitation/` clone.
- Also at HEAD: `data/v101/`, `data/direct_pixel/`, `data/voynich-units/`, `analysis/`.
- Literature copy: `literature/pdfs/arxiv_2608.17096_rozanova_temerev_glyph_not_letter.pdf`.

## 3. Voynichese / token coordinates — obtained (spatial), not found (wiki)

- **voynichese.com per-folio data — not coordinates.** The site is a JS app (`https://www.voynichese.com/2/index.js`). Folio files `https://www.voynichese.com/2/data/folio/script/<folio>.js` are per-folio word indexes (`[word, count, folio_count, [folios]]`). `f1r.js` (9,348 B) is byte-identical to `external/voynich-units/morphometry_voynichese/voynichese_boxes/f1r.js`. Not normalised; not a coordinate source.
- **voynichese project.** `https://github.com/voynichese/voynichese` (depth-1 clone) → `external/voynichese-project/repo/`. Only `README.md` (wiki links). Wiki `voynichese.wiki.git` and raw wiki URLs returned 404.
- **Token and word coordinates: `external/voynich-spatial/vms-spatial/`** (https://github.com/eo777/vms-spatial, depth-1, HEAD commit dated 2026-11-06, 63 MB). MIT licence, copyright eo777 (2026). `NOTICE` lists:
  - Word rectangles: Copyright 2014 The Voynichese Project, Apache-2.0. Carried in:
    - `data/manuscript/words.json.gz` (3,274,880 B; schema 3): `words` (38,876), `geometry` (38,876 boxes), `lines`, `pages`, `components`.
    - `data/manuscript/spatial_review.json.gz` (2,029,896 B; schema 2): `tokens` (39,026 ZL tokens), `groups` (37,407), `pages` (225, with `xml` names and `display_image` URLs), `metrics`.
  - ZL3b transliteration: `data/raw/ZL_ivtff_raw.txt` (411,671 B, 8,510 lines; Zandbergen & Landini ZL3b, 2025-05-13, voynich.nu, CC0 per voynich.nu).
  - `data/controls/texts/`: OCR/training texts, **"for layout controls only"** (per the repo manifest). Canonical URLs under `https://eo777.github.io/vms-dynamic-citation/experiments/mattr_template_link/data/research/reference_corpus/`. Local sizes: `de_gart_augsburg1487.txt` 966,644 B; `ita_train.txt` 430,800 B; `la_dioscorides_longob.txt` 1,002,845 B; `la_galen_simplicium.txt` 610,283 B; `la_hildegard_physica.txt` 226,421 B; `la_macer_milan1482.txt` 95,428 B; `la_psapuleius1543.txt` 93,307 B; `la_rhazes_almansor.txt` 992,437 B; `la_vulgate_train.txt` 2,889,707 B; `mhg_train.txt` 392,721 B. Not copied to `data/controls/`. Some use CR-only line endings, so `wc -l` undercounts.
  - `data/controls/streams/` (generator outputs) and `data/manuscript/` (tokens, physical map, supplement and candidate JSON) are present.
  - `vmsspatial/resources/data_manifest.json`: per-file SHA-256 and source URLs (237 entries).
  - Missing from clone: `positional-data/` (`raw/positional-data/f*.xml`, optional, no URL) and `voynichese_coordinates.json.gz` (optional, no URL). **Not found.**
- **`external/voynich-spatial/voynichviewer/`**: https://github.com/writtenbyalina/voynichviewer (278 MB, commit `c4117bb`, 2026-10-10). Homography-fitted boxes (PR #10; 36,799 words matched, 98.3%). **No top-level LICENSE or COPYING file, and no `license` field in `package.json`.** Code licence is unstated. Its `README.md` says three.js is MIT (`assets/vendor/three.LICENSE`). `docs/TEXT.md` (sec 1.4) says voynich.nu transcriptions are CC0 and the bitrans/STA tables carry no licence text. Treat the code as all-rights-reserved until confirmed.

## 4. Glossolalia — partial (OSF listing verified)

- OSF project `navp9` ("Glossolalia", public, created 2022-08-15, modified 2023-02-07, licence null). Listing re-walked via `api.osf.io/v2/nodes/navp9/files/osfstorage/`: 7 files, names and sizes match the downloads. Download IDs verified from the listing.
- Downloaded to `external/glossolalia_osf/`:
  - `figs/GL_correlations_2.pdf` (11,381 B), `figs/GL_estimates.pdf` (5,997 B), `figs/GL_speaker_overlap.pdf` (23,260 B).
  - `data/GL_results_duration.rda` (2,006,996 B), `data/GL1_processed.rda` (8,928,174 B). R binary, not inspected (no `Rscript` or `pyreadr`).
  - `Glossolalia_osf_V2.R` (12,688 B), `Simulation_Overlap_in_statistics.R` (3,298 B). Supplementary material for Link & Tomaschek, *Reduction in phonetic signals without semantics: the case of glossolalia*, Language and Speech 67(1), doi 10.1177/00238309231163170 (PMC10916350).
- **Not obtained:** word-level transcripts. The paper uses 15 German recordings (597 syllable types, 7,486 tokens), but no machine-readable transcript is in OSF. Samarin 1968 and Clenseur 1972 are printed samples only (not downloaded). Printed samples would need manual re-keying.
- Not normalised. The `.rda` files are phonetic measurement data, not text.

## 5. Asemic and constructed-language corpora — obtained (4 of 4 targets, with caveats)

- **Hamptonese** (Stamp & Le). **obtained**, `data/controls/hamptonese_stamp_le.txt`.
  - Source: https://www.cs.sjsu.edu/faculty/stamp/Hampton/Hamptonese/HampTrans.txt (HTTP 200, 87,700 B). Raw: `external/hamptonese_stamp/HampTrans.txt`; key `external/hamptonese_stamp/Hamptonese.html`.
  - Normalised: 2,663 lines, 29,769 whitespace tokens (includes `<<pNN (...)>>` page markers, 100 of them). Case is preserved: `E` and `e` are distinct symbols. `*` = undecipherable (228), `#` = uncertain (300); English in `[...]` (19 lines).
  - Licence: none stated. Academic use only, pending permission from Stamp.
  - **Note:** Gaskell & Bowern's repo contains no Hamptonese. The premise of a "Gaskell/Bowern Hamptonese corpus" is unsupported. Josh Pause's repo (claimed analysis code) was not located.
- **Rohonc Codex**. **obtained** (2014 transcription, dead origin), `data/controls/rohonc_codex_rev2.5.txt`.
  - Source: original `http://quint.us/Roho/latest.txt` is dead (000). Used the Wayback snapshot `https://web.archive.org/web/20180421091607id_/http://quint.us/Roho/latest.txt` (HTTP 200, 222,240 B). Raw: `external/rohonc_codex/latest_wayback_2018.txt`.
  - Revision 2.5 (2014-09-18), glyph-level, no word division. Normalised: comment lines (`;`) removed; 4,284 lines; 73,676 glyph tokens. Format `<page>: <line>: <glyphs>`. Case is preserved (uppercase glyph codes). `?` = uncertain, `#` = unidentified, `[?]` = damaged line start.
  - Licence: none; "a free and open transcription" (blog). Author anonymous. Incomplete.
  - **Not obtained:** the full word-level Király & Tokai transcription (Cryptologia 42(4), 2018), online at rechnitzer-kodex.hu (447 pages via API). Licence unstated; authors request contact before redistribution. Not downloaded.
  - `github.com/styopr613/rohonc-codex`: the transcriptions are **not** in the repo (`data/` gitignored). Not used.
- **Enochian** (Sloane 3188). **obtained**, `data/controls/enochian_sloane3188_boxer.tsv`.
  - Source: `https://raw.githubusercontent.com/alexanderboxer/voynich-attack/main/corpora/enochian/ms3188.csv` (HTTP 200, 34,369 B). Raw: `external/enochian_boxer/ms3188.csv`.
  - Normalised TSV: one row per source row, `call.line<TAB>words`. 630 rows, 4,079 word tokens (matches Boxer's paper counts, Vol-3313/paper1.pdf). Lowercase.
  - Licence: repo code MIT. Corpus files under upstream terms per the repo README; no explicit licence on the file. Attribute to Boxer; confirm before redistributing.
  - Not used: Sloane 3188 `ms3188.numbers` (Apple Numbers duplicate).
- **Lingua Ignota** (Hildegard). **obtained**, two TSVs from philipneal.net.
  - Source: `http://philipneal.net/voynichsources/lingua_ignota_hildegard/` (HTTP 200, 273,967 B). Raw: `external/lingua_ignota_neal/lingua_ignota_hildegard.html`.
  - `data/controls/lingua_ignota_A_diplomatic_neal.tsv`: Wiesbaden text, 1,010 data rows (296 with German gloss).
  - `data/controls/lingua_ignota_B_diplomatic_neal.tsv`: Berlin text, 1,008 data rows (768 with German gloss).
  - Columns: `ignota`, `latin`, `german`, `latin2`. The Steinmeyer-emended tables are in the HTML, not extracted.
  - Licence: **none stated** on the page. Neal's transcription and markup are all-rights-reserved until he says otherwise. The underlying text (Steinmeyer & Sievers 1895) is public domain. Seek permission before redistribution.
  - Fallbacks: Roth/Steinmeyer 1895 OCR, `https://archive.org/download/diealthochdeutsc03steiuoft/diealthochdeutsc03steiuoft_djvu.txt` (PD by date, inference; 541 of 1,011 rows recovered by regex, not used). Wikipedia wikitext (30-row sample only, CC BY-SA, not used).
- **Enochian Keys / Calls** (Sloane 3191). Not normalised. `https://raw.githubusercontent.com/Nydrath/Enochian/master/Calls/original` (HTTP 200, 39,878 B) has no licence (all rights reserved); Laycock-derived. Not copied into the workspace.
- **Liber Loagaeth** (Sloane 3189). **Not obtained.** Peterson's edition, https://www.esotericarchives.com/dee/sl3189.htm, is copyrighted and research-only. `BravoBravoIX/liber-loagaeth-structure` ships hashes and fetch scripts only. Avishai Roif's `loagaeth-study` ships an unlicensed 4.9 MB zip (not opened).
- **Casaubon 1659** (English account of the Enochian sessions, CC0): raw TEI at `https://raw.githubusercontent.com/textcreationpartnership/A37412/1a7088384b5e4c702f702f0c8ff1e2c110947cc1/A37412.xml` (HTTP 200, 2.9 MB). Not downloaded; not a clean Enochian transcription.

## 6. Code and literature — partial (no released code for the two papers)

- **Schwartz 2026** (`literature/txt/schwartz_2026_how_voynich_was_written.txt`). No code URL in the text. Preprint doi 10.5281/zenodo.19169450. Supplementary dataset "Archetype: Voynich Palaeography", doi 10.5281/zenodo.18827108 (**not downloaded**). Companion site `https://bootloops.ai/voynich.pdf`.
  - `https://github.com/BootLoops-ai/bootloops` (depth-1 clone) → `external/bootloops-schwartz/repo/` (43 MB; MIT; Copyright 2026 Anthropic PBC; creator Matthew D. Schwartz; Zenodo doi 10.5281/zenodo.23164512; tag v1.0). `grep -ril voynich` returned **no matches**. **Voynich analysis code not found in repo.**
- **Zhang & Sheng 2026** (arXiv 2610.34499 v2). The paper says code "will be released with the published version". No official repo found. `github.com/kyrian20/voynich-autoexploration` (PRs #226, #228) is a partial unofficial reproduction (2 of 54 rows checked). Not cloned; not a substitute.
  - Table D.2 data sources: Sefaria, OpenITI, ganjoor-db, First1KGreek, syntacticus, UD Old French/Occitan, TrovaCor, GITenberg, Heimskringla, open-bibles, pceec2, and `github.com/danielgaskell/voynich`.
- Literature copy: `literature/pdfs/zhang_sheng_2026_arxiv2610.34499.pdf`, `literature/pdfs/schwartz_2026_how_voynich_was_written.pdf`.

## 7. Linnaeus, Species Plantarum — obtained

Project Gutenberg plain text; Gutenberg licence (public domain in the US; check local law). Raw in `external/linnaeus_species_plantarum/`. Normalised: Gutenberg START/END markers stripped; transcriber's notes removed; the Gutenberg credit paragraph at the top removed; the trailing editorial sections removed (from `addenda and corrigenda` on, covering the author's addenda, errata, the authors-and-texts index, and "Linnaeus's sources" with the licence footer); the inline `[[see errata]]` marker removed; bracket ligatures kept (e.g. `_l[oe]fl._`); species-name sidenotes kept as `[_name._]`; lowercased. Vol. IV-V uses `[saturn]`/`[jupiter]`/`[mars]`/`[sun]`/`[venus]` for planetary symbols, as the source does. The other volumes use Unicode symbols.

| Normalised file (`data/controls/`) | Raw source | Lines | Words | Bytes |
|---|---|---|---|---|
| `linnaeus_species_plantarum_I-III.txt` | gutenberg.org/files/20771/20771-0.txt (raw 228,684 B; UTF-8 BOM, CRLF) | 6,830 | 23,174 | 177,785 |
| `linnaeus_species_plantarum_IV-V.txt` | gutenberg.org/files/27049/27049-8.txt (raw 423,590 B; ISO-8859-1, CRLF) | 14,010 | 45,781 | 355,507 |
| `linnaeus_species_plantarum_VI-X.txt` | gutenberg.org/files/30104/30104-0.txt (raw 335,167 B; UTF-8, CRLF) | 11,242 | 37,919 | 288,864 |
| `linnaeus_species_plantarum_XI-XIII.txt` | gutenberg.org/cache/epub/31010/pg31010.txt (raw 271,899 B; UTF-8, CRLF) | 8,256 | 28,164 | 214,219 |

- Vol. 2 OCR (not downloaded): archive.org `mobot31753000802832`. Vol. 1 OCR: `archive.org/details/mobot31753000802824`. Both noisy.

## 8. Medieval Latin recipes — obtained

- *Liber de Coquina* (saec. XIV), Thomas Gloning (Giessen) digital transcription of the Mulon 1971 edition (pp. 396–420). Source: `https://www.uni-giessen.de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/tx/mul2-lib.htm` (HTTP 200, 176,361 B). Raw: `external/latin_recipes_coquina/mul2-lib.htm`. Also `mul1-tra.htm` (Tractatus, 152,297 B, HTTP 200, not normalised).
- Normalised: `data/controls/latin_medieval_liber_de_coquina.txt`, 1,569 lines, 9,919 words, 62,406 B. Extracted from the HTML `<main>` block. Mulon page markers `<<396>>`-style kept; lowercased.
- **Licence restriction:** scholarly, private and non-profit use only. The usage header inside the file must stay (`do not remove the header`).
- Rejected alternatives: vms-spatial `la_hildegard_physica`, `la_macer_milan1482`, `la_psapuleius1543` (not recipe collections; OCR-noisy; CR-only line endings).

## Files and final checks

- `data/controls/` normalised outputs (all UTF-8, non-empty):
  - `gibberish_gb2022/` (38 files)
  - `linnaeus_species_plantarum_{I-III,IV-V,VI-X,XI-XIII}.txt`
  - `latin_medieval_liber_de_coquina.txt`
  - `hamptonese_stamp_le.txt`
  - `rohonc_codex_rev2.5.txt`
  - `enochian_sloane3188_boxer.tsv`
  - `lingua_ignota_{A,B}_diplomatic_neal.tsv`
- Raw clones and downloads (in `external/`): `gaskell_bowern_2022/`, `voynich-units/` (pinned 66f8ada), `voynich-units-head/` (`git archive` of main 956a7c4), `voynichese-project/`, `voynich-spatial/` (`vms-spatial/`, `voynichviewer/`), `bootloops-schwartz/`, `glossolalia_osf/`, `linnaeus_species_plantarum/`, `latin_recipes_coquina/`, `hamptonese_stamp/`, `rohonc_codex/`, `enochian_boxer/`, `lingua_ignota_neal/`.
- Pre-existing `external/` clones (`naibbe`, `naibbe-zenodo`, `selfcitation`, `stolfi-grammar`, `v4j`) were not modified. Overlaps are noted above.
- Not touched: `analysis/`, `data/translit/`, `data/corpora/`, `literature/`.
- Spot check (first 3 lines of each normalised file) is recorded in the final report to Main.
