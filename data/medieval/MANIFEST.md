# Medieval / handwritten word-box datasets

Purpose: control for the Voynich word-gap measurement. Each dataset gives, per word, transcription and pixel box in reading order.

Common format of `words.jsonl` (one JSON object per line):
`page, line, idx, text, [norm], x0, y0, x1, y1` (reading order; `line` 0-based within page; `idx` 0-based within line; coords in pixels of the page image, origin top-left).

Tiers: **A** = medieval book hand, 9th–15th c., running text, ≥3,000 word boxes. **B** = line-level only (no word boxes; not converted). Non-medieval controls are marked as such.

## Summary

| Dataset | Dir | Tier | Words with box | Lines | Pages/MSS | Status |
|---|---|---|---|---|---|---|
| ORIFLAMMS PsautierIMS (Psalm 101, 48 MSS) | `oriflamms_psautier_ims/` | A | **13,481** (of 15,477 in source) | 2,849 | 169 page keys, 48 MSS | converted |
| GW 20p Wannon letters (18th c., non-medieval control) | `gw_20p_wannot/` | control (not medieval) | 4,860 | 657 | 20 | converted |

## 1. ORIFLAMMS PsautierIMS — Tier A (primary)

- **Source**: Zenodo record 6507973, `PsautierIMS.zip` (332,987,002 B). ORIFLAMMS project; word alignment corrected by D. Stutzmann. Downloaded and extracted; the used file is `src/texts/PsautierIMS-w-merged.xml` (46 MB) plus `src/texts/abbreviations.dtd`.
- **Licence**: CC-BY-4.0.
- **Content**: Latin Psalm 101 (Vulgate) copied in 48 manuscripts, 11th–15th c., as TEI `<TEI>` elements. Shelfmarks, repositories and per-MS word counts are in `oriflamms_psautier_ims/manuscripts.json` (field `idno`, `msIdentifier`, `words_in_source`, `words_with_box`).
- **Output**: `oriflamms_psautier_ims/words.jsonl` (13,481 rows) and `manuscripts.json`.
- **Coordinate frame**: `<zone type="word" ulx uly lrx lry>` pixel coordinates of the page image named by `<pb facs>`. Box = zone polygon bounding box (`ulx,uly` → `x0,y0`; `lrx,lry` → `x1,y1`). No rescaling.
- **Page key**: stem of the `<pb facs>` image name; when `facs` is absent (44 of 175 `<pb>`), the `<pb xml:id>` is used. Pages are unique within a manuscript; `ms` disambiguates.
- **`ms`**: `m01`…`m48`, document order of the `<TEI>` elements (see manuscripts.json).
- **`text`** (diplomatic): the `<abbr>` reading of each `<choice>`. Abbreviation marks kept as Unicode (e.g. combining tilde U+0303 in `or̃oem`) or as PUA characters from the source DTD (e.g. `quacũq\uf1ac`). No whitespace.
- **`norm`** (expanded): `<expan>` reading of each `<choice>`, combining marks and PUA glyphs removed, lowercase, letters only. Example: `or̃oem` → `orationem`, `fenũ` → `fenum`, `sic̃` → `sicut`. This differs from the usual "norm = stripped text" rule because expansion is the point here.
- **Word/line division**: taken from the source (`<w>` = word, `<lb>` = line). `line` = running `<lb>` index within the page (includes `break="no"` line breaks).

### Counts

- Source `<w>` elements: 15,477. Written with box: **13,481**.
- Dropped: 1,996 `<w>` with no usable word box (documented below). Not interpolated.
  - ~932 are words split by a line break (`<lb break="no">`). The source gives them only line-level zones (`<seg facs="#zone-line_…">`), so no word box exists. None of them were written, hence `split` never appears in the output.
  - 24 reference an empty word zone (no coordinates in source; 37 such zones in total).
  - The remainder reference zone ids that are not defined anywhere in the facsimile.
- Per MS: 315–332 source words each. Boxed: 41 of 48 MSS have ≥90% of their words boxed; four are low: m27 (104/322), m38 (71/323), m44 (70/320), m45 (73/321). Per-MS figures in `manuscripts.json`.

### Caveats

