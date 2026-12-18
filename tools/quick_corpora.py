"""Throwaway: fetch a few calibration texts quickly (superseded by data/corpora when ready)."""
import re
import unicodedata
from pathlib import Path

import requests
from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parent.parent / "data" / "corpora_quick"
OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"}


def norm(t: str) -> str:
    t = unicodedata.normalize("NFC", t).lower()
    t = re.sub(r"[^\w\s]|[\d_]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def gut(i: int) -> str:
    for u in (f"https://www.gutenberg.org/cache/epub/{i}/pg{i}.txt", f"https://www.gutenberg.org/files/{i}/{i}-0.txt"):
        r = requests.get(u, headers=UA, timeout=60)
        if r.ok:
            r.encoding = "utf-8"
            t = r.text
            a = re.search(r"\*\*\* ?START OF.*?\*\*\*", t)
            b = re.search(r"\*\*\* ?END OF", t)
            return t[a.end() if a else 0: b.start() if b else len(t)]
    raise RuntimeError(i)


def latlib(pages: list[str]) -> str:
    out = []
    for p in pages:
        r = requests.get(f"https://www.thelatinlibrary.com/{p}", headers=UA, timeout=60)
        r.raise_for_status()
        r.encoding = r.apparent_encoding
        s = BeautifulSoup(r.text, "lxml")
        for x in s.select("div.footer, table"):
            x.decompose()
        out.append(re.sub(r"\[\d+\]", " ", s.get_text(" ")))
    return "\n".join(out)


jobs = {
    "latin_pliny_nh20-25": lambda: latlib([f"pliny.nh{i}.html" for i in range(20, 26)]),
    "latin_caesar_bg": lambda: latlib([f"caesar/gall{i}.shtml" for i in range(1, 8)]),
    "english_kjv": lambda: gut(10)[:1500000],
    "spanish_quijote": lambda: gut(2000)[:1500000],
    "german_faust": lambda: gut(2229),
    "french_miserables1": lambda: gut(17489),
    "finnish_kalevala": lambda: gut(7000),
}
for name, fn in jobs.items():
    try:
        t = norm(fn())
        (OUT / f"{name}.txt").write_text(t, encoding="utf-8")
        print(name, len(t), len(t.split()), t[5000:5120])
    except Exception as e:  # noqa: BLE001
        print("FAIL", name, e)
# local copies shipped with the Naibbe repo
ex = Path(__file__).resolve().parent.parent / "external" / "naibbe" / "input" / "examples"
t = norm(ex.joinpath("divina_commedia.txt").read_text(encoding="utf-8"))
(OUT / "italian_dante_commedia.txt").write_text(t, encoding="utf-8")
print("italian_dante_commedia", len(t), len(t.split()))
