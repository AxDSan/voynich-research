# Voynich investigation: resource index

Everything below was downloaded or generated into this folder on 2026-11-09/10. Paths are relative to the
folder root. Licences are those of the original sources; nothing here is redistributed.

## 1. Transliterations of the manuscript text (`data/translit/`)

| File | What | Source |
|---|---|---|
| `ZL3b-n.txt` | Zandbergen–Landini transliteration, IVTFF 2.0, v3b (13 May 2025). Primary corpus of this study: 5,385 loci, 227 pages, 39,026 tokens | voynich.nu/data/ |
| `ZL_ivtff_2b.txt` | previous ZL version (IVTFF 1.7) | voynich.nu/data/previous/ |
| `IT2a-n.txt`, `VT0e-n.txt` | Takahashi transliteration (interlinear copy; voynichese.com copy) | voynich.nu |
| `GC2a-n.txt`, `voyn_101.txt` | Glen Claston "v101" transliteration (IVTFF and original) | voynich.nu |
| `FG2a-n.txt`, `FSG.txt` | Friedman First Study Group transliteration (1940s) | voynich.nu |
| `CD2a-n.txt`, `voynich_orig.txt` | Currier / D'Imperio transliteration (1970s) | voynich.nu |
| `RF1b-e.txt`, `RF1b-er.txt`, `RF1b.txt` | Zandbergen's "reference" transliteration (Eva full/basic, STA1) | voynich.nu |
| `LSI_ivtff_0d.txt` | Landini–Stolfi interlinear file | voynich.nu |
| `IVTFF_format.pdf`, `STA1_def.pdf` | format and alphabet definitions | voynich.nu |

## 2. Page images and geometry

| Path | What |
|---|---|
| `data/images/*.jpg` | one colour image per page (voynichese.com "glance/large" derivatives of the Beinecke scans); `fetch_images.sh` re-downloads |
| `external/voynich-spatial/vms-spatial/` | eo777/vms-spatial (Nov 2026): every ZL token linked to the Voynichese Project word rectangle (`data/manuscript/spatial_review.json.gz`), ink extents measured on the Beinecke scans (`ink_measures.json.gz`), baselines, page warp, physical map |
| `data/beinecke_scans/beinecke/*.jpg` | 204 full-resolution Beinecke scans (729 MB), fetched from Yale's IIIF server with `vmsspatial fetch-images` (set `VMS_SPATIAL_IMAGES` to this folder); used for the ink measurements of experiment E2 |
| `external/voynich-spatial/voynichviewer/` | writtenbyalina/voynichviewer (homography-fitted boxes; no licence stated) |
| `external/voynichese-project/` | voynichese project stub (README only) |

## 3. Comparison texts

| Path | What |
|---|---|
| `external/gaskell_bowern_2022/` | Gaskell & Bowern 2022 data: 38 transcribed samples of human-written gibberish (`unzipped_txt/`), 71 meaningful texts in ~35 natural and constructed languages (`meaningful/texts/`), metrics |
| `data/controls/gibberish_gb2022/` | the gibberish samples, normalised (one file per writer) |
| `data/controls/` | Linnaeus *Species Plantarum* (4 files), *Liber de Coquina*, Hamptonese, Rohonc codex (glyph level), Enochian (Sloane 3188), Hildegard's Lingua Ignota (2 word lists); see `data/controls/MANIFEST.md` |
| `data/corpora_quick/` | Latin (Caesar), Italian (Dante), English (KJV), Spanish (Quijote), German (Faust), French (Hugo), Finnish (Kalevala), normalised; `tools/quick_corpora.py` |
| `data/corpora/` | Pliny NH XX–XXVII and Macer *De viribus herbarum* (Latin), raw and normalised; the wider build in `fetch_corpora.py` was throttled by Wikimedia (HTTP 429) and is listed as failed in `data/corpora/MANIFEST.md` |
| `data/synthetic/naibbe_nathist.txt` | Greshko's published Naibbe ciphertext of Pliny NH 16 |
| `data/synthetic/selfcitation_timm.txt` | 37.9k words generated with Timm & Schinner's own `text-generator.jar` (4,200 lines, default seed) |
| `external/glossolalia_osf/` | Link & Tomaschek glossolalia study files (acoustic data; no transcripts exist publicly) |
| `data/medieval/oriflamms_psautier_ims/` | ORIFLAMMS PsautierIMS (Zenodo 6507973, CC-BY-4.0): Psalm 101 in 48 Latin manuscripts of the 11th–15th c.; page images, word zones, transcription with abbreviations, and the project's own measurements of every inter-word space (`src/Word-Spacing/`); the data behind Stutzmann 2020 |
| `data/medieval/gw_20p_wannot/` | George Washington letterbook, 20 pages with word boxes and transcription (Lavrenko, Rath & Manmatha 2004; UMass CIIR; research use only, not to be redistributed) |
| `data/medieval/MANIFEST.md` | what was obtained, how it was converted, and the candidates rejected (line-level only, behind a login, no transcription) |

