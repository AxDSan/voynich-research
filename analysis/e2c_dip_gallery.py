"""E2c - contact sheets of detected pen-dip events (scan crops), to check by eye that the
events are changes of ink on the page and not artefacts of registration or measurement.
Each row: the two words before the event, the boundary (red tick), the two words after."""
import os, sys
import numpy as np
import voynich as v
VS = v.ROOT / "external/voynich-spatial/vms-spatial"
sys.path.insert(0, str(VS))
os.environ.setdefault("VMS_SPATIAL_IMAGES", str(v.ROOT / "data/beinecke_scans"))
from PIL import Image, ImageDraw
from vmsspatial.bundle import load_bundle
from vmsspatial.images import Mapping, page_image, registration
from vmsspatial.manuscript import Manuscript
import e2b_pen_dips as e

def gallery(sel, toks, name, title, W=1500, H=120):
    ms = Manuscript.load(); app = load_bundle("sensitivity", warp="recorded")
    idx = {t["id"]: k for k, t in enumerate(app["spatialReview"]["tokens"])}
    sheet = Image.new("RGB", (W, (H + 4) * len(sel)), "white")
    cache = {}
    for row, i in enumerate(sel):
        t = toks[i]
        rec = registration(t["page"], "beinecke", app, ms)
        if t["page"] not in cache:
            cache.clear(); cache[t["page"]] = page_image(t["page"], "beinecke", rec.get("image_id"))
        img = cache[t["page"]]
        m = Mapping(rec, str(t["locus"]))
        span = [j for j in range(i - 3, i + 3) if 0 <= j < len(toks) and toks[j]["page"] == t["page"] and toks[j]["locus"] == t["locus"] and toks[j]["id"] in idx and app["geometry"][idx[toks[j]["id"]]]]
        bx = np.array([m.box_to_image(app["geometry"][idx[toks[j]["id"]]]) for j in span])
        x0, y0, x1, y1 = int(bx[:, 0].min() - 20), int(bx[:, 1].min() - 25), int(bx[:, 2].max() + 20), int(bx[:, 3].max() + 25)
        crop = Image.fromarray(img[max(0, y0):y1, max(0, x0):x1])
        sc = min(W / crop.width, H / crop.height)
        crop = crop.resize((int(crop.width * sc), int(crop.height * sc)), Image.LANCZOS)
        sheet.paste(crop, (0, row * (H + 4)))
        ba = m.box_to_image(app["geometry"][idx[toks[i - 1]["id"]]]); bb = m.box_to_image(app["geometry"][idx[t["id"]]])
        xb = int(((ba[2] + bb[0]) / 2 - max(0, x0)) * sc)
        d = ImageDraw.Draw(sheet)
        d.line([(xb, row * (H + 4)), (xb, row * (H + 4) + 14)], fill=(255, 0, 0), width=3)
        d.line([(xb, row * (H + 4) + H - 14), (xb, row * (H + 4) + H)], fill=(255, 0, 0), width=3)
        d.text((crop.width + 8, row * (H + 4) + 4), f"{t['page']} {v.decode(toks[i-1]['w'])} | {v.decode(t['w'])}", fill=(0, 0, 0))
    sheet.save(v.ROOT / "analysis/figs" / name)
    print("wrote", name, title)

if __name__ == "__main__":
    toks = e.load_tokens("ink_core"); res, _ = e.detrend(toks); s = e.steps(toks, res)
    dip, zd, _ = e.events(s, +1); drop, zr, _ = e.events(s, -1)
    ok = lambda i: toks[i]["before"] == "certain" and toks[i]["lang"] == "B" and toks[i]["w"] and toks[i - 1]["w"]
    D = [i for i in np.where(dip)[0] if ok(i)]
    rng = np.random.default_rng(1)
    top = sorted(D, key=lambda i: -zd[i])[:14]
    mid = [int(x) for x in rng.choice([i for i in D if 2.0 <= zd[i] < 2.6], 14, replace=False)]
    R = [i for i in np.where(drop)[0] if ok(i)]
    gallery(top, toks, "e2_dips_strongest.png", "14 strongest dips, Currier B")
    gallery(mid, toks, "e2_dips_typical.png", "14 random dips at 2.0-2.6 SD, Currier B")
    gallery(sorted(R, key=lambda i: -zr[i])[:10], toks, "e2_drops_strongest.png", "10 strongest drops, Currier B")
