#!/usr/bin/env python3
"""Fetch and build the Voynich comparison corpora under data/corpora/.

Run:  .venv/bin/python data/corpora/fetch_corpora.py [--refresh] [--only CODE ...]

Outputs (all UTF-8, LF):
  data/corpora/<code>.txt                  original orthography, one paragraph/verse/line per row
  data/corpora/norm/<code>.txt             lowercase, letters only, single spaces, one row per source row
  data/corpora/norm/<code>_translit.txt    Hebrew / Arabic consonantal romanisation (letters only)
  data/corpora/bible/genesis_<lang>.txt    Genesis parallels (bible-corpus + historical editions)
  data/corpora/special/<name>.txt          lingua ignota, Enochian
  data/corpora/MANIFEST.md                 provenance, licences, statistics, failures (full run only)

Raw downloads are cached in data/corpora/.raw/ (delete it or pass --refresh to refetch).
Wikimedia requests are sequential with a 1 s pause and the project User-Agent.
Requires: requests, beautifulsoup4, lxml.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import time
import unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from lxml import etree

ROOT = Path(__file__).resolve().parents[2]
CORP = ROOT / "data" / "corpora"
RAW = CORP / ".raw"
CAP = 1_200_000  # max characters per corpus file (truncated at a row boundary)
TARGET = 200_000  # minimum characters per language corpus (flagged in MANIFEST if below)
UA_WIKI = "VoynichCorpusResearch/1.0 (academic corpus building) python-requests"
UA_WEB = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
PACE = 2.0
GH_BIBLE = "https://raw.githubusercontent.com/christos-c/bible-corpus/master/bibles/"
_last = [0.0]
_session = requests.Session()
REFRESH = False


class NoData(RuntimeError):
    """Source reachable but contains no usable text for this entry."""


def log(msg: str) -> None:
    print(msg, flush=True)


# ---------------------------------------------------------------- HTTP

def fetch(url: str, *, cache: str, ua: str = UA_WEB, timeout: int = 120) -> bytes:
    """GET with on-disk cache and pacing. 404 fails immediately; 429/5xx retried."""
    path = RAW / cache
    if path.exists() and not REFRESH:
        return path.read_bytes()
    last = None
    for attempt in range(6):
        gap = PACE - (time.time() - _last[0])
        if gap > 0:
            time.sleep(gap)
        _last[0] = time.time()
        try:
            r = _session.get(
                url,
                headers={"User-Agent": ua, "Accept": "text/html,application/json,*/*;q=0.8",
                         "Accept-Language": "en-US,en;q=0.5"},
                timeout=timeout,
            )
        except requests.RequestException as exc:
            last = exc
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code == 404:
            raise RuntimeError(f"HTTP 404 for {url}")
        if r.status_code in (429, 500, 502, 503, 504):
            last = f"HTTP {r.status_code}"
            wait = int(r.headers.get("Retry-After", 0) or 0) or 60 * (attempt + 1)
            log(f"  HTTP {r.status_code} for {url[:90]}; sleeping {wait}s")
            time.sleep(wait)
            continue
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code} for {url}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(r.content)
        return r.content
    raise RuntimeError(f"GET failed after retries: {url} ({last})")


# ---------------------------------------------------------------- Wikisource

def ws_json(dom: str, **params) -> dict:
    q = urllib.parse.urlencode({"format": "json", "formatversion": "2", **params})
    url = f"https://{dom}.wikisource.org/w/api.php?{q}"
    key = f"ws/{dom}/{hashlib.sha1(url.encode()).hexdigest()}.json"
    data = json.loads(fetch(url, cache=key, ua=UA_WIKI))
    if "error" in data:
        raise RuntimeError(f"{dom}.wikisource API error: {data['error'].get('info', data['error'])}")
    return data


def natural_key(s: str):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", s)]


def ws_titles(dom: str, prefix: str) -> list[str]:
    titles, cont = [], {}
    while True:
        d = ws_json(dom, action="query", list="allpages", apprefix=prefix, apnamespace=0,
                    aplimit=500, **cont)
        titles += [p["title"] for p in d["query"]["allpages"]]
        if "continue" not in d:
            break
        cont = {"apcontinue": d["continue"]["apcontinue"]}
    return titles


def ws_leaves(dom: str, root: str, *, strict: bool = True) -> list[str]:
    """Leaf pages under `root` (root itself if it has no subpages).

    strict=True: only `root` and `root/...` titles; index pages (those with children) are dropped.
    strict=False: every title with the literal prefix `root` (for 'Title: Part' naming).
    """
    found = set(ws_titles(dom, root))
    if strict:
        found = {t for t in found if t == root or t.startswith(root + "/")}
        leaves = [t for t in found if not any(o.startswith(t + "/") for o in found)]
    else:
        leaves = list(found)
    if not leaves:
        raise NoData(f"no {dom}.wikisource pages under {root!r}")
    return sorted(leaves, key=natural_key)


REMOVE_SEL = ["sup", "style", "script", "noscript", "table", "nav", "header", "footer",
              ".mw-editsection", ".noprint", ".catlinks", ".printfooter", ".navbox",
              ".mw-empty-elt", "#toc", ".ws-noexport", ".prp-pagequality",
              ".mw-references-wrap", "ol.references", ".reference", ".mw-cite-backlink",
              "[role=navigation]", ".ws-summary", ".ws-header", ".ws-footer"]
BLOCK_TAGS = ["p", "div", "li", "dd", "dt", "h1", "h2", "h3", "h4", "h5", "h6",
              "section", "blockquote", "dl", "ul", "ol", "tr", "center"]


def ws_lines(dom: str, title: str) -> list[str]:
    d = ws_json(dom, action="parse", page=title, prop="text", disabletoc="1", redirects="1")
    soup = BeautifulSoup(d["parse"]["text"], "lxml")
    for sel in REMOVE_SEL:
        for el in soup.select(sel):
            el.decompose()
    for br in soup.find_all("br"):
        br.replace_with("\n")
    for blk in soup.find_all(BLOCK_TAGS):
        blk.insert_after("\n")
    return soup.get_text("").split("\n")


# Wikisource page furniture (navigation, format links, editions, line numbers, roman numerals).
BOILER_RE = re.compile(r"""^(?:
    [←→↑↓«»‹›<>|•·]+
  | anterior(?:e)? | siguiente | precedente | successivo | seguente | avanti | indietro
  | suivant | précédent | vorige | nächste | zurück | weiter | poprzedni | następny
  | (?:EPUB|MOBI|PDF|RTF|TXT|DOC)(?:\b.*)?
  | editio:.*  | fons:.*  | saeculo.*
  | Wikisource.* | Ir\ a\ .* | Categor[ií]a:.* | Página:.* | Page:.*
  | Índice.* | Ver\ fuente.* | Editar.* | Compartir.* | Descargar.* | Volver.*
  | [\d\s.,\-–—]+
  | [IVXLCDM]{1,8}\.?
  )$""", re.X | re.I)
FOOTNOTE_RE = re.compile(r"\[\s*\d+\s*\]|\[[a-z]\]")


def clean_page(raw_lines: list[str], title: str, drop: tuple = ()) -> list[str]:
    segments = {s.strip() for s in title.split("/")} | set(drop)
    kept = []
    for raw in raw_lines:
        s = " ".join(FOOTNOTE_RE.sub("", raw).split())
        if len(s) < 2 or BOILER_RE.match(s) or s in segments:
            continue
        kept.append(s)
    counts = Counter(kept)
    # running headers repeated on a page (>=3 identical short lines) are furniture
    kept = [s for s in kept if not (counts[s] >= 3 and len(s) < 120)]
    out: list[str] = []
    for s in kept:
        if not out or out[-1] != s:
            out.append(s)
    return out


def ws_collect(dom: str, titles: list[str], drop: tuple = ()) -> list[str]:
    out: list[str] = []
    total, skipped = 0, 0
    for i, title in enumerate(titles, 1):
        try:
            lines = clean_page(ws_lines(dom, title), title, drop)
        except RuntimeError as exc:
            skipped += 1
            log(f"    skip {title!r}: {str(exc)[:140]}")
            continue
        out.extend(lines)
        total += sum(len(x) + 1 for x in lines)
        if i % 25 == 0:
            log(f"    {dom}: {i}/{len(titles)} pages, {total:,} chars")
        if total >= CAP:
            log(f"    cap {CAP:,} chars reached after {i}/{len(titles)} pages")
            break
    if skipped:
        log(f"    {skipped} page(s) skipped")
    if not out:
        raise NoData("no text extracted from wikisource pages")
    return out


def wiki(dom: str, root: str, *, strict: bool = True, drop: tuple = ()):
    def build():
        titles = ws_leaves(dom, root, strict=strict)
        log(f"  {dom}.wikisource {root!r}: {len(titles)} page(s)")
        return ws_collect(dom, titles, drop)
    return build


# ---------------------------------------------------------------- Perseus TEI (GitHub)

def strip_tei_notes(root) -> None:
    """Remove <note>/<bibl> elements, keeping their tails."""
    for el in root.xpath('//*[local-name()="note" or local-name()="bibl"]'):
        parent = el.getparent()
        if parent is None:
            continue
        tail = el.tail or ""
        prev = el.getprevious()
        if prev is not None:
            prev.tail = (prev.tail or "") + tail
        else:
            parent.text = (parent.text or "") + tail
        parent.remove(el)


def perseus(url: str, cache: str, books: set[str] | None = None):
    def build():
        data = fetch(url, cache=cache, ua=UA_WEB)
        root = etree.fromstring(data, etree.XMLParser(recover=True, huge_tree=True))
        strip_tei_notes(root)
        scopes = [root]
        if books:
            scopes = [d for d in root.xpath('//*[local-name()="div"][@subtype="book"]')
                      if d.get("n") in books]
            log(f"  perseus: {len(scopes)} book division(s) selected")
        lines: list[str] = []
        for sc in scopes:
            for p in sc.xpath('.//*[local-name()="p"]'):
                s = " ".join("".join(p.itertext()).split())
                if s:
                    lines.append(s)
        if not lines:
            raise NoData("no <p> elements in TEI source")
        return lines
    return build


# ---------------------------------------------------------------- Bible corpus (GitHub)

BIBLE_CODE = {
    "Hebrew": "he", "Finnish": "fi", "Hungarian": "hu", "Latin": "la", "Greek": "el",
    "Arabic": "ar", "Czech": "cs", "Vietnamese": "vi", "Turkish": "tr", "Farsi": "fa",
    "Italian": "it", "German": "de", "French": "fr", "Spanish": "es", "Portuguese": "pt",
    "English": "en", "Esperanto": "eo", "Maori": "mi", "Dutch": "nl", "Polish": "pl",
    "Swedish": "sv", "Icelandic": "is", "Chinese": "zh", "Chinese-tok": "zh-tok",
    "Malagasy": "mg", "Armenian-PART": "hy", "Basque-NT": "eu", "Coptic-NT": "cop",
    "Syriac-NT": "syr", "Latvian-NT": "lv", "Nahuatl-NT": "nah", "Dinka-NT": "din",
    "Gaelic-PART": "gd", "Creole": "ht",
}
SEG_GEN = re.compile(r'<seg id="b\.GEN\.(\d+)\.(\d+)"[^>]*>(.*?)</seg>', re.S)


def bible_files() -> list[str]:
    data = json.loads(fetch("https://api.github.com/repos/christos-c/bible-corpus/contents/bibles",
                            cache="bible-corpus/contents.json"))
    return sorted(d["name"] for d in data if d["name"].endswith(".xml"))


def bible_genesis(fname: str) -> list[str]:
    raw = fetch(GH_BIBLE + urllib.parse.quote(fname), cache=f"bible-corpus/{fname}").decode(
        "utf-8", "replace")
    out = []
    for _c, _v, body in SEG_GEN.findall(raw):
        t = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", body)).split())
        if t:
            out.append(t)
    if not out:
        raise NoData("no Genesis verses (NT-only or partial file)")
    return out


def bible_build(fname: str):
    return lambda: bible_genesis(fname)


# ---------------------------------------------------------------- Sefaria (Rashi, Hebrew)

RASHI_BOOKS = {"Genesis": 50, "Exodus": 40, "Leviticus": 27, "Numbers": 36, "Deuteronomy": 34}


def flatten_str(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, list):
        for y in x:
            yield from flatten_str(y)


def sefaria_rashi() -> list[str]:
    out = []
    for book, chapters in RASHI_BOOKS.items():
        for c in range(1, chapters + 1):
            url = f"https://www.sefaria.org/api/texts/Rashi_on_{book}.{c}?lang=he&commentary=0&context=0"
            d = json.loads(fetch(url, cache=f"sefaria/rashi_{book}_{c}.json", ua=UA_WEB))
            for s in flatten_str(d.get("he") or []):
                t = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())
                if t:
                    out.append(t)
    if not out:
        raise NoData("no Hebrew Rashi text returned")
    return out


# ---------------------------------------------------------------- Hawaiian (archive.org djvu)

HAW_URL = "https://archive.org/download/kabaibalahemolel00bibl/kabaibalahemolel00bibl_djvu.txt"


def haw_text() -> str:
    raw = fetch(HAW_URL, cache="archive/kabaibalahemolel00bibl_djvu.txt").decode("utf-8", "replace")
    return re.sub(r"-[ \t]*\n[ \t]*", "", raw)  # OCR end-of-line hyphenation


def clean_haw(seg: str) -> list[str]:
    out = []
    for line in seg.split("\n"):
        s = " ".join(line.split())
        s = re.sub(r"^\d+\s+", "", s)  # leading verse numbers
        s = re.sub(r"\s+\d+$", "", s)  # trailing verse/page numbers
        letters = sum(ch.isalpha() for ch in s)
        if letters < 6 or letters < 0.6 * len(s):
            continue  # OCR debris, plates, page numbers
        out.append(s)
    return out


def haw_genesis_span(text: str) -> str:
    starts = [m.start() for m in re.finditer(r"BUKE\s+MUA\s+A\s+MOSE", text)
              if "KINOHI" in text[m.start(): m.start() + 300].upper()]
    if not starts:
        raise NoData("Genesis heading not found in OCR text")
    start = starts[-1] if len(starts) > 1 and starts[0] < 20000 else starts[0]
    m = re.search(r"BUKE\s+LUA\s+A\s+MOSE", text[start:])
    end = start + m.start() if m else start + 200_000
    return text[start:end]


def haw_genesis() -> list[str]:
    return clean_haw(haw_genesis_span(haw_text()))


def haw_corpus() -> list[str]:
    text = haw_text()
    start = haw_genesis_span(text)
    idx = text.find(start[:200])
    return clean_haw(text[idx:])


# ---------------------------------------------------------------- Enochian (sacred-texts)

ENOCH_URL = "https://www.sacred-texts.com/book/eso-enoch-callench/read/the-calls-of-enoch"


FR_RE = re.compile(r"\b(les|des|une|est|sont|dans|avec|pour|c'est|qu'il|nous)\b")


def occ_archive(ident: str) -> list[str]:
    """Plain OCR text from archive.org, cleaned for verse/prose Occitan editions."""
    raw = fetch(f"https://archive.org/download/{ident}/{ident}_djvu.txt",
                cache=f"archive/{ident}_djvu.txt").decode("utf-8", "replace")
    text = re.sub(r"-[ \t]*\n[ \t]*", "", raw)  # OCR end-of-line hyphenation
    rows = []
    for line in text.split("\n"):
        s = " ".join(line.split())
        s = re.sub(r"^\d{1,5} +", "", s)  # leading verse/line numbers
        if not s or re.fullmatch(r"[\d\s\-–—.]*", s):
            continue
        if len(re.findall(r"[^\W\d_]", s)) / len(s) < 0.6:  # page headers, apparatus numbers
            continue
        if len(FR_RE.findall(s)) >= 2:  # French editorial matter
            continue
        rows.append(s)
    if sum(len(r) for r in rows) < 200:
        raise NoData(f"{ident}: only {len(rows)} usable rows")
    return rows


def enochian() -> list[str]:
    raw = fetch(ENOCH_URL, cache="sacred-texts/eso-enoch-callench-read.html").decode("utf-8", "replace")
    soup = BeautifulSoup(raw, "lxml")
    for el in soup(["script", "style", "nav", "header", "footer", "noscript"]):
        el.decompose()
    out = []
    for p in soup.find_all("p"):
        s = " ".join(p.get_text(" ").split())
        if len(s) >= 2:
            out.append(s)
    if not out:
        raise NoData("no paragraphs on sacred-texts reader page")
    return out


# ---------------------------------------------------------------- Lingua ignota (en.wikipedia)

def lingua_ignota() -> list[str]:
    url = ("https://en.wikipedia.org/w/api.php?action=parse&page=Lingua_ignota&prop=wikitext"
           "&format=json&formatversion=2")
    d = json.loads(fetch(url, cache="wiki/lingua_ignota.json", ua=UA_WIKI))
    words = re.findall(r"\{\{lang\|art-DE\|([^}|]+)\}\}", d["parse"]["wikitext"])
    if len(words) < 200:
        raise NoData(f"only {len(words)} lingua ignota words found")
    return words


# ---------------------------------------------------------------- Normalisation

DROP_MARKS_LANGS = {"he", "ar", "fa"}  # niqqud / harakat dropped (consonantal orthographies)
HEB_MAP = {"א": "", "ב": "b", "ג": "g", "ד": "d", "ה": "h", "ו": "v", "ז": "z", "ח": "ch",
           "ט": "t", "י": "y", "ך": "k", "כ": "k", "ל": "l", "ם": "m", "מ": "m", "ן": "n",
           "נ": "n", "ס": "s", "ע": "", "ף": "f", "פ": "p", "ץ": "ts", "צ": "ts", "ק": "q",
           "ר": "r", "ש": "sh", "ת": "t"}
ARA_MAP = {"ا": "a", "آ": "a", "أ": "", "إ": "", "ؤ": "", "ئ": "", "ء": "", "ب": "b", "ت": "t",
           "ث": "th", "ج": "j", "ح": "h", "خ": "kh", "د": "d", "ذ": "dh", "ر": "r", "ز": "z",
           "س": "s", "ش": "sh", "ص": "s", "ض": "d", "ط": "t", "ظ": "z", "ع": "", "غ": "gh",
           "ف": "f", "ق": "q", "ك": "k", "ل": "l", "م": "m", "ن": "n", "ه": "h", "و": "w",
           "ي": "y", "ى": "a", "ة": "h", "ـ": ""}


def normalize(text: str, lang: str) -> str:
    t = unicodedata.normalize("NFC", text).lower()
    drop_mn = lang in DROP_MARKS_LANGS
    chars = []
    for ch in t:
        cat = unicodedata.category(ch)
        if cat[0] == "L" or (cat[0] == "M" and not (drop_mn and cat == "Mn")):
            chars.append(ch)
        else:
            chars.append(" ")
    return " ".join("".join(chars).split())


def translit(norm_text: str, lang: str) -> str:
    table = HEB_MAP if lang == "he" else ARA_MAP
    out = []
    for ch in norm_text:
        out.append(table.get(ch, ch))
    return " ".join("".join(out).split())


# ---------------------------------------------------------------- Entries

def corpus(code, lang, rel, build, *, century, work, source, licence, notes, translit_norm=False):
    return dict(code=code, lang=lang, rel=rel, build=build, century=century, work=work,
                source=source, licence=licence, notes=notes, kind="corpus",
                translit=translit_norm)


WS_LIC = "Wikisource transcription; text public domain by age, transcription CC BY-SA 4.0 (per-page terms may vary)"
PERSEUS_LIC = "Perseus Digital Library TEI (PerseusDL canonical-latinLit / canonical-greekLit), CC BY-SA 4.0 (repo licence verified via GitHub API 2026-11-10)"
ARCH_LIC = "archive.org item text (item rights per archive.org record; 1908 Hawaiian Bible presumed public domain by age [UNVERIFIED])"
SACRED_LIC = "sacred-texts.com page labelled 'Public domain' (Enochian Magic category)"
BIBLE_LIC = "christos-c/bible-corpus (GitHub licence CC0-1.0, verified via GitHub API 2026-11-10); the underlying translations are NOT necessarily CC0 and several modern ones may be in copyright; used for statistics only"
SEF_LIC = "Sefaria: Rashi source text public domain; Sefaria content terms (translations CC BY-NC) [UNVERIFIED for this text]"

ENTRIES: list[dict] = [
    corpus("la_pliny_nh_xx-xxvii", "la", "la_pliny_nh_xx-xxvii.txt",
           perseus("https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/master/data/phi0978/phi001/phi0978.phi001.perseus-lat2.xml",
                   "perseus/phi0978.phi001.perseus-lat2.xml", books={"20", "21", "22", "23", "24", "25", "26", "27"}),
           century="1st c. CE (Pliny d. 79 CE)", work="Pliny the Elder, Naturalis Historia, books XX-XXVII (botany/medicinal plants)",
           source="https://github.com/PerseusDL/canonical-latinLit/blob/master/data/phi0978/phi001/phi0978.phi001.perseus-lat2.xml",
           licence=PERSEUS_LIC, notes="Perseus TEI; notes/bibl elements removed; one <p> per row; no modernisation."),
    corpus("la_macer_de_viribus_herbarum", "la", "la_macer_de_viribus_herbarum.txt",
           wiki("la", "De viribus herbarum", drop=("EPUB / MOBI / PDF / RTF / TXT", "Odo Magdunensis", "Macer Floridus")),
           century="11th c. (Odo Magdunensis; attributed to Macer Floridus)", work="De viribus herbarum (herbal in verse)",
           source="https://la.wikisource.org/wiki/De_viribus_herbarum", licence=WS_LIC,
           notes="Rendered Wikisource HTML; verse-number lines and EPUB/MOBI format lines removed; edition 'Panckoucke' per page header."),
    corpus("la_vulgata_clementina", "la", "la_vulgata_clementina.txt",
           wiki("la", "Vulgata Clementina"),
           century="1592 (Clementine edition of the Vulgate)", work="Vulgate Bible, leaf book pages from start (Genesis first), capped at 1.2 M chars",
           source="https://la.wikisource.org/wiki/Vulgata_Clementina", licence=WS_LIC,
           notes="Verse-level rows; chapter numbers removed by numeric-line filter."),
    corpus("it_dante_convivio", "it", "it_dante_convivio.txt", wiki("it", "Convivio"),
           century="c. 1304-1307", work="Dante Alighieri, Convivio (all treatises)",
           source="https://it.wikisource.org/wiki/Convivio", licence=WS_LIC,
           notes="Leaf pages (Trattato primo-quarto subpages)."),
    corpus("it_boccaccio_decameron", "it", "it_boccaccio_decameron.txt", wiki("it", "Decameron"),
           century="c. 1349-1353", work="Giovanni Boccaccio, Decameron (all Giornate present on Wikisource)",
           source="https://it.wikisource.org/wiki/Decameron", licence=WS_LIC,
           notes="Leaf novella pages; capped at 1.2 M chars; running headers removed by repeat filter."),
    corpus("it_cennini_libro_dellarte", "it", "it_cennini_libro_dellarte.txt", wiki("it", "Il libro dell'arte"),
           century="c. 1400 (Cennino Cennini)", work="Il libro dell'arte (painting technique, pigments, recipes)",
           source="https://it.wikisource.org/wiki/Il_libro_dell%27arte", licence=WS_LIC,
           notes="Leaf chapter pages."),
    corpus("it_dante_divina_commedia", "it", "it_dante_divina_commedia.txt", wiki("it", "Divina Commedia"),
           century="1308-1321", work="Dante Alighieri, Divina Commedia (Inferno, Purgatorio, Paradiso canti)",
           source="https://it.wikisource.org/wiki/Divina_Commedia", licence=WS_LIC,
           notes="Canto pages; line-numbering removed; capped at 1.2 M chars."),
    corpus("de_buoch_von_guoter_spise", "de", "de_buoch_von_guoter_spise.txt",
           wiki("de", "Das Buoch von guoter Spise"),
           century="15th c. (Austrian/Bavarian cookery book)", work="Das Buoch von guoter Spise (recipes)",
           source="https://de.wikisource.org/wiki/Das_Buoch_von_guoter_Spise", licence=WS_LIC,
           notes="Single work; recipe headings retained."),
    corpus("de_ackermann_aus_boehmen", "de", "de_ackermann_aus_boehmen.txt",
           wiki("de", "Der Ackermann aus Böhmen"),
           century="c. 1400 (Johannes von Tepl)", work="Der Ackermann aus Böhmen (main Wikisource text, not the 14th c. manuscript variant)",
           source="https://de.wikisource.org/wiki/Der_Ackermann_aus_B%C3%B6hmen", licence=WS_LIC,
           notes="Only the main title tree; '(Handschrift 14. Jh.)' variant excluded."),
    corpus("fr_roman_de_la_rose_1537", "fr", "fr_roman_de_la_rose_1537.txt",
           wiki("fr", "Le Roman de la Rose/1537"),
           century="1537 print (Guillaume de Lorris c. 1230 / Jean de Meun c. 1275)", work="Le Roman de la Rose, 1537 edition",
           source="https://fr.wikisource.org/wiki/Le_Roman_de_la_Rose/1537", licence=WS_LIC,
           notes="Leaf pages of the 1537 edition."),
    corpus("es_libro_de_buen_amor", "es", "es_libro_de_buen_amor.txt",
           wiki("es", "Libro de Buen Amor", drop=("Arcipreste de Hita",)),
           century="1330-1343 (Juan Ruiz)", work="Libro de Buen Amor (copla verse, 1330s-1343)",
           source="https://es.wikisource.org/wiki/Libro_de_Buen_Amor", licence=WS_LIC,
           notes="Stanza-level rows; stanza numbers and author line removed."),
    corpus("es_la_celestina", "es", "es_la_celestina.txt",
           wiki("es", "La Celestina: Razones", strict=False),
           century="1499/1500 (Fernando de Rojas)", work="La Celestina (Razones pages)",
           source="https://es.wikisource.org/wiki/La_Celestina", licence=WS_LIC,
           notes="'Title: Part' subpages selected by literal prefix."),
    corpus("ca_tirant_lo_blanc_1905", "ca", "ca_tirant_lo_blanc_1905.txt",
           wiki("ca", "Tirant lo Blanch (1905)"),
           century="1490 (Joanot Martorell; 1905 edition text per Wikisource title)", work="Tirant lo Blanch (chapters)",
           source="https://ca.wikisource.org/wiki/Tirant_lo_Blanch_(1905)", licence=WS_LIC,
           notes="Chapter pages; capped at 1.2 M chars."),
    corpus("ca_llull_llibre_de_les_bestes", "ca", "ca_llull_llibre_de_les_bestes.txt",
           wiki("ca", "Llibre de les bèsties"),
           century="1287-1289 (Ramon Llull)", work="Llibre de les bèsties",
           source="https://ca.wikisource.org/wiki/Llibre_de_les_b%C3%A8sties", licence=WS_LIC,
           notes="Single-page text."),
    corpus("ca_llibre_d_amic_e_amat", "ca", "ca_llibre_d_amic_e_amat.txt",
           wiki("ca", "Llibre d'Amic e Amat"),
           century="c. 1283-1288 (Ramon Llull)", work="Llibre d'Amic e Amat",
           source="https://ca.wikisource.org/wiki/Llibre_d%27Amic_e_Amat", licence=WS_LIC,
           notes="Single-page text."),
    corpus("cs_bible_svatovaclavska", "cs", "cs_bible_svatovaclavska.txt",
           wiki("cs", "Bible svatováclavská"),
           century="14th c. (Old Czech Bible, Bible svatováclavská)", work="Bible svatováclavská (book pages from Genesis, capped at 1.2 M chars)",
           source="https://cs.wikisource.org/wiki/Bible_svatov%C3%A1clavsk%C3%A1", licence=WS_LIC,
           notes="Verse text; preface and book headings removed by repeat/format filters."),
    corpus("cs_bible_kralicka_1613", "cs", "cs_bible_kralicka_1613.txt",
           wiki("cs", "Bible kralická (1613)"),
           century="1579-1613 (Kralice Bible, 1613 edition)", work="Bible kralická (1613), book pages from Genesis, capped at 1.2 M chars",
           source="https://cs.wikisource.org/wiki/Bible_kralick%C3%A1_(1613)", licence=WS_LIC,
           notes="Verse text; capped."),
    corpus("fi_raamattu_1776", "fi", "fi_raamattu_1776.txt", wiki("fi", "Raamattu 1776"),
           century="1776 (Finnish Bible, Old Finnish orthography)", work="Raamattu 1776 (book pages from Genesis, capped at 1.2 M chars)",
           source="https://fi.wikisource.org/wiki/Raamattu_1776", licence=WS_LIC,
           notes="Verse text; capped."),
    corpus("fi_kalevala", "fi", "fi_kalevala.txt", wiki("fi", "Kalevala"),
           century="1835/1849 (Lönnrot)", work="Kalevala (rune pages)",
           source="https://fi.wikisource.org/wiki/Kalevala", licence=WS_LIC,
           notes="Rune pages; if the title has no subpages the build fails and is recorded as missing."),
    corpus("hu_arany_toldi", "hu", "hu_arany_toldi.txt", wiki("hu", "Toldi"),
           century="1846-1854 (János Arany)", work="Toldi (epic poem, Wikisource pages)",
           source="https://hu.wikisource.org/wiki/Toldi", licence=WS_LIC,
           notes="Verse-level rows; line numbers removed."),
    corpus("pl_rej_zywot_czlowieka_poczciwego", "pl", "pl_rej_zywot_czlowieka_poczciwego.txt",
           wiki("pl", "Żywot człowieka poczciwego (Rej, 1881)"),
           century="1568 text (Mikołaj Rej); 1881 edition on Wikisource", work="Żywot człowieka poczciwego",
           source="https://pl.wikisource.org/wiki/%C5%BBywot_cz%C5%82owieka_poczciwego_(Rej,_1881)", licence=WS_LIC,
           notes="Chapter pages."),
    corpus("nl_vanden_vos_reynaerde", "nl", "nl_vanden_vos_reynaerde.txt", wiki("nl", "Vanden Vos Reynaerde"),
           century="c. 1250 (Middle Dutch)", work="Van den vos Reynaerde (Parts I-VII)",
           source="https://nl.wikisource.org/wiki/Vanden_Vos_Reynaerde", licence=WS_LIC,
           notes="Middle Dutch; part pages."),
    corpus("en_chaucer_canterbury_tales", "en", "en_chaucer_canterbury_tales.txt",
           wiki("en", "The Canterbury Tales"),
           century="late 14th c. (Chaucer)", work="The Canterbury Tales (Wikisource tale pages)",
           source="https://en.wikisource.org/wiki/The_Canterbury_Tales", licence=WS_LIC,
           notes="Editorial spelling of the Wikisource transcription; not verified as Middle English vs modernised for every page."),
    corpus("eu_leizarraga_bide_barrijak", "eu", "eu_leizarraga_bide_barrijak.txt", wiki("eu", "Bide Barrijak"),
           century="1571 (Joannes Leizarraga)", work="Bide Barrijak (New Testament, Basque)",
           source="https://eu.wikisource.org/wiki/Bide_Barrijak", licence=WS_LIC,
           notes="Verse text; 1571 orthography."),
    corpus("grc_herodotus_histories", "grc", "grc_herodotus_histories.txt",
           perseus("https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0016/tlg001/tlg0016.tlg001.perseus-grc2.xml",
                   "perseus/tlg0016.tlg001.perseus-grc2.xml"),
           century="5th c. BCE (Herodotus)", work="Herodotus, Histories (Ancient Greek, all books; capped)",
           source="https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0016/tlg001/tlg0016.tlg001.perseus-grc2.xml",
           licence=PERSEUS_LIC, notes="Polytonic accents retained in original; norm form keeps accented letters."),
    corpus("he_rashi_torah_sefaria", "he", "he_rashi_torah_sefaria.txt", sefaria_rashi,
           century="c. 1070-1105 (Rashi)", work="Rashi commentary on Genesis-Deuteronomy (Hebrew, Sefaria API)",
           source="https://www.sefaria.org/Rashi_on_Genesis", licence=SEF_LIC,
           notes="HTML tags and English glosses removed; nikud as supplied by Sefaria. Norm drops niqqud; translit file provided.",
           translit_norm=True),
    corpus("ar_kalila_wa_dimna_1937", "ar", "ar_kalila_wa_dimna_1937.txt",
           wiki("ar", "كليلة ودمنة(الأميرية، 1937)"),
           century="8th c. original (Ibn al-Muqaffa'); 1937 Amiriyya edition text", work="Kalila wa-Dimna (chapter pages)",
           source="https://ar.wikisource.org/wiki/كليلة_ودمنة(الأميرية،_1937)", licence=WS_LIC,
           notes="Harakat (Mn) dropped in norm; translit file provided.", translit_norm=True),
    corpus("fa_golestan_saadi", "fa", "fa_golestan_saadi.txt", wiki("fa", "گلستان"),
           century="1258 (Saadi)", work="Golestan (Saadi, chapter pages)",
           source="https://fa.wikisource.org/wiki/گلستان", licence=WS_LIC,
           notes="Chapter pages (bab)."),
    corpus("tr_dede_korkut", "tr", "tr_dede_korkut.txt",
           wiki("tr", "Kitâb-ı Dedem Korkut Alâ Lisan-ı Tâife-i Oğuzân"),
           century="15th-16th c. (Oghuz epic; Ottoman-era transcription)", work="Kitâb-ı Dedem Korkut (boy pages)",
           source="https://tr.wikisource.org/wiki/Kit%C3%A2b-%C4%B1_Dedem_Korkut_Al%C3%A2_Lisan-%C4%B1_T%C3%A2ife-i_Ou%C4%9Fuz%C3%A2n",
           licence=WS_LIC, notes="Latin-script transcription as on Wikisource."),
    corpus("vi_truyen_kieu", "vi", "vi_truyen_kieu.txt", wiki("vi", "Truyện Kiều"),
           century="1820s (Nguyễn Du); Nôm sources 19th c.", work="Truyện Kiều (Quốc ngữ text, Wikisource main title)",
           source="https://vi.wikisource.org/wiki/Truyện_Kiều", licence=WS_LIC,
           notes="Couplet rows; only the main title tree (variant editions excluded)."),
    corpus("zh_daodejing_wang_bi", "zh", "zh_daodejing_wang_bi.txt", wiki("zh", "道德經"),
           century="3rd c. CE text (Wang Bi edition)", work="道德經 (Wang Bi recension, main Wikisource title)",
           source="https://zh.wikisource.org/wiki/道德經", licence=WS_LIC,
           notes="No word spaces in source; norm keeps each CJK character as a token-run without spaces."),
    corpus("sa_bhagavadgita", "sa", "sa_bhagavadgita.txt", wiki("sa", "भगवद्गीता"),
           century="c. 2nd c. BCE-4th c. CE (Mahabharata insert)", work="Bhagavadgita (Devanagari adhyaya pages)",
           source="https://sa.wikisource.org/wiki/भगवद्गीता", licence=WS_LIC,
           notes="Devanagari; norm keeps vowel signs (Mc/Mn)."),
    corpus("haw_baibala_1908", "haw", "haw_baibala_1908.txt", haw_corpus,
           century="1908 (Ka Baibala Hemolele, Hawaiian Bible)", work="Ka Baibala Hemolele 1908 (full OCR text from Genesis onward, capped)",
           source="https://archive.org/details/kabaibalahemolel00bibl", licence=ARCH_LIC,
           notes="OCR from archive.org djvu text: hyphen breaks joined, verse numbers stripped, OCR-debris lines dropped (letter ratio <0.6). Expect residual OCR errors; no ʻokina normalisation attempted."),
]

GENESIS_HISTORICAL: list[dict] = [
    dict(code="genesis_cs_svatovaclavska", lang="cs", rel="bible/genesis_cs_svatovaclavska.txt",
         build=wiki("cs", "Bible svatováclavská/Genesis"), century="14th c.",
         work="Bible svatováclavská, Genesis", source="https://cs.wikisource.org/wiki/Bible_svatov%C3%A1clavsk%C3%A1/Genesis",
         licence=WS_LIC, notes="Old Czech; preface removed."),
    dict(code="genesis_cs_kralice_1613", lang="cs", rel="bible/genesis_cs_kralice_1613.txt",
         build=wiki("cs", "Bible kralická (1613)/Genesis"), century="1613",
         work="Bible kralická (1613), Genesis", source="https://cs.wikisource.org/wiki/Bible_kralick%C3%A1_(1613)/Genesis",
         licence=WS_LIC, notes="Verse text."),
    dict(code="genesis_fi_raamattu_1776", lang="fi", rel="bible/genesis_fi_raamattu_1776.txt",
         build=wiki("fi", "Raamattu 1776/Ensimmäinen Mooseksen kirja"), century="1776",
         work="Raamattu 1776, Genesis", source="https://fi.wikisource.org/wiki/Raamattu_1776/Ensimm%C3%A4inen_Mooseksen_kirja",
         licence=WS_LIC, notes="Old Finnish orthography."),
    dict(code="genesis_la_clementina", lang="la", rel="bible/genesis_la_clementina.txt",
         build=wiki("la", "Vulgata Clementina/Liber Genesis"), century="1592 (Clementine)",
         work="Vulgate (Clementine), Genesis", source="https://la.wikisource.org/wiki/Vulgata_Clementina/Liber_Genesis",
         licence=WS_LIC, notes="Verse text."),
    dict(code="genesis_haw_1908", lang="haw", rel="bible/genesis_haw_1908.txt",
         build=haw_genesis, century="1908", work="Ka Baibala Hemolele 1908, Genesis (Ka Buke Mua a Mose)",
         source="https://archive.org/details/kabaibalahemolel00bibl", licence=ARCH_LIC,
         notes="OCR text; see haw_baibala_1908 notes."),
]

SPECIAL_ENTRIES: list[dict] = [
    dict(code="special_lingua_ignota", lang="la", rel="special/lingua_ignota.txt", build=lingua_ignota,
         century="1011-1098 (Hildegard of Bingen, Lingua ignota)", work="Lingua ignota: word list (art-DE column of the en.wikipedia table; one word per row, no glosses)",
         source="https://en.wikipedia.org/wiki/Lingua_ignota", licence="en.wikipedia text CC BY-SA 4.0 (word list only)",
         notes="Words extracted from {{lang|art-DE|...}} template; glosses discarded.", kind="special"),
    dict(code="special_enochian", lang="en", rel="special/enochian.txt", build=enochian,
         century="1582-1587 (John Dee & Edward Kelley; this text: sacred-texts 'The Calls of Enoch')",
         work="Enochian calls (sacred-texts.com 'The Calls of Enoch', reader page)",
         source=ENOCH_URL, licence=SACRED_LIC,
         notes="One <p> per row; site chrome dropped by tag selection. Check content by spot-check: may be translation/commentary rather than original Enochian language.", kind="special"),
]

OCC_ENTRIES: list[dict] = [
    corpus("oc_flamenca_meyer_1865", "oc", "oc_flamenca_meyer_1865.txt",
           lambda: occ_archive("leromandeflamen00unkngoog"),
           century="13th c. (text); edition Paul Meyer 1865",
           work="Le roman de Flamenca, Meyer ed. 1865 (verse; line numbers stripped)",
           source="https://archive.org/details/leromandeflamen00unkngoog",
           licence="archive.org item (Meyer 1865 edition, presumed public domain by age [UNVERIFIED])",
           notes="Leading line numbers removed; rows with >=2 French markers dropped to remove French editorial matter; residual French apparatus possible."),
    corpus("oc_breviari_damor_azais_1862_v1", "oc", "oc_breviari_damor_azais_1862_v1.txt",
           lambda: occ_archive("lebreviaridamor01ermeuoft"),
           century="c.1288-1322 (Matfre Ermengaud); edition Azais 1862, vol. 1 only",
           work="Breviari d'amor, Azais ed. 1862 vol. 1 (verse; line numbers stripped)",
           source="https://archive.org/details/lebreviaridamor01ermeuoft",
           licence="archive.org item (Azais 1862 edition, presumed public domain by age [UNVERIFIED])",
           notes="Leading line numbers and page headers removed; French introduction/glossary rows (>=2 French markers) dropped; glosses in Occitan may remain."),
]


REQUIRED_ACCEPTANCE = [
    ("Latin (3)", ["la_pliny_nh_xx-xxvii", "la_macer_de_viribus_herbarum", "la_vulgata_clementina"], 3),
    ("Italian (2)", ["it_dante_convivio", "it_boccaccio_decameron", "it_cennini_libro_dellarte", "it_dante_divina_commedia"], 2),
    ("German (2)", ["de_buoch_von_guoter_spise", "de_ackermann_aus_boehmen"], 2),
    ("French", ["fr_roman_de_la_rose_1537"], 1),
    ("Spanish", ["es_libro_de_buen_amor", "es_la_celestina"], 1),
    ("Catalan (or Occitan)", ["ca_tirant_lo_blanc_1905", "ca_llull_llibre_de_les_bestes", "ca_llibre_d_amic_e_amat"], 1),
    ("Occitan", ["oc_flamenca_meyer_1865", "oc_breviari_damor_azais_1862_v1"], 1),
    ("English", ["en_chaucer_canterbury_tales"], 1),
    ("Hebrew", ["he_rashi_torah_sefaria"], 1),
    ("Arabic", ["ar_kalila_wa_dimna_1937"], 1),
    ("Greek", ["grc_herodotus_histories"], 1),
    ("Hawaiian", ["haw_baibala_1908"], 1),
    ("Finnish", ["fi_raamattu_1776", "fi_kalevala"], 1),
    ("Hungarian", ["hu_arany_toldi"], 1),
    ("Czech", ["cs_bible_svatovaclavska", "cs_bible_kralicka_1613"], 1),
    ("Vietnamese", ["vi_truyen_kieu"], 1),
    ("Turkish or Persian (one)", ["tr_dede_korkut", "fa_golestan_saadi"], 1),
]

MISSING_NOTES = {
    "oc": "Occitan: Meyer 1865 Flamenca and Azais 1862 Breviari d'amor vol. 1 (archive.org OCR) used. French apparatus removed heuristically; residual contamination and OCR errors possible.",
    "hy": "Armenian corpus (not requested as acceptance item): only a partial Bible file (bible-corpus Armenian-PART) is available; Genesis parallel produced where present.",
    "hawaiian_1839": "Hawaiian 1839 Baibala not located; 1908 edition used.",
    "glossolalia": "Glossolalia (speaking in tongues) corpus not built: not in acceptance list and no free source searched.",
}


# ---------------------------------------------------------------- Writing

def cap_rows(rows: list[str]) -> list[str]:
    out, total = [], 0
    for r in rows:
        if total + len(r) + 1 > CAP:
            break
        out.append(r)
        total += len(r) + 1
    return out


def write_rows(path: Path, rows: list[str]) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return dict(rows=len(rows), chars=sum(len(r) + 1 for r in rows), words=sum(len(r.split()) for r in rows))


def build_entry(e: dict) -> dict:
    res = dict(e)
    log(f"[{e['code']}] building")
    try:
        rows = [" ".join(r.split()) for r in e["build"]() if r and r.strip()]
        rows = cap_rows([r for r in rows if r])
        if not rows:
            raise NoData("empty after cleaning")
        stats = write_rows(CORP / e["rel"], rows)
        normed = [n for n in (normalize(r, e["lang"]) for r in rows) if n]
        nstats = write_rows(CORP / "norm" / e["rel"], normed)
        res.update(status="ok", **stats, norm_words=nstats["words"], norm_chars=nstats["chars"])
        if e.get("translit"):
            tr = [t for t in (translit(n, e["lang"]) for n in normed) if t]
            write_rows(CORP / "norm" / e["rel"].replace(".txt", "_translit.txt"), tr)
        log(f"[{e['code']}] ok: {stats['rows']} rows, {stats['chars']:,} chars, {stats['words']:,} words")
    except NoData as exc:
        res.update(status="SKIPPED", error=str(exc))
        log(f"[{e['code']}] skipped: {exc}")
    except Exception as exc:  # recorded and reported, never silently dropped
        res.update(status="FAILED", error=f"{type(exc).__name__}: {str(exc)[:300]}")
        log(f"[{e['code']}] FAILED: {res['error']}")
    return res


def bible_entries() -> list[dict]:
    out = []
    for fname in bible_files():
        stem = fname[:-4]
        code = BIBLE_CODE.get(stem, stem.lower())
        out.append(dict(code=f"genesis_{code}", lang=code, rel=f"bible/genesis_{code}.txt",
                        build=bible_build(fname), century="modern/various (see work)",
                        work=f"bible-corpus '{stem}' translation, Genesis",
                        source=f"https://github.com/christos-c/bible-corpus/blob/master/bibles/{fname}",
                        licence=BIBLE_LIC, notes="CES XML, one verse per row (seg b.GEN.c.v).", kind="bible"))
    return out


def fmt_row(*cells) -> str:
    return "| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |"


def write_manifest(results: list[dict]) -> None:
    lines = [
        "# Voynich comparison corpora: MANIFEST",
        "",
        f"Generated by `data/corpora/fetch_corpora.py` on {time.strftime('%Y-%m-%d')}. Re-run the script to rebuild; raw downloads are cached in `data/corpora/.raw/`.",
        "",
        "## Format",
        "",
        "- `<code>.txt`: original orthography (no modernisation), UTF-8, one paragraph / verse / stanza / line per row; headers, licences, page numbers, footnote markers and markup removed by filters (see per-entry caveats).",
        f"- `norm/<code>.txt`: NFC, lowercase, every character that is not a letter (Unicode L*) or combining mark (M*) becomes a space; runs collapsed; one row per source row. Hebrew/Arabic/Persian drop Mn (niqqud/harakat).",
        "- `norm/<code>_translit.txt` (Hebrew, Arabic): simple consonantal romanisation (vowels not written in unpointed text, so this is consonant skeletons), letters only.",
        f"- Size cap: {CAP:,} characters per file (truncation at row boundary). Target minimum per language: {TARGET:,} characters.",
        "",
        "## Corpora",
        "",
        fmt_row("File", "Lang", "Work", "Century", "Rows", "Chars", "Words", "Norm words", "Status", "Source", "Licence", "Caveats"),
        fmt_row(*["---"] * 12),
    ]
    corp_res = [r for r in results if r.get("kind") == "corpus"]
    for r in corp_res:
        if r["status"] == "ok":
            flag = "" if r["chars"] >= TARGET else " (below 200k)"
            lines.append(fmt_row(f"`{r['rel']}`", r["lang"], r["work"], r["century"], r["rows"],
                                 f"{r['chars']:,}", f"{r['words']:,}", f"{r['norm_words']:,}",
                                 "ok" + flag, r["source"], r["licence"], r["notes"]))
        else:
            lines.append(fmt_row(f"`{r['rel']}`", r["lang"], r["work"], r["century"], "-", "-", "-", "-",
                                 r["status"] + ": " + r.get("error", ""), r["source"], r["licence"], r["notes"]))
    lines += ["", "## Acceptance languages", "", fmt_row("Requirement", "Files", "Status"), fmt_row("---", "---", "---")]
    by_code = {r["code"]: r for r in corp_res}
    for label, codes, need in REQUIRED_ACCEPTANCE:
        ok = [c for c in codes if by_code.get(c, {}).get("status") == "ok"]
        status = "met" if len(ok) >= need else "NOT MET"
        lines.append(fmt_row(label, ", ".join(ok) if ok else "none", status))
    lines += ["", "## Bible Genesis parallels", "", fmt_row("File", "Lang", "Verses/rows", "Chars", "Status", "Source", "Licence"), fmt_row(*["---"] * 7)]
    for r in results:
        if r.get("kind") == "bible":
            if r["status"] == "ok":
                lines.append(fmt_row(f"`{r['rel']}`", r["lang"], r["rows"], f"{r['chars']:,}", "ok", r["source"], r["licence"]))
            else:
                lines.append(fmt_row(f"`{r['rel']}`", r["lang"], "-", "-", r["status"] + ": " + r.get("error", ""), r["source"], r["licence"]))
    lines += ["", "## Special", "", fmt_row("File", "Content", "Rows", "Chars", "Status", "Source", "Licence", "Caveats"), fmt_row(*["---"] * 8)]
    for r in results:
        if r.get("kind") == "special":
            if r["status"] == "ok":
                lines.append(fmt_row(f"`{r['rel']}`", r["work"], r["rows"], f"{r['chars']:,}", "ok", r["source"], r["licence"], r["notes"]))
            else:
                lines.append(fmt_row(f"`{r['rel']}`", r["work"], "-", "-", r["status"] + ": " + r.get("error", ""), r["source"], r["licence"], r["notes"]))
    failed = [r for r in results if r["status"] != "ok"]
    lines += ["", "## Failed, skipped or missing", ""]
    for r in failed:
        lines.append(f"- `{r['code']}` ({r['status']}): {r.get('error', '')}")
    for k, v in MISSING_NOTES.items():
        lines.append(f"- {k}: {v}")
    lines += [
        "",
        "## Sources used",
        "",
        "- Wikisource (la, it, de, fr, es, ca, cs, fi, hu, pl, nl, en, eu, ar, fa, tr, vi, zh, sa): MediaWiki API `action=parse` (rendered HTML) and `list=allpages`; sequential, 2 s pacing, Retry-After honoured on 429, UA `VoynichCorpusResearch/1.0 (academic corpus building) python-requests`. Wikimedia throttled the wrap-up run heavily; most Wikisource entries are unbuilt.",
        "- Perseus Digital Library via GitHub (`PerseusDL/canonical-latinLit`, `PerseusDL/canonical-greekLit`): Pliny NH (phi0978.phi001), Herodotus (tlg0016.tlg001).",
        "- Sefaria API (`/api/texts/Rashi_on_<Book>.<ch>`): Hebrew Rashi commentary, Genesis-Deuteronomy.",
        "- archive.org (`kabaibalahemolel00bibl`): Ka Baibala Hemolele 1908 djvu text.",
        "- sacred-texts.com (`eso-enoch-callench`): The Calls of Enoch (Enochian Magic).",
        "- en.wikipedia (`Lingua_ignota`): wikitext word list.",
        "- Bible parallels: GitHub `christos-c/bible-corpus` (non-task source; repo licence unverified; translations of unknown/varying copyright status; used only for Genesis statistics).",
        "- Not used: Tatoeba, Gutenberg (Chaucer PG 2383 checked: modern-English editorial text), DTA (JS challenge, slug unknown), Corpus Corporum / bibliotecaaugustana / chroniclingamerica (unreachable or 403).",
        "",
        "## Verification notes",
        "",
        "- Spot-check 300 characters from the middle of each file; no HTML/boilerplate residue expected. Known residual risks: Wikisource furniture not matching the filters; OCR noise in the Hawaiian text; Sefaria Rashi text includes nikud.",
        "- Every file here is UTF-8, LF-terminated; norm files contain only letters and single spaces.",
        "",
    ]
    (CORP / "MANIFEST.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    global REFRESH
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh", action="store_true", help="ignore cached downloads")
    ap.add_argument("--only", nargs="*", help="build only these codes (MANIFEST not written)")
    args = ap.parse_args()
    REFRESH = args.refresh
    entries = ENTRIES + OCC_ENTRIES + SPECIAL_ENTRIES + GENESIS_HISTORICAL + bible_entries()
    for e in GENESIS_HISTORICAL:
        e.setdefault("kind", "bible")
    if args.only:
        entries = [e for e in entries if e["code"] in set(args.only)]
    results = [build_entry(e) for e in entries]
    if not args.only:
        write_manifest(results)
        log("MANIFEST.md written")
    else:
        log("--only run: MANIFEST not rewritten")


if __name__ == "__main__":
    main()
