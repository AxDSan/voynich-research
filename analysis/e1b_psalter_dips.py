"""E1b - where do real copyists recharge the pen?

Control for E2.  In Currier B the edge coupling is missing exactly at pen dips.  One way out
for a "copied text" reading: the copyist dips at boundaries between textual units, so the
dip marks the boundary and does not cause anything.  That presupposes that copyists place
their dips by the text.  48 scribes copying the same Psalm 101 (ORIFLAMMS PsautierIMS, page
images and word zones) show whether they do:

  - ink contrast per word, measured as in E2a; quadratic page trend and word length removed;
  - dips = upward steps of the two-word median beyond 2 robust SDs (per manuscript), drops =
    the mirror image;
  - dip rate by the syntactic tightness of the junction (after a preposition; by the measured
    space, within manuscript), at line starts, after punctuation;
  - is a dip a property of the text position?  (intraclass correlation of the dip indicator
    over the 48 copies of the same junction).
"""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

import voynich as v

VS = v.ROOT / "external/voynich-spatial/vms-spatial"
sys.path.insert(0, str(VS))
from PIL import Image  # noqa: E402
from vmsspatial.ink import binarize, channel  # noqa: E402

MED = v.ROOT / "data/medieval/oriflamms_psautier_ims"
K, THETA = 2, 2.0
rng = np.random.default_rng(3)
Image.MAX_IMAGE_PIXELS = None


