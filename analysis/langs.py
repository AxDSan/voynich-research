"""Language resources for the decipherment attacks: normalised texts and letter bigram models
from the Gaskell & Bowern (2022) comparison corpus (external/gaskell_bowern_2022/meaningful).

Normalisation: NFD, combining marks dropped (this strips Latin diacritics, Greek accents, Hebrew
and Arabic vowel points), lowercase, letters only; words separated by single spaces; one source
line per line.  The alphabet of a language = letters covering 99.9% of its letter tokens.
"""
from __future__ import annotations

import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GB = ROOT / "external" / "gaskell_bowern_2022" / "meaningful" / "texts"

# name -> file stem (within GB)
LANGS = {
    "latin_vulgate": "Historical - Latin - Literary - NT (Vulgate)",
    "latin_pliny": "Historical - Latin - Technical - Pliny's Natural History",
    "latin_abbrev": "Historical - Latin (Abbreviated) - Technical - Pliny's Natural History",
    "italian": "Historical - Italian - Literary - NT - Diodati",
    "italian_tech": "Historical - Italian - Technical - Della Pittura",
    "spanish": "Historical - Spanish - Technical - De Materia Medica",
    "portuguese": "Historical - Portuguese - Technical - Coloquios dos simples",
    "french": "Historical - French - Literary - NT - Martin",
    "german": "Historical - German - Technical - German Herbarium",
    "german_luther": "Historical - German - Literary - NT - Luther",
    "flemish": "Historical - Flemish - Technical - Cruydeboeck",
    "english": "Historical - English - Literary - NT (KJV)",
    "anglo_saxon": "Historical - Anglo-Saxon - Technical - Leechbook",
    "greek": "Historical - Greek - Literary - NT - Textus Receptus",
    "russian_ocs": "Historical - Russian - Literary - NT - Codex Marianus",
    "arabic": "Historical - Arabic - Technical - Avicenna",
    "arabic_quran": "Historical - Arabic - Literary - Quran",
    "hebrew": "Modern - Hebrew - Literary - NT",
    "sanskrit": "Historical - Sanskrit - Technical - Charaka Samhita",
    "turkish": "Modern - Turkish - Literary - NT",
    "nahuatl": "Historical - Nahuatl - Technical - Florentine Codex",
    "mayan": "Historical - Mayan (Kaqchikel) - Literary - Annals of the Cakchiquels",
    "pinyin": "Modern - Chinese (Pinyin) - Literary - NT - Matthew",
    "swahili": "Modern - Swahili - Literary - NT",
    "tagalog": "Modern - Tagalog - Literary - NT - Ang Dating Biblia",
    "maori": "Modern - Maori - Literary - NT",
    "esperanto": "Conlangs - Esperanto - Literary - NT",
}


def norm_line(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    out = []
    for c in s:
        if c.isalpha():
            out.append(c)
        elif out and out[-1] != " ":
            out.append(" ")
    return "".join(out).strip()


@lru_cache(maxsize=None)
def load(name: str, max_chars: int = 1_500_000) -> list[str]:
    """Normalised lines (words separated by spaces)."""
    p = GB / (LANGS[name] + ".txt")
    raw = p.read_text(encoding="utf-8", errors="ignore")[:max_chars]
    lines = [norm_line(ln) for ln in raw.splitlines()]
    lines = [ln for ln in lines if ln]
    # some files are one giant line: re-cut into ~12-word lines
    if lines and sum(len(ln) for ln in lines) / len(lines) > 400:
        ws = " ".join(lines).split()
        lines = [" ".join(ws[i:i + 12]) for i in range(0, len(ws), 12)]
    return lines


@lru_cache(maxsize=None)
def alphabet(name: str, coverage: float = 0.999) -> str:
    cnt = Counter(c for ln in load(name) for c in ln if c != " ")
    tot = sum(cnt.values())
    acc, keep = 0, []
    for c, n in cnt.most_common():
        keep.append(c)
        acc += n
        if acc / tot >= coverage:
            break
    return "".join(sorted(keep))


def words(name: str) -> list[str]:
    return [w for ln in load(name) for w in ln.split()]


if __name__ == "__main__":
    for k in LANGS:
        try:
            ls = load(k)
            a = alphabet(k)
            print(f"{k:16s} lines={len(ls):6d} words={sum(len(l.split()) for l in ls):7d} K={len(a):2d} {a}  | {ls[len(ls)//2][:70]}")
        except FileNotFoundError as e:
            print(k, "MISSING", e)
