"""E2a - per-word ink darkness and stroke width on the Beinecke full-resolution scans.

Uses the vms-spatial registration (recorded word rectangle -> scan pixels) and its Sauvola
binarisation, and adds what the shipped ink product does not record: how dark and how wide
the strokes of each word are.  A freshly charged quill writes darker and wider; the charge
runs down over the following words; the next dip shows as an abrupt step up.

Per located rectangle (unit):
  bg        median luminance of the parchment (non-ink, non-paint pixels) around the word
  ink_med   median luminance of the ink pixels
  ink_core  mean luminance of the darkest quarter of the ink pixels (stroke centres)
  sw        stroke width / line height: twice the mean distance-transform value on the
            ridge of the ink mask
  n_ink, paint (share of paint pixels in the box)
Output: out/e2_ink_darkness.json.gz (columns, one row per unit, keyed by review token id).
"""
import gzip
import json
import math
import os
import sys
import time

import numpy as np

import voynich as v

VS = v.ROOT / "external/voynich-spatial/vms-spatial"
sys.path.insert(0, str(VS))
os.environ.setdefault("VMS_SPATIAL_IMAGES", str(v.ROOT / "data/beinecke_scans"))

import cv2  # noqa: E402
from vmsspatial.bundle import load_bundle  # noqa: E402
from vmsspatial.geometry import line_units, _pages  # noqa: E402
from vmsspatial.images import Mapping, page_image, registration  # noqa: E402
from vmsspatial.ink import DEFAULTS, binarize, channel, page_heights  # noqa: E402
from vmsspatial.manuscript import Manuscript  # noqa: E402

FIELDS = ("id_first", "id_last", "page", "line", "x0", "x1", "bg", "ink_med", "ink_core", "sw", "n_ink", "paint", "H_img")
K3 = np.ones((3, 3), np.uint8)


def measure_line(img, mapping, units, H_frame):
    p = DEFAULTS
    boxes = np.array([mapping.box_to_image(u["box"]) for u in units])
    xm = float(np.mean([(u["box"][0] + u["box"][2]) / 2 for u in units]))
    ym = float(np.mean([(u["box"][1] + u["box"][3]) / 2 for u in units]))
    H = H_frame * mapping.scale(xm, ym)
    win = max(15, int(round(p["sauvola_window_H"] * H)) | 1)
    pad = 0.35 * H
    X0 = max(0, int(math.floor(boxes[:, 0].min() - pad - win)))
    Y0 = max(0, int(math.floor(boxes[:, 1].min() - pad - win)))
    X1 = min(img.shape[1], int(math.ceil(boxes[:, 2].max() + pad + win)))
    Y1 = min(img.shape[0], int(math.ceil(boxes[:, 3].max() + pad + win)))
    if X1 - X0 < 8 or Y1 - Y0 < 8:
        return [None] * len(units)
    region = img[Y0:Y1, X0:X1]
    ink, paint = binarize(region, H, p)
    lum = channel(region, "lum")
    dt = cv2.distanceTransform(ink.astype(np.uint8), cv2.DIST_L2, 3)
    ridge = ink & (dt >= cv2.dilate(dt, K3) - 1e-6)
    out = []
    for b in boxes:
        x0, y0 = int(max(0, math.floor(b[0] - X0))), int(max(0, math.floor(b[1] - Y0 - 0.2 * H)))
        x1, y1 = int(min(ink.shape[1], math.ceil(b[2] - X0))), int(min(ink.shape[0], math.ceil(b[3] - Y0 + 0.2 * H)))
        if x1 - x0 < 3 or y1 - y0 < 3:
            out.append(None)
            continue
        m = ink[y0:y1, x0:x1]
        L = lum[y0:y1, x0:x1]
        pm = paint[y0:y1, x0:x1]
        n = int(m.sum())
        bgpix = L[~m & ~pm]
        if n < 20 or bgpix.size < 20:
            out.append(None)
            continue
        vals = np.sort(L[m])
        rd = dt[y0:y1, x0:x1][ridge[y0:y1, x0:x1]]
        out.append(dict(x0=float(b[0]), x1=float(b[2]), bg=float(np.median(bgpix)), ink_med=float(np.median(vals)),
                        ink_core=float(vals[:max(5, n // 4)].mean()), sw=float(2.0 * rd.mean() / H) if rd.size else None,
                        n_ink=n, paint=float(pm.mean()), H_img=float(H)))
    return out


if __name__ == "__main__":
    ms = Manuscript.load()
    app = load_bundle("sensitivity", warp="recorded")
    tok = app["spatialReview"]["tokens"]
    units = line_units(app, ms, orientations="horizontal")
    H_of = page_heights(app, ms, "horizontal")
    cols = {f: [] for f in FIELDS}
    want = set(sys.argv[1].split(",")) if len(sys.argv) > 1 else None
    t0 = time.time()
    for pg in _pages(ms):
        folio = pg["folio"]
        if want and folio not in want:
            continue
        slots = [l for l in range(pg["start_line"], pg["end_line"]) if units[l]]
        if not slots:
            continue
        rec = registration(folio, "beinecke", app, ms)
        if not rec.get("ok"):
            print(folio, "registration failed", flush=True)
            continue
        try:
            img = page_image(folio, "beinecke", rec.get("image_id"))
        except Exception as e:  # noqa: BLE001
            print(folio, "image unavailable:", e, flush=True)
            continue
        k = 0
        for l in slots:
            m = Mapping(rec, str(app["lines"][l]["locus"]))
            for u, r in zip(units[l], measure_line(img, m, units[l], H_of[pg["index"]])):
                if r is None:
                    continue
                r.update(id_first=tok[u["first"]]["id"], id_last=tok[u["last"]]["id"], page=folio, line=l)
                for f in FIELDS:
                    cols[f].append(r[f])
                k += 1
        print(f"{folio}: {len(slots)} lines, {k} units, {time.time() - t0:.0f}s", flush=True)
    name = "e2_ink_darkness.json.gz" if not want else "e2_ink_darkness_test.json.gz"
    with gzip.open(v.OUT / name, "wt") as f:
        json.dump(cols, f)
    print("units:", len(cols["page"]))