## 4. Code and data of other studies (`external/`)

| Path | What | Pin |
|---|---|---|
| `naibbe/`, `naibbe-zenodo/` | Greshko 2025, Naibbe cipher: tables, encoder, ciphertexts, supplement | `5145f526` |
| `selfcitation/` | Timm & Schinner self-citation text generator (jar + source) | `a6ede220` |
| `voynich-units/`, `voynich-units-head/` | Rozanova & Temerev 2026 analysis archive (controls, drivers) | `66f8ada`, HEAD `956a7c4` |
| `v4j/` | Zattera's v4j (slot grammar, word-model evaluator); `docs/` and `.git` removed to save 4.3 GB, see `v4j_COMMIT.txt` | `dd061388` |
| `stolfi-grammar/` | Stolfi's word grammar files (Wayback copies) | n/a |
| `bootloops-schwartz/` | BootLoops repository referenced by Schwartz 2026 (contains no Voynich analysis code) | n/a |
| `enochian_boxer/`, `hamptonese_stamp/`, `lingua_ignota_neal/`, `rohonc_codex/`, `linnaeus_species_plantarum/`, `latin_recipes_coquina/` | raw downloads behind `data/controls/` | n/a |

## 5. Literature (`literature/`)

| File | Content |
|---|---|
| `01_physical_provenance.md` | radiocarbon, materials, codicology, scribes, provenance, marginalia, iconography, forgery hypotheses; every claim sourced and graded |
| `02_statistical_linguistic.md` | per-study survey of quantitative work 1944–Nov 2026, with a 20-item checklist of reference values and open disagreements |
| `03_claimed_solutions.md` | 53 claimed decipherments/theories 1912–2026, 16 detailed entries with mapping tables where published, pattern-of-failure analysis, acceptance criteria |
| `04_generative_and_cipher_models.md` | implementable specifications: Naibbe, self-citation, table-and-grille, word grammars (Stolfi, Zattera state machine), 15th-century cipher practice |
| `pdfs/` | 49 PDFs (D'Imperio 1978, Currier, Reddy & Knight 2011, Montemurro & Zanette 2013, Amancio 2013, Hauer & Kondrak 2016, Davis 2020, Timm & Schinner 2020/2023, Lindemann & Bowern, Bowern & Lindemann 2021, CEUR-WS 3313 (Malta 2022) papers, McCrone 2009, Greshko supplement, Parisel 2025/2026, Rozanova & Temerev 2026, Schwartz 2026, Zhang & Sheng 2026, Turenne 2026, ...) |
| `txt/` | plain-text extractions of the 2025–2026 papers used most (Schwartz, Zhang & Sheng, Rozanova & Temerev, Parisel, Turenne, Timm & Schinner 2023, Zattera, Feaster, Smith & Ponzi) |

## 6. This study (`analysis/`)

| Script | Purpose | Output (`analysis/out/`) |
|---|---|---|
| `voynich.py` | IVTFF 2.0 parser, glyph tokenisers (EVA / bench / CUVA), corpus views | n/a |
| `a00_overview.py` | corpus inventory by section, language, scribe | stdout |
| `a01_basic_stats.py` | entropies, word statistics vs languages and generators | `a01_basic_stats.json` |
| `a02_word_structure.py` | positional glyph profile, Markov word model | `a02_word_structure.json` |
| `a03_positional.py`, `a12_layout_layer.py`, `a12b_block_initial_prefix.py` | line / paragraph position effects; extra first glyph at line starts | `a03_positional.json`, `a12_layout_layer.json`, `a12b_block_initial_prefix.json` |
| `a04_sections_scribes.py` | A/B clustering, PERMANOVA, continuum | `a04_sections_scribes.json` |
| `a05_word_order.py`, `a09_charlm_order.py`, `a09b_interior.py` | word-order information (word level, glyph level) | `a05_*.json`, `a09*.json` |
| `a06_bifolio_order.py` | bifolio as production unit | `a06_bifolio.json` |
| `a07_labels.py`, `a11_plant_crossref.py` | labels; herbal/pharma same-plant test | `a07_labels.json`, `a11_plant_crossref.json` |
| `a08_boundary.py`, `a13_edge_classes.py` | anatomy of the edge-glyph coupling | `a08_boundary.json`, `a13_edge_classes.json` |
| `a10_vertical_copy.py`, `a10b_vertical_control.py`, `a18_gap_copy.py` | copying from the line above; copy rate vs gap | `a10*.json` |
| `a15_gibberish_edge.py`, `a15b_per_writer.py` | edge coupling in human gibberish vs Voynich vs prose (pooled; per writer) | `a15_gibberish_edge.json`, `a15b_per_writer.json` |
| `gapdata.py`, `a16_gap_coupling.py`, `a16b_gap_residual.py`, `a16c_gap_levels.py`, `a16d_gap_bootstrap.py`, `a16e_ink_gap.py`, `a16f_split_words.py`, `a17_gap_retokenize.py` | edge coupling vs physical gap; re-tokenisation by gap | `a16*.json`, `a17_gap_retokenize.json` |
| `a19_intrusion.py`, `a19b_intrusion_initials.py` | word pairs separated by a drawing | `a19_intrusion.json`, `a19b_intrusion_initials.json` |
| `naibbe_tools.py`, `b1_segment.py`, `b1_em.py`, `b1_naibbe_blind.py` | blind attack on Naibbe-family ciphers | `b1_naibbe_blind.json` (`b1_naibbe_blind_prereview.json` = run before the review fixes) |
| `b2_power.py`, `b3_affix_mi.py`, `b4_multilang.py`, `b5_variants.py`, `b6_chained.py`, `b6b_chained_surrogate.py`, `b7_per_scribe.py` | power, model-free signature, 20 languages, variants, chained cipher (and its surrogate control), per scribe | `b2_power.json`, `b3_affix_mi.json`, `b4_multilang*.json`, `b5_variants.json`, `b6_chained.json`, `b6b_chained_surrogate.json`, `b7_per_scribe.json` |
| `b8_trigram.py`, `b8b_trigram_extra.py`, `b9_edge_surrogate.py` | trigram-model attack; vowelless plaintext; content-free surrogate with edge coupling | `b8_trigram_*.json`, `b8b_*.json`, `b9_edge_surrogate.json` |
| `langs.py` | language models from the Gaskell & Bowern comparison corpus | n/a |
| `c1_glyph_substitution.py`, `c1b_surrogate_spread.py` | glyph-level homophonic substitution attack with dictionary acceptance test; spread over further surrogates | `c1_glyph_substitution.json`, `c1b_surrogate_spread_*.json` |
| `scratch_*.py` | exploratory one-offs that print to stdout; `scratch_linebreak.py` (coupling across line breaks), `scratch_pairs.py` (frequent pairs, repeats), `scratch_labels_xref.py` (pharma labels on herbal pages), `scratch_cv*.py` (class alternation) back numbers quoted in the report | stdout |
| `e1_medieval_baseline.py`, `e1b_psalter_dips.py` | E1: link between words by gap in real handwriting (Psalm 101 in 48 manuscripts; English letterbook) against Voynichese; ink steps in the psalters | `e1_medieval_baseline.json`, `e1b_psalter_dips.json`, `e1b_psalter_darkness.json` |
| `e2a_ink_darkness.py`, `e2b_pen_dips.py`, `e2c_dip_gallery.py` | E2: ink contrast per word on the Beinecke scans; pen dips and the link between words; contact sheets of detected dips | `e2_ink_darkness.json.gz`, `e2b_pen_dips_ink_core.json`, `figs/e2_dips_*.png`, `figs/e2_drops_strongest.png` |
| `e3_decay_law.py`, `e6_link_strength.py` | E3/E6: does the association change with the gap once the first-glyph mix is allowed to; strength of the link by physical context with the glyph mix held out | `e3_decay_law.json`, `e6_link_strength.json` |
| `e4_zodiac_rings.py` | E4: zodiac labels tested for an ordinal or calendar sequence, with numeral controls | `e4_zodiac_rings.json` |
| `e5_edge_alternation.py` | E5: how far into the next word the link reaches; prefix alternation against word choice | `e5_edge_alternation.json` |
| `figs.py`, `tables.py` | figures and tables for the report | `analysis/figs/*.png`, `analysis/out/tables.md` |
| `NOTES.md`, `REVIEW.md` | working notes with corrections; independent code review (scripts in `review/`) | n/a |

Environment: `uv venv .venv --python 3.12` then
`uv pip install --python .venv/bin/python numpy scipy scikit-learn matplotlib pandas requests beautifulsoup4 lxml hmmlearn networkx tqdm opencv-python-headless scikit-image Pillow openpyxl`.
Run any script from `analysis/` with `../.venv/bin/python <script>.py`.
