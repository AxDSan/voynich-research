"""Naibbe cipher (Greshko 2025) re-implementation with ground truth, for solver calibration.

Mirrors external/naibbe/naibbe_v2.py (78-card deck, RESPACING=17, unambiguous bigrams) but
returns the alignment between every ciphertext word and its plaintext letters, and can relabel
the tables (same glyph-string inventory, letters permuted independently inside every
(role, table) column) so that a solver cannot profit from the published assignment.
"""
from __future__ import annotations

import csv
import random
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLE_CSV = ROOT / "external" / "naibbe" / "references" / "naibbe_tables.csv"
TABLES = ["alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2"]
WEIGHTS = {"alpha": 28, "beta1": 14, "beta2": 11, "beta3": 11, "gamma1": 7, "gamma2": 7}
LETTERS = "abcdefghilmnopqrstuvxyz"  # 23-letter alphabet of the published tables


def clean(text: str) -> str:
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    for a, b in (("æ", "ae"), ("œ", "oe"), ("ß", "ss")):
        text = text.replace(a, b)
    text = text.upper().replace("W", "UU").replace("J", "I").replace("K", "C").lower()
    return "".join(c for c in text if c in LETTERS)


def load_tables(relabel_seed: int | None = None) -> dict:
    """tables[(role, table)][letter] = glyph string."""
    raw = {}
    with open(TABLE_CSV, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            role, table, letter = row["code"].split("_")
            raw.setdefault((role, table), {})[letter] = row["glyphs"]
    if relabel_seed is not None:
        rng = random.Random(relabel_seed)
        for key, col in raw.items():
            letters = sorted(col)
            strings = [col[L] for L in letters]
            rng.shuffle(strings)
            raw[key] = dict(zip(letters, strings))
    return raw


class Naibbe:
    def __init__(self, seed: int = 0, relabel_seed: int | None = None, respacing: float = 17 / 36):
        self.rng = random.Random(seed)
        self.t = load_tables(relabel_seed)
        self.respacing = respacing
        self.unigrams = {g for (role, _), col in self.t.items() if role == "unigram" for g in col.values()}
        cat = defaultdict(set)
        for t1 in TABLES:
            for L1, p in self.t[("prefix", t1)].items():
                for t2 in TABLES:
                    for L2, s in self.t[("suffix", t2)].items():
                        cat[p + s].add((t1, L1, t2, L2))
        self.catalog = cat
        self.deck: list[str] = []

    def _card(self) -> str:
        if not self.deck:
            self.deck = [t for t, n in WEIGHTS.items() for _ in range(n)]
            self.rng.shuffle(self.deck)
        return self.deck.pop()

    def encrypt_line(self, text: str):
        """Return list of (cipher_word, plaintext_chunk, (prefix_string, suffix_string) | None)."""
        text = clean(text)
        self.deck = []          # the reference implementation shuffles a fresh deck for every line
        out = []
        i = 0
        while i < len(text):
            if i == len(text) - 1 or self.rng.random() < self.respacing:
                L = text[i]
                i += 1
                out.append((self.t[("unigram", self._card())][L], L, None))
                continue
            a, b = text[i], text[i + 1]
            i += 2
            for _ in range(10000):
                t1, t2 = self._card(), self._card()
                p, s = self.t[("prefix", t1)][a], self.t[("suffix", t2)][b]
                w = p + s
                if w in self.unigrams:
                    continue
                if any(x != (t1, a, t2, b) for x in self.catalog[w]):
                    continue
                break
            out.append((w, a + b, (p, s)))
        return out

    def encrypt(self, lines: list[str]):
        return [self.encrypt_line(ln) for ln in lines if clean(ln)]


def demo():
    text = (ROOT / "external/naibbe/input/examples/nathist_book16.txt").read_text(encoding="utf-8")
    nb = Naibbe(seed=1)
    enc = nb.encrypt(text.split("\n")[:12])
    for ln in enc[:4]:
        print(" ".join(w for w, _, _ in ln))
        print(" ".join(p for _, p, _ in ln))
    words = [w for ln in nb.encrypt(text.split("\n")) for w, _, _ in ln]
    print(len(words), "words;", len(set(words)), "types")


if __name__ == "__main__":
    demo()
