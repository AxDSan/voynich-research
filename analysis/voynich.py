"""Voynich corpus loader: IVTFF 2.0 parser + glyph tokenisers + shared helpers.

All analysis scripts import from here so the corpus definition is identical everywhere.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRANSLIT = ROOT / "data" / "translit"
CORPORA = ROOT / "data" / "corpora"
OUT = ROOT / "analysis" / "out"
FIGS = ROOT / "analysis" / "figs"

ILLUSTRATION = {
    "A": "astronomical", "B": "biological", "C": "cosmological", "H": "herbal",
    "P": "pharmaceutical", "S": "stars", "T": "text", "Z": "zodiac",
}

PAGE_RE = re.compile(r"^<(f\w+)>\s*(?:<!(.*?)>)?")
LOCUS_RE = re.compile(r"^<(f\w+)\.(\d+),(.)(\w\w)(?:;(\w))?>\s*(.*)$")
VAR_RE = re.compile(r"\$(\w)=(\S)")
TAG_RE = re.compile(r"<@(\w)=(\S)>")
HIGH_RE = re.compile(r"@(\d{3});")
ALT_RE = re.compile(r"\[([^\]]*)\]")
LIG_RE = re.compile(r"\{([^}]*)\}")
COMMENT_RE = re.compile(r"<![^>]*>")

RARE = "*"  # placeholder for any extended-EVA (high-ASCII) glyph


@dataclass
class Locus:
    page: str
    num: int
    locator: str
    ltype: str               # e.g. P0, Pt, Ls, Cc, Ri
    quire: str
    illus: str               # one-letter illustration code
    lang: str                # Currier language A/B or '?'
    hand: str                # Fagin Davis scribe 1-5 or '?'
    chand: str               # Currier hand
    par_start: bool
    par_end: bool
    words: list[str]         # tokens (comma treated as space if uncertain_as_space)
    breaks: list[int] = field(default_factory=list)  # word indices preceded by a drawing break
    raw: str = ""
    bifolio: str = "?"       # bifolio number within quire (1 = outermost)
    fol: str = "?"           # folio letter within quire

    @property
    def generic(self) -> str:
        return self.ltype[0]

    @property
    def section(self) -> str:
        return section_of(self.page, self.illus)


def folio_number(page: str) -> int:
    m = re.match(r"f(\d+)", page)
    return int(m.group(1)) if m else 86  # 'fRos' = rosettes foldout (f85v/f86r)


def section_of(page: str, illus: str) -> str:
    """Conventional sections. Herbal is split A/B by language elsewhere; here by illustration type
    with the recipes/stars section (quire 20, f103-f116) separated from other text pages."""
    n = folio_number(page)
    if illus == "H":
        return "herbal"
    if illus == "P":
        return "pharma"
    if illus == "B":
        return "bio"
    if illus == "Z":
        return "zodiac"
    if illus in ("A", "C"):
        return "astro-cosmo"
    if illus == "S" or n >= 103:
        return "stars"
    return "text"


def clean_text(text: str, uncertain_as_space: bool = True) -> tuple[str, bool, bool]:
    """Return (dot-separated clean text, par_start, par_end).

    - first alternative of [a:b] readings is taken
    - ligature braces are dropped (inner glyphs kept)
    - extended EVA @nnn; -> RARE
    - <-> and <~> become word spaces marked with '|' kept adjacent to '.' for break tracking
    """
    par_start = "<%>" in text
    par_end = "<$>" in text
    text = text.replace("<%>", "").replace("<$>", "")
    text = COMMENT_RE.sub("", text)
    text = TAG_RE.sub("", text)
    text = text.replace("<->", ".|").replace("<~>", ".|")
    text = ALT_RE.sub(lambda m: m.group(1).split(":")[0], text)
    text = LIG_RE.sub(lambda m: m.group(1), text)
    text = HIGH_RE.sub(RARE, text)
    text = text.replace("'", "")  # EVA apostrophe (plume modifier) dropped: 97 tokens, merges 41 types
    text = text.replace(",", "." if uncertain_as_space else "")
    text = re.sub(r"\s+", "", text)
    text = text.lower()           # capitalised EVA only marks ligature connection
    return text, par_start, par_end


def parse_ivtff(path: str | Path, uncertain_as_space: bool = True,
                transcriber: str | None = None) -> list[Locus]:
    path = Path(path)
    loci: list[Locus] = []
    pagevars: dict[str, str] = {}
    tags: dict[str, str] = {}
    pending: str | None = None
    lines = path.read_text(encoding="latin-1").splitlines()
    buf: list[str] = []
    # join continuation lines (line ends with '/', next begins with '/')
    for ln in lines:
        if buf and ln.startswith("/"):
            buf[-1] = buf[-1].rstrip("/") + ln[1:]
        else:
            buf.append(ln)
    for ln in buf:
        if not ln or ln.startswith("#"):
            continue
        m = LOCUS_RE.match(ln)
        if m:
            page, num, locator, ltype, tr, text = m.groups()
            if transcriber is not None and tr is not None and tr != transcriber:
                continue
            for t in TAG_RE.finditer(text):
                tags[t.group(1)] = t.group(2)
            clean, ps, pe = clean_text(text, uncertain_as_space)
            words, breaks = [], []
            for tok in clean.split("."):
                brk = tok.startswith("|")
                tok = tok.replace("|", "")
                if not tok:
                    continue
                if brk:
                    breaks.append(len(words))
                words.append(tok)

            def var(k: str) -> str:
                v = tags.get(k, pagevars.get(k, "?"))
                return "?" if v == "@" else v

            loci.append(Locus(page, int(num), locator, ltype, pagevars.get("Q", "?"),
                              pagevars.get("I", "?"), var("L"), var("H"), var("C"),
                              ps, pe, words, breaks, text,
                              pagevars.get("B", "?"), pagevars.get("F", "?")))
            continue
        m = PAGE_RE.match(ln)
        if m:
            pagevars = dict(VAR_RE.findall(m.group(2) or ""))
            tags = {}
    return loci


def load(name: str = "ZL3b-n.txt", **kw) -> list[Locus]:
    return parse_ivtff(TRANSLIT / name, **kw)


# ---------------------------------------------------------------------------
# Glyph tokenisation.  EVA is stroke-based; several analyses need 'real' glyph units.
# ---------------------------------------------------------------------------
# Benched gallows and benches are single graphic units; i-sequences + final flourish
# are treated as single units in the Currier/CUVA view.
_CUVA_UNITS = [
    "cth", "ckh", "cph", "cfh", "ch", "sh",
    "iiin", "iin", "in", "iiir", "iir", "ir", "iiil", "iil", "il", "iiim", "iim", "im",
    "eee", "ee",
]
_CUVA_RE = re.compile("|".join(_CUVA_UNITS) + "|.")
_BENCH_RE = re.compile("cth|ckh|cph|cfh|ch|sh|.")

# single-codepoint aliases so that tokenised words can still be handled as strings
ALIAS = {
    "cth": "T", "ckh": "K", "cph": "P", "cfh": "F", "ch": "C", "sh": "S",
    "iiin": "W", "iin": "M", "in": "N", "iiir": "3", "iir": "2", "ir": "1",
    "iiil": "6", "iil": "5", "il": "4", "iiim": "9", "iim": "8", "im": "7",
    "eee": "U", "ee": "E",
}
UNALIAS = {v: k for k, v in ALIAS.items()}


def glyphs(word: str, scheme: str = "eva") -> list[str]:
    if scheme == "eva":
        return list(word)
    if scheme == "bench":      # only benches / benched gallows merged
        return _BENCH_RE.findall(word)
    if scheme == "cuva":       # benches + i-sequences + e-sequences merged
        return _CUVA_RE.findall(word)
    raise ValueError(scheme)


def recode(word: str, scheme: str) -> str:
    """Word re-expressed with one codepoint per glyph unit under `scheme`."""
    return "".join(ALIAS.get(g, g) for g in glyphs(word, scheme))


def decode(word: str) -> str:
    return "".join(UNALIAS.get(c, c) for c in word)


# ---------------------------------------------------------------------------
# Convenience views
# ---------------------------------------------------------------------------
def is_clean(word: str) -> bool:
    return "?" not in word and RARE not in word


def paragraph_loci(loci: list[Locus]) -> list[Locus]:
    return [l for l in loci if l.generic == "P"]


def label_loci(loci: list[Locus]) -> list[Locus]:
    return [l for l in loci if l.generic == "L" and l.ltype != "Lx"]


def words_of(loci: list[Locus], clean: bool = True) -> list[str]:
    return [w for l in loci for w in l.words if (is_clean(w) or not clean)]


def paragraphs(loci: list[Locus]) -> list[list[Locus]]:
    """Group P-type loci into paragraphs using <%> / <$> markers (per page)."""
    paras, cur, page = [], [], None
    for l in loci:
        if l.generic != "P":
            continue
        if l.page != page or l.par_start:
            if cur:
                paras.append(cur)
            cur, page = [], l.page
        cur.append(l)
        if l.par_end:
            paras.append(cur)
            cur = []
    if cur:
        paras.append(cur)
    return paras


# ---------------------------------------------------------------------------
# Information-theory helpers
# ---------------------------------------------------------------------------
def entropy(counter: Counter) -> float:
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values() if c)


def char_entropies(text: str, kmax: int = 3) -> list[float]:
    """Block entropies -> conditional entropies h1..hk (plug-in estimator) on a string."""
    H = [0.0]
    for k in range(1, kmax + 1):
        H.append(entropy(Counter(text[i:i + k] for i in range(len(text) - k + 1))))
    return [H[k] - H[k - 1] for k in range(1, kmax + 1)]


def load_norm_corpus(name: str, limit: int | None = None) -> str:
    """Read a normalised comparison corpus (lowercase letters + single spaces)."""
    p = CORPORA / "norm" / name
    t = p.read_text(encoding="utf-8")
    t = re.sub(r"\s+", " ", t).strip()
    return t[:limit] if limit else t


def reference_corpora(min_words: int = 30000, synthetic: bool = True):
    """Yield (name, words) for synthetic Voynich-like texts and natural-language corpora.

    Natural texts are read from data/corpora/norm (curated set) and data/corpora_quick; the
    first 10% of each natural text is skipped (front matter)."""
    if synthetic:
        for p in sorted((ROOT / "data" / "synthetic").glob("*.txt")):
            yield "SYN-" + p.stem, p.read_text(encoding="utf-8").split()
    seen = set()
    for d in (CORPORA / "norm", ROOT / "data" / "corpora_quick"):
        if not d.exists():
            continue
        for p in sorted(d.rglob("*.txt")):
            if p.stem in seen:
                continue
            ws = p.read_text(encoding="utf-8").split()
            if len(ws) < min_words:
                continue
            seen.add(p.stem)
            yield p.stem, ws[len(ws) // 10:]
