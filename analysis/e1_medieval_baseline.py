"""E1 - the control the gap result was missing: real handwritten text.

Question.  In the Voynich MS the link between the last glyph of a word and the first glyph of
the next weakens as the gap between them widens.  Real scribes also space words unevenly, and
not at random: function words are written close to what follows.  Does a real, meaningful,
copied text therefore show the same gap dependence?

Data (data/medieval/, see MANIFEST.md):
  PS101  ORIFLAMMS "PsautierIMS": Psalm 101 in 48 Latin manuscripts, 11th-15th c., with the
         inter-word spaces measured by the ORIFLAMMS project (Stutzmann's word-spacing study):
         space length / mean character width of the page, and a part-of-speech tag per word.
  GW     George Washington letterbook, 20 pages, 18th-c. English secretary copy, word boxes
         drawn around the ink (gap = distance between boxes / median box height of the page).

Statistic, identical for all texts: the pointwise mutual information (bits) of the pair
(last letter of word, first letter of next word), averaged per gap quintile.  Its mean over
all pairs is the edge coupling.  The PMI table comes from a large text in the same language
(Latin: Vulgate NT; English: KJV NT), so a short text can be scored; for Voynichese and for GW
it is also cross-fitted on the text itself (10 folds by page).  Quintiles are taken within
manuscript (PS101) or within dialect / corpus.
"""
import json
import math
import sys
from collections import Counter, defaultdict

import numpy as np

import langs
import voynich as v
from gapdata import pairs as voynich_pairs

rng = np.random.default_rng(11)
MED = v.ROOT / "data/medieval"


def pmi_table(pairs, alpha=0.5):
    ab, a, b = Counter(pairs), Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    n, na, nb = len(pairs), len(a), len(b)

    def f(x, y):
        pxy = (ab[(x, y)] + alpha) / (n + alpha * na * nb)
        px = (a[x] + alpha * nb) / (n + alpha * na * nb)
        py = (b[y] + alpha * na) / (n + alpha * na * nb)
        return math.log2(pxy / (px * py))
    return f


def external_table(lang):
    ps = []
    for ln in langs.load(lang):
        ws = ln.split()
        ps += [(a[-1], b[0]) for a, b in zip(ws, ws[1:])]
    return pmi_table(ps), len(ps)


def crossfit(pairs, groups):
    folds = {g: k % 10 for k, g in enumerate(sorted(set(groups)))}
    out = np.zeros(len(pairs))
    for f in range(10):
        tab = pmi_table([p for p, g in zip(pairs, groups) if folds[g] != f])
        for i, (p, g) in enumerate(zip(pairs, groups)):
            if folds[g] == f:
                out[i] = tab(*p)
    return out


def by_quintile(score, q, cluster, n_boot=2000):
    """mean score per quintile, slope of the score on the quintile index, both with a cluster
    bootstrap (clusters = pages, or text positions for the 48 copies of one psalm)."""
    cl = sorted(set(cluster))
    idx = defaultdict(list)
    for i, c in enumerate(cluster):
        idx[c].append(i)

    def est(ii):
        m = [score[ii][q[ii] == k].mean() if (q[ii] == k).any() else np.nan for k in range(5)]
        return m + [np.polyfit(q[ii], score[ii], 1)[0], score[ii].mean()]
    obs = est(np.arange(len(score)))
    bs = np.array([est(np.concatenate([idx[cl[k]] for k in rng.integers(0, len(cl), len(cl))])) for _ in range(n_boot)])
    lo, hi = np.nanpercentile(bs, 2.5, axis=0), np.nanpercentile(bs, 97.5, axis=0)
    return dict(quintiles=[float(x) for x in obs[:5]], q_lo=[float(x) for x in lo[:5]], q_hi=[float(x) for x in hi[:5]],
                slope=float(obs[5]), slope_ci=[float(lo[5]), float(hi[5])], mean=float(obs[6]), mean_ci=[float(lo[6]), float(hi[6])], n=len(score))


def show(name, r):
    print(f"   {name:46s} n={r['n']:6d}  mean {r['mean']:+.3f} [{r['mean_ci'][0]:+.3f}, {r['mean_ci'][1]:+.3f}]  by gap quintile: "
          + " ".join(f"{x:+.3f}" for x in r["quintiles"]) + f"   slope per quintile {r['slope']:+.4f} [{r['slope_ci'][0]:+.4f}, {r['slope_ci'][1]:+.4f}]")