def measure():
    import openpyxl
    wb = openpyxl.load_workbook(MED / "src/Word-Spacing/PsautiersIMS-stats20171220_0956.xlsx", read_only=True)
    rows = list(wb["Raw Data"].iter_rows(values_only=True))
    h = rows[0]
    R = [dict(zip(h, r)) for r in rows[1:]]
    cache = {}
    out = []
    for k, r in enumerate(R):
        rec = dict(ms=r["MS-shelfmark"], page=r["Page-ID"], wid=r["Word-ID"], cat=r["word_category"], word=r["word"],
                   left=r["left_space_on_char_width"] if isinstance(r["left_space_on_char_width"], (int, float)) else None,
                   box=[r["Word-ulx"], r["Word-uly"], r["Word-lrx"], r["Word-lry"]], nchar=r["nb_char_of_word"], c=None)
        out.append(rec)
        p = MED / "src/img" / str(r["Image"])
        if str(r["Word-ID"]).startswith("pc") or not p.exists() or not all(isinstance(x, (int, float)) for x in rec["box"]):
            continue
        if r["Image"] not in cache:
            cache.clear()
            cache[r["Image"]] = np.asarray(Image.open(p).convert("RGB"))
            print("  image", r["Image"], cache[r["Image"]].shape, flush=True)
        img = cache[r["Image"]]
        x0, y0, x1, y1 = (int(t) for t in rec["box"])
        H = max(8, y1 - y0)
        pad = int(0.75 * H)
        X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(img.shape[1], x1 + pad), min(img.shape[0], y1 + pad)
        if X1 - X0 < 12 or Y1 - Y0 < 12:
            continue
        reg = img[Y0:Y1, X0:X1]
        ink, paint = binarize(reg, H / 2.0)
        lum = channel(reg, "lum")
        sl = (slice(y0 - Y0, y1 - Y0), slice(x0 - X0, x1 - X0))
        m, L, pm = ink[sl], lum[sl], paint[sl]
        n = int(m.sum())
        bg = L[~m & ~pm]
        if n < 30 or bg.size < 30 or pm.mean() > 0.03:
            continue
        vals = np.sort(L[m])
        rec["c"] = float((np.median(bg) - vals[:max(5, n // 4)].mean()) / np.median(bg))
    return out


def residual(W):
    res = np.full(len(W), np.nan)
    by = defaultdict(list)
    for i, w in enumerate(W):
        if w["c"] is not None:
            by[(w["ms"], w["page"])].append(i)
    for idx in by.values():
        if len(idx) < 25:
            continue
        x = np.array([(W[i]["box"][0] + W[i]["box"][2]) / 2 for i in idx], float)
        y = np.array([(W[i]["box"][1] + W[i]["box"][3]) / 2 for i in idx], float)
        n = np.array([W[i]["nchar"] or 0 for i in idx], float)
        c = np.array([W[i]["c"] for i in idx])
        x = (x - x.mean()) / (x.std() + 1e-9)
        y = (y - y.mean()) / (y.std() + 1e-9)
        X = np.c_[np.ones_like(x), x, y, x * x, x * y, y * y, n - n.mean()]
        wgt = np.ones_like(c)
        for _ in range(4):
            beta = np.linalg.lstsq(X * wgt[:, None], c * wgt, rcond=None)[0]
            e = c - X @ beta
            s = 1.4826 * np.median(np.abs(e - np.median(e))) + 1e-9
            wgt = (np.abs(e) < 2.5 * s).astype(float)
        res[idx] = c - X @ beta
    return res


def events(W, res):
    """z of the step statistic per manuscript; dips and drops as in e2b."""
    z = np.full(len(W), np.nan)
    words = [i for i, w in enumerate(W) if not str(w["wid"]).startswith("pc")]
    by = defaultdict(list)
    for i in words:
        by[(W[i]["ms"], W[i]["page"])].append(i)
    s = np.full(len(W), np.nan)
    for idx in by.values():
        run = []
        for i in idx + [None]:
            if i is not None and not np.isnan(res[i]):
                run.append(i)
                continue
            if len(run) >= 2 * K + 1:
                r = res[run]
                for k in range(K, len(run) - K + 1):
                    s[run[k]] = np.median(r[k:k + K]) - np.median(r[k - K:k])
            run = []
    for ms in {w["ms"] for w in W}:
        ii = [i for i in words if W[i]["ms"] == ms and not np.isnan(s[i])]
        if len(ii) < 40:
            continue
        sd = 1.4826 * np.median(np.abs(s[ii] - np.median(s[ii]))) + 1e-9
        z[ii] = s[ii] / sd
    dip = np.zeros(len(W), bool)
    drop = np.zeros(len(W), bool)
    prev = {}
    last = None
    for i in words:
        prev[i] = last
        last = i
    nxt = {p: i for i, p in prev.items() if p is not None}
    for i in words:
        if np.isnan(z[i]):
            continue
        zl = z[prev[i]] if prev.get(i) is not None else np.nan
        zr = z[nxt[i]] if i in nxt else np.nan
        if z[i] >= THETA and (np.isnan(zl) or z[i] >= zl) and (np.isnan(zr) or z[i] > zr):
            dip[i] = True
        if -z[i] >= THETA and (np.isnan(zl) or -z[i] >= -zl) and (np.isnan(zr) or -z[i] > -zr):
            drop[i] = True
    return z, dip, drop


def rate(flag, idx):
    idx = np.asarray(idx, int)
    k, n = int(flag[idx].sum()), len(idx)
    p = k / max(1, n)
    se = (p * (1 - p) / max(1, n)) ** 0.5
    return dict(n=n, rate=p, lo=max(0.0, p - 1.96 * se), hi=p + 1.96 * se)


if __name__ == "__main__":
    cache_file = v.OUT / "e1b_psalter_darkness.json"
    if cache_file.exists():
        W = json.load(open(cache_file))
    else:
        W = measure()
        json.dump(W, open(cache_file, "w"))
    res = residual(W)
    z, dip, drop = events(W, res)
    ok = ~np.isnan(z)
    print(f"words {len(W)}; with a darkness residual {int((~np.isnan(res)).sum())}; positions with a step statistic {int(ok.sum())}; dips {int(dip.sum())}, drops {int(drop.sum())} "
          f"(one dip per {ok.sum() / max(1, dip.sum()):.1f} words)")
    out = dict(n_words=len(W), n_positions=int(ok.sum()), dips=int(dip.sum()), drops=int(drop.sum()))
    # context of each position: the word before it (previous row), the space, the class
    ctx = defaultdict(list)
    gap, gms, gidx = [], [], []
    posdip = defaultdict(list)
    occ = Counter()
    for i in range(1, len(W)):
        if not ok[i]:
            continue
        a, b = W[i - 1], W[i]
        if a["ms"] != b["ms"] or a["page"] != b["page"]:
            continue
        if str(a["wid"]).startswith("pc"):
            ctx["after punctuation"].append(i)
            continue
        if b["left"] is None:
            new_line = abs(b["box"][1] - a["box"][1]) > 0.5 * (b["box"][3] - b["box"][1]) if all(isinstance(t, (int, float)) for t in a["box"]) else False
            ctx["line start" if new_line else "no measurable space"].append(i)
            continue
        ctx["within line, measured space"].append(i)
        ctx["   after a preposition" if a["cat"] == "PREP" else "   after any other word"].append(i)
        gap.append(b["left"])
        gms.append(b["ms"])
        gidx.append(i)
        occ[(b["ms"], a["word"], b["word"])] += 1
        posdip[(a["word"], b["word"], occ[(b["ms"], a["word"], b["word"])])].append(i)
    print("\n== share of positions that start a dip | a drop, by context")
    out["context"] = {}
    for name in ("within line, measured space", "   after a preposition", "   after any other word", "line start", "after punctuation", "no measurable space"):
        d, r = rate(dip, ctx[name]), rate(drop, ctx[name])
        out["context"][name.strip()] = dict(dip=d, drop=r)
        print(f"   {name:30s} n={d['n']:5d}  dip {100 * d['rate']:4.1f}% [{100 * d['lo']:.1f}, {100 * d['hi']:.1f}]   drop {100 * r['rate']:4.1f}%")
    # by measured space, quintiles within manuscript
    gap, gidx = np.array(gap), np.array(gidx)
    rank = np.zeros(len(gap))
    for ms in set(gms):
        m = np.array([g == ms for g in gms])
        rank[m] = (np.argsort(np.argsort(gap[m])) + 0.5) / m.sum()
    q = np.minimum((rank * 5).astype(int), 4)
    print("   by space quintile within manuscript (narrow to wide): dip " + " ".join(f"{100 * dip[gidx[q == k]].mean():.1f}%" for k in range(5))
          + "   drop " + " ".join(f"{100 * drop[gidx[q == k]].mean():.1f}%" for k in range(5)))
    out["by_space_quintile"] = dict(dip=[float(dip[gidx[q == k]].mean()) for k in range(5)], drop=[float(drop[gidx[q == k]].mean()) for k in range(5)],
                                    n=[int((q == k).sum()) for k in range(5)])
    # is a dip a property of the junction in the text?
    use = {k: ii for k, ii in posdip.items() if len(ii) >= 10}
    for name, fl in (("dip", dip), ("drop", drop)):
        grand = np.mean([fl[i] for ii in use.values() for i in ii])
        k_, n_ = len(use), sum(len(ii) for ii in use.values())
        ssb = sum(len(ii) * (fl[ii].mean() - grand) ** 2 for ii in use.values())
        sst = sum((fl[i] - grand) ** 2 for ii in use.values() for i in ii)
        msb, msw = ssb / (k_ - 1), (sst - ssb) / (n_ - k_)
        n0 = (n_ - sum(len(ii) ** 2 for ii in use.values()) / n_) / (k_ - 1)
        icc = (msb - msw) / (msb + (n0 - 1) * msw)
        # permutation null: shuffle the indicator within manuscript
        null = []
        allidx = np.array([i for ii in use.values() for i in ii])
        msof = np.array([W[i]["ms"] for i in allidx])
        for _ in range(300):
            f2 = fl.copy()
            for ms in set(msof):
                m = allidx[msof == ms]
                f2[m] = fl[rng.permutation(m)]
            ssb2 = sum(len(ii) * (f2[ii].mean() - grand) ** 2 for ii in use.values())
            msb2, msw2 = ssb2 / (k_ - 1), (sst - ssb2) / (n_ - k_)
            null.append((msb2 - msw2) / (msb2 + (n0 - 1) * msw2))
        print(f"   {name}: share of variance that belongs to the junction in the text (ICC over {k_} junctions in >= 10 copies) {icc:+.4f}; "
              f"shuffled within manuscript {np.mean(null):+.4f} ± {np.std(null):.4f}")
        out[f"icc_{name}"] = dict(icc=float(icc), null_mean=float(np.mean(null)), null_sd=float(np.std(null)), junctions=k_)
    json.dump(out, open(v.OUT / "e1b_psalter_dips.json", "w"), indent=1, default=float)
