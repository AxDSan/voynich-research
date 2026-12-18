"""Adjacent-word pairs with their physical gap (shared loader for the a16* analyses).

Source: external/voynich-spatial/vms-spatial (ZL tokens linked to the Voynichese Project word
rectangles).  gap = (x0 of next box - x1 of previous box) / page median box height.
Only pairs inside one paragraph locus, both tokens 'strict'-eligible single-box words, on the
same visual line.
"""
from __future__ import annotations

import gzip
import json
from dataclasses import dataclass
from functools import lru_cache

import voynich as v

SP = v.ROOT / "external/voynich-spatial/vms-spatial/data/manuscript/spatial_review.json.gz"


@dataclass(frozen=True)
class Pair:
    page: str
    lang: str
    hand: str
    section: str
    gap: float
    boundary: str      # 'certain' | 'uncertain'
    a: str             # previous word, cuva-recoded
    b: str             # next word, cuva-recoded


@lru_cache(maxsize=1)
def pairs() -> tuple[Pair, ...]:
    d = json.load(gzip.open(SP))
    groups, pages = d["groups"], d["pages"]
    loci = {(l.page, str(l.num)): l for l in v.load()}
    out = []
    toks = d["tokens"]
    for a, b in zip(toks, toks[1:]):
        if a["page"] != b["page"] or a["locus"] != b["locus"] or not a["locus_type"].startswith("P"):
            continue
        if not (a["strict"] and b["strict"]) or a["boundary"] not in ("certain", "uncertain"):
            continue
        ga, gb = groups.get(a["group"]), groups.get(b["group"])
        if not ga or not gb or len(ga["tokens"]) != 1 or len(gb["tokens"]) != 1:
            continue
        wa, wb = a["text"].lower(), b["text"].lower()
        if not (wa.isalpha() and wb.isalpha()):
            continue
        ba, bb = ga["box"], gb["box"]
        h = pages[a["page"]]["median_height"]
        if abs((ba[1] + ba[3]) / 2 - (bb[1] + bb[3]) / 2) > 1.2 * h:
            continue
        l = loci.get((a["page"], a["locus"]))
        if l is None:
            continue
        gap = (bb[0] - ba[2]) / h
        if not -0.5 < gap < 2.5:
            continue
        out.append(Pair(a["page"], l.lang, l.hand, l.section, gap, a["boundary"], v.recode(wa, "cuva"), v.recode(wb, "cuva")))
    return tuple(out)