def load_psalter():
    import openpyxl
    from lxml import etree
    sys.path.insert(0, str(MED / "oriflamms_psautier_ims"))
    import convert as c
    ents = c.load_entities(c.DTD)
    xml = c.expand_entities(open(c.MERGED, encoding="utf-8").read(), ents).replace("xml:id=", "xid=")
    root = etree.fromstring(xml.encode("utf-8"), etree.XMLParser(huge_tree=True, remove_comments=True, recover=True))
    forms = {w.get("xid"): c.norm_form(c.render(w, "expan")) for w in root.iter(c.TEI + "w")}
    wb = openpyxl.load_workbook(MED / "oriflamms_psautier_ims/src/Word-Spacing/PsautiersIMS-stats20171220_0956.xlsx", read_only=True)
    rows = list(wb["Raw Data"].iter_rows(values_only=True))
    h = rows[0]
    R = [dict(zip(h, r)) for r in rows[1:]]
    out = []
    occ = Counter()
    for a, b in zip(R, R[1:]):
        if a["MS-shelfmark"] != b["MS-shelfmark"] or a["Page-ID"] != b["Page-ID"]:
            continue
        wa, wb_ = forms.get(a["Word-ID"]), forms.get(b["Word-ID"])
        g = a["right_space_on_char_width"]
        if not wa or not wb_ or not isinstance(g, (int, float)) or a["right-rx"] != b["left-rx"]:
            continue
        occ[(a["MS-shelfmark"], wa, wb_)] += 1
        out.append(dict(ms=a["MS-shelfmark"], date=a["date-notBefore"], a=wa, b=wb_, cat=a["word_category"], catb=b["word_category"], gap=float(g),
                        pos=(wa, wb_, occ[(a["MS-shelfmark"], wa, wb_)])))
    return out


def load_gw():
    rows = [json.loads(l) for l in open(MED / "gw_20p_wannot/words.jsonl")]
    hmed = {}
    for p in {r["page"] for r in rows}:
        hmed[p] = float(np.median([r["y1"] - r["y0"] for r in rows if r["page"] == p]))
    out = []
    for a, b in zip(rows, rows[1:]):
        if a["page"] != b["page"] or a["line"] != b["line"]:
            continue
        wa = "".join(ch for ch in a["text"].lower() if ch.isalpha())
        wb_ = "".join(ch for ch in b["text"].lower() if ch.isalpha())
        if not wa or not wb_:
            continue
        punct = not a["text"][-1].isalnum()
        out.append(dict(page=a["page"], a=wa, b=wb_, gap=(b["x0"] - a["x1"]) / hmed[a["page"]], punct=punct))
    return out


def within_rank(values, groups):
    """percentile rank of each value within its group, and the quintile index 0..4."""
    r = np.zeros(len(values))
    idx = defaultdict(list)
    for i, g in enumerate(groups):
        idx[g].append(i)
    for ii in idx.values():
        x = np.array([values[i] for i in ii])
        r[ii] = (np.argsort(np.argsort(x, kind="stable"), kind="stable") + 0.5) / len(ii)
    return r, np.minimum((r * 5).astype(int), 4)