1. **Box geometry is a segmentation partition, not ink extent.** Median gap between consecutive word boxes in a line is 1 px (p95 18 px; 6 of 10,632 pairs overlap by up to 104 px). The physical white space between words is therefore *not* measured here. Do not use `x0[i+1]-x1[i]` as the physical gap without checking this is what the study needs.
2. Words with box are a subset of the text. Dropped words break adjacency; consecutive words in the output may not be consecutive in the manuscript (the drop is at specific positions, not uniform).
3. Psalm 101 is short (~320 words per MS), so each manuscript contributes ~300 boxed words; the dataset is many short copies, not one long text.
4. `text` contains PUA characters (e.g. U+F1AC, U+F1A7, U+E8B3) for abbreviation marks that have no Unicode equivalent; they are preserved as-is.
5. Entities: 701 `&name;` entities are expanded from `abbreviations.dtd` before parsing. The merged file has duplicate `xml:id` values; they are renamed to `xid` before parsing (recover-mode parsing otherwise silently dropped zones). This does not change the data.

## 2. GW 20p Wannon letters — non-medieval control

- **Source**: 20 pages of 18th-century American handwritten letters (per the source files), with word boxes (manual correction) and line boxes (automatic). Files: `gw_20p_wannot.tgz` (61 MB) extracted to `gw_20p_wannot/`. Source format: `x1 x2 y1 y2 liney1 liney2`, relative coordinates in [0,1] of the page; converted to pixels using the TIF size (PIL).
- **Output**: `gw_20p_wannot/words.jsonl` — 4,860 words, 20 pages, 657 lines (max 13 words/line), 0 x-order violations within a line. No `norm` (no special tokens in the transcription).
- **Caveat**: not medieval; not a book hand; word boxes manually corrected on downscaled images. Use only as a non-medieval handwriting baseline.

## Rejected / not converted

| Candidate | Reason |
|---|---|
| Flos unde Blankeflos (Zenodo 14869908; Stockholm KB Vu 73 (S) downloaded and inspected; Berlin SPK mgo 186 (B) downloaded, not inspected) | Tier B at most. ALTO `<String>` = one per `<TextLine>` (1,367 / 1,367 for S), i.e. line-level only; text is raw Transkribus HTR output. Not converted. |
| ORIFLAMMS Fontenay charters (Zenodo 6507963; zip downloaded) | Word zones present (22,792) and word text in `texts/Fontenay-w.xml` (19,842 `<w>`), but these are documentary charters in a charter hand, not a book hand. Link zone↔text not verified. Not converted; a documentary alternative if the book-hand criterion is relaxed. |
| ORIFLAMMS Dated-and-Datable (Zenodo 6507965; zip downloaded) | Contains date/weight-map oridata only: 0 word zones, 0 lines, 0 transcribed words. Rejected. |
| HOME-Alcar (Zenodo 5600884) | Line-level charters (Tier B). README read; `Database.zip` (684 MB) not downloaded. |
| MMDC catalogue (Zenodo 19330107) | Catalogue metadata, no word boxes. |
| Paper + PDF/XML (Zenodo 18696365) | Paper, no word boxes. |
| DIVA-HisDB (Zenodo 19127869) | Layout/line pixel labels, no word transcription. |
| HTR model only (Zenodo 7516057) | Model, not data. |
| ICFHR 2016 Ratsprotokolle (Zenodo 1297399) | Line-level PAGE. |
| IAM-HistDB Saint Gall / Parzival / GW (fki.tic.heia-fr.ch) | Site unreachable (HTTP 000) and login-gated; no open mirror found on Zenodo, GitHub or HuggingFace. |
| CATMuS Medieval (Zenodo 21488839), HTR-United cremma-medieval (5617465), CREMMA Medieval (7506657), 7631619, 6669508, TranscriboQuest 2025 (17093528, CC-BY-NC-SA-4.0) | Not inspected in detail; line-level transcription corpora by their description. Not converted. |

## Disk

`data/medieval/` ≈ 1.5 GB total (PsautierIMS 770 MB incl. `src/` and zip; GW 188 MB; Dated 286 MB; Fontenay 101 MB; Flos 100 MB). Below the 8 GB limit.

## Reproduction

```
data/medieval/oriflamms_psautier_ims/convert.py   # reads src/texts/*, writes words.jsonl + manuscripts.json
data/medieval/gw_20p_wannot/convert.py            # reads extracted GW files, writes words.jsonl
```
