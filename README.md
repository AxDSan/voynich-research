# Voynich manuscript research

A statistical investigation of the text of the Voynich manuscript (Beinecke MS 408): how it was
written, and whether it can be a cipher or a language.

**Not deciphered.** The evidence points to text composed on the page by scribes following a
glyph-level habit, not copied or enciphered from a running text. The full argument, with methods,
corrections and open questions, is in [`REPORT.md`](REPORT.md).

![Summary of findings](analysis/figs/summary.png)

## Repository layout

| Path | Contents |
|---|---|
| [`REPORT.md`](REPORT.md) | The report |
| [`RESOURCES.md`](RESOURCES.md) | Index of every transliteration, scan, corpus, repository and paper used, with sources |
| [`analysis/`](analysis) | Analysis scripts, working notes (`NOTES.md`) and the internal review (`REVIEW.md`) |
| [`analysis/out/`](analysis/out) | Raw results of every script (JSON and captured stdout) and [`tables.md`](analysis/out/tables.md) |
| [`analysis/figs/`](analysis/figs) | Figures used in the report |
| [`review/`](review) | Independent re-computations written to check the analysis, one topic per `*.md` |
| [`literature/`](literature) | Literature surveys: provenance, statistics, claimed solutions, generative and cipher models |
| [`data/`](data) | Manifests and fetch scripts for the input data (the data itself is not included) |
| [`tools/`](tools) | Helpers: corpus normalisation, page-to-text fetch, self-citation generator settings |

Script families in `analysis/`:

| Prefix | Subject |
|---|---|
| `a*` | Text statistics: entropy, word structure, position, sections and scribes, word order, layout, word gaps |
| `b*` | Blind attacks on Naibbe-type ciphers and their application to Voynichese |
| `c*` | Homophonic substitution solving |
| `e*` | Ink, pen dips, medieval baselines, zodiac labels |
| `scratch_*` | Exploratory one-offs that print to stdout |
| `voynich.py`, `langs.py`, `gapdata.py`, `naibbe_tools.py` | Shared loaders and helpers |
| `tables.py`, `figs.py`, `render_summary.py` | Build `out/tables.md`, the figures and the summary image |

## Data

Third-party material is not redistributed: transliterations, page scans, comparison corpora,
cloned repositories and papers. `RESOURCES.md` gives the source of each and the path the scripts
expect it at (`data/`, `external/`, `literature/pdfs/`). The literature notes also cite local
download caches under `scratch/`, which are not included either.

`analysis/out/` holds the results computed from those sources, so the numbers in the report can
be checked against them without re-running anything.

## Reproducing

Python 3.12 or later.

```sh
pip install -r requirements.txt
```

1. Fetch the inputs listed in `RESOURCES.md` into `data/` and `external/`. At minimum the
   Zandbergen–Landini transliteration `data/translit/ZL3b-n.txt` from
   [voynich.nu](https://www.voynich.nu/data/); the `b*` scripts need
   `external/naibbe`, and the gap and ink scripts need `external/voynich-spatial/vms-spatial`
   (which provides the `vmsspatial` package) and the Beinecke scans.
2. Run any script from the repository root; paths are resolved relative to the repository.

   ```sh
   python analysis/a01_basic_stats.py
   python analysis/tables.py
   python analysis/figs.py
   ```

## Licence

Code is MIT. Text, tables and figures are CC BY 4.0. See [`LICENSE`](LICENSE).
The manuscript images in `analysis/figs/e2_*.png` are crops of scans published by the
Beinecke Rare Book & Manuscript Library, Yale University.