if __name__ == "__main__":
    out = {}
    lat, n_lat = external_table("latin_vulgate")
    eng, n_eng = external_table("english")
    print(f"external PMI tables: Latin Vulgate NT {n_lat} pairs, English KJV NT {n_eng} pairs")

    # ---------------- Psalm 101, 48 manuscripts
    P = load_psalter()
    ms = [p["ms"] for p in P]
    rank, q = within_rank([p["gap"] for p in P], ms)
    print(f"\n== PS101: {len(P)} word pairs with a measured space, {len(set(ms))} manuscripts, {len({p['pos'] for p in P})} distinct text positions; "
          f"median space {np.median([p['gap'] for p in P]):.2f} character widths")
    # (A) how much of the spacing is a property of the text?
    by_pos = defaultdict(list)
    for p, r in zip(P, rank):
        by_pos[p["pos"]].append(r)
    use = {k: x for k, x in by_pos.items() if len(x) >= 10}
    grand = np.mean([r for x in use.values() for r in x])
    ssb = sum(len(x) * (np.mean(x) - grand) ** 2 for x in use.values())
    sst = sum((r - grand) ** 2 for x in use.values() for r in x)
    k_, n_ = len(use), sum(len(x) for x in use.values())
    msb, msw = ssb / (k_ - 1), (sst - ssb) / (n_ - k_)
    n0 = (n_ - sum(len(x) ** 2 for x in use.values()) / n_) / (k_ - 1)
    icc = (msb - msw) / (msb + (n0 - 1) * msw)
    print(f"   (A) share of the variance of the within-manuscript space rank that belongs to the text position (ICC, {k_} positions in >= 10 MSS): {icc:.3f}")
    cat = defaultdict(list)
    for p, r in zip(P, rank):
        cat[p["cat"]].append(r)
    cats = sorted(((np.mean(x), c_, len(x)) for c_, x in cat.items() if c_ and len(x) >= 80))
    print("       mean space rank after a word of each class (0.5 = average): " + "  ".join(f"{c_} {m:.2f} (n={n})" for m, c_, n in cats))
    out["ps101"] = dict(n=len(P), manuscripts=len(set(ms)), positions=len({p['pos'] for p in P}), icc_position=float(icc), rank_by_class={c_: [float(m), n] for m, c_, n in cats})
    # (B) edge coupling by gap
    sc = np.array([lat(p["a"][-1], p["b"][0]) for p in P])
    r = by_quintile(sc, q, [p["pos"] for p in P])
    show("PS101 Latin, PMI from the Vulgate, 48 MSS", r)
    out["ps101"]["pmi"] = r
    late = np.array([isinstance(p["date"], (int, float)) and p["date"] >= 1375 for p in P])
    if late.sum() > 500:
        r2 = by_quintile(sc[late], q[late], [p["pos"] for p, l in zip(P, late) if l])
        show("   of which manuscripts dated 1375 or later", r2)
        out["ps101"]["pmi_late"] = r2
    nop = np.array([p["cat"] != "PREP" for p in P])
    r3 = by_quintile(sc[nop], q[nop], [p["pos"] for p, l in zip(P, nop) if l])
    show("   without pairs that begin with a preposition", r3)
    out["ps101"]["pmi_no_prep"] = r3

    # ---------------- George Washington letterbook
    G = load_gw()
    gp = [g["page"] for g in G]
    gq = np.searchsorted(np.quantile([g["gap"] for g in G], [.2, .4, .6, .8]), [g["gap"] for g in G])
    pairs = [(g["a"][-1], g["b"][0]) for g in G]
    print(f"\n== GW: {len(G)} word pairs on one line, 20 pages; median gap {np.median([g['gap'] for g in G]):.2f} box heights; {sum(g['punct'] for g in G)} pairs have punctuation between")
    out["gw"] = dict(n=len(G))
    m = np.array([not g["punct"] for g in G])
    for name, sc_ in (("GW English, PMI from the KJV", np.array([eng(*p) for p in pairs])), ("GW English, PMI cross-fitted on GW itself", crossfit(pairs, gp))):
        r = by_quintile(sc_, gq, gp)
        show(name, r)
        out["gw"][name] = r
        r = by_quintile(sc_[m], gq[m], [p for p, k in zip(gp, m) if k])
        show("   without pairs separated by punctuation", r)
        out["gw"][name + ", no punctuation"] = r
    punct_share = [float(np.mean([G[i]["punct"] for i in np.where(gq == k)[0]])) for k in range(5)]
    print("       share of pairs with punctuation between, by gap quintile: " + " ".join(f"{100 * s:.0f}%" for s in punct_share))
    out["gw"]["punct_share_by_quintile"] = punct_share
    fw = {"the", "of", "to", "and", "a", "in", "for", "at", "by", "with", "on", "from", "as", "his", "my", "your", "an", "i", "be", "is", "are", "was", "it", "that", "this", "you", "he", "we", "not", "or"}
    grank, _ = within_rank([g["gap"] for g in G], gp)
    isf = np.array([g["a"] in fw for g in G])
    print(f"       mean gap rank after a function word {grank[isf].mean():.3f} (n={int(isf.sum())}) against {grank[~isf].mean():.3f} after other words")
    out["gw"]["rank_after_function_word"] = [float(grank[isf].mean()), float(grank[~isf].mean())]

    # ---------------- Voynichese, same statistic
    print("\n== Voynich, same statistic (PMI cross-fitted by page, quintiles within dialect, certain spaces)")
    VP = [p for p in voynich_pairs() if p.boundary == "certain"]
    out["voynich"] = {}
    for lang in "AB":
        S = [p for p in VP if p.lang == lang]
        sc_ = crossfit([(p.a[-1], p.b[0]) for p in S], [p.page for p in S])
        vq = np.searchsorted(np.quantile([p.gap for p in S], [.2, .4, .6, .8]), [p.gap for p in S])
        r = by_quintile(sc_, vq, [p.page for p in S])
        show(f"Voynich {lang}", r)
        out["voynich"][lang] = r
    json.dump(out, open(v.OUT / "e1_medieval_baseline.json", "w"), indent=1, default=float)
