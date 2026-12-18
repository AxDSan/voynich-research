"""Render the investigation summary as a poster image (Pillow).

Content: what was done, and what it said -- without the 'current state' block.
Page height is fitted to the content; the type scale is the largest that still fits a
2480 x ~2100 sheet.
"""
import glob
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = 2480
MARGIN = 120
GUTTER = 96
COL_W = (W - 2 * MARGIN - GUTTER) // 2

BG = (247, 242, 230)
INK = (36, 28, 20)
MUTED = (107, 92, 73)
ACCENT = (138, 43, 24)
RULE = (211, 195, 164)
DARK = (36, 28, 20)
CREAM = (243, 236, 221)
GOLD = (203, 168, 112)


def font(*pats):
    for pat in pats:
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[0]
    raise SystemExit("font not found: %r" % (pats,))


FILES = {
    "r": font("/usr/share/fonts/google-noto/NotoSerif-Regular.ttf", "/usr/share/fonts/**/NotoSerif[wght].ttf"),
    "b": font("/usr/share/fonts/google-noto/NotoSerif-Bold.ttf"),
    "i": font("/usr/share/fonts/google-noto/NotoSerif-Italic.ttf"),
    "m": font("/usr/share/fonts/adobe-source-code-pro-fonts/SourceCodePro-Medium.otf"),
}


class Type:
    def __init__(self, s):
        self.s = s
        px = lambda n: max(9, int(n * s))
        self.body = ImageFont.truetype(FILES["r"], px(27))
        self.bold = ImageFont.truetype(FILES["b"], px(27))
        self.ital = ImageFont.truetype(FILES["i"], px(27))
        self.mono = ImageFont.truetype(FILES["m"], px(22))
        self.kick = ImageFont.truetype(FILES["b"], px(17))
        self.h1 = ImageFont.truetype(FILES["b"], px(96))
        self.h2 = ImageFont.truetype(FILES["i"], px(40))
        self.title = ImageFont.truetype(FILES["b"], px(52))
        self.big = ImageFont.truetype(FILES["b"], px(44))
        self.lead = px(37)

    def of(self, style):
        return {"r": self.body, "b": self.bold, "m": self.mono, "i": self.ital}[style]


def parse(s):
    out, buf, style, i = [], "", "r", 0
    while i < len(s):
        if s.startswith("**", i):
            if buf:
                out.append((buf, style))
            buf, style = "", ("r" if style == "b" else "b")
            i += 2
        elif s[i] == "`":
            if buf:
                out.append((buf, style))
            buf, style = "", ("r" if style == "m" else "m")
            i += 1
        else:
            buf += s[i]
            i += 1
    if buf:
        out.append((buf, style))
    return out


def tokens(segs):
    """Character-level re-tokenisation, so a style change inside a word does not insert a space."""
    chars = [(c, st) for text, st in segs for c in text]
    out, cur, space = [], [], True
    for c, st in chars:
        if c == " ":
            if cur:
                out.append(("".join(cur), cur_st, space))
                cur, space = [], True
            else:
                space = True
            continue
        if not cur:
            cur_st = st
        cur.append(c)
    if cur:
        out.append(("".join(cur), cur_st, space))
    return out


def wrap(segs, t, width):
    line, lines, x = [], [], 0.0
    for w, st, sp in tokens(segs):
        f = t.of(st)
        wd = f.getlength(w) + (f.getlength(" ") if sp else 0)
        if line and x + wd > width:
            lines.append(line)
            line, x = [], 0.0
            wd = f.getlength(w)
        line.append((w, st, sp))
        x += wd
    if line:
        lines.append(line)
    return lines


def draw_line(d, x, y, line, t, fill):
    for w, st, sp in line:
        f = t.of(st)
        if sp:
            x += f.getlength(" ")
        d.text((x, y), w, font=f, fill=fill)
        x += f.getlength(w)


def tracked(d, x, y, text, f, fill, track):
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + track


class Col:
    def __init__(self, d, t, x, y, w):
        self.d, self.t, self.x, self.y, self.w = d, t, x, y, w

    def kicker(self, s, gap_after=None):
        t = self.t
        tracked(self.d, self.x, self.y, s.upper(), t.kick, ACCENT, 3.2 * t.s)
        self.y += int(30 * t.s) + (int(18 * t.s) if gap_after is None else gap_after)

    def para(self, s, fill=INK, gap=None):
        t = self.t
        for ln in wrap(parse(s), t, self.w):
            draw_line(self.d, self.x, self.y, ln, t, fill)
            self.y += t.lead
        self.y += int(17 * t.s) if gap is None else gap

    def bullets(self, items, gap=None):
        t = self.t
        ind = int(30 * t.s)
        for s in items:
            self.d.ellipse([self.x + int(2 * t.s), self.y + int(14 * t.s), self.x + int(9 * t.s), self.y + int(21 * t.s)], fill=ACCENT)
            for ln in wrap(parse(s), t, self.w - ind):
                draw_line(self.d, self.x + ind, self.y, ln, t, INK)
                self.y += t.lead
            self.y += int(13 * t.s) if gap is None else gap

    def numbered(self, items, gap=None):
        t = self.t
        ind = int(40 * t.s)
        for n, s in enumerate(items, 1):
            self.d.text((self.x, self.y - int(2 * t.s)), str(n), font=t.bold, fill=ACCENT)
            for ln in wrap(parse(s), t, self.w - ind):
                draw_line(self.d, self.x + ind, self.y, ln, t, INK)
                self.y += t.lead
            self.y += int(15 * t.s) if gap is None else gap

    def kv(self, rows, gap=None):
        t = self.t
        ind = int(215 * t.s)
        for k, v in rows:
            lines = wrap(parse(v), t, self.w - ind)
            self.d.text((self.x, self.y), k.upper(), font=t.kick, fill=MUTED)
            for j, ln in enumerate(lines):
                draw_line(self.d, self.x + ind, self.y + j * t.lead, ln, t, INK)
            self.y += max(1, len(lines)) * t.lead + (int(12 * t.s) if gap is None else gap)

    def rule(self, gap=None):
        t = self.t
        self.d.line([self.x, self.y, self.x + self.w, self.y], fill=RULE, width=max(1, int(1.5 * t.s)))
        self.y += int(26 * t.s) if gap is None else gap

    def space(self, h):
        self.y += int(h * self.t.s)


def render(scale, H):
    t = Type(scale)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    x = MARGIN
    y = MARGIN - 24
    tracked(d, x, y, "INVESTIGATION SUMMARY  ·  10 NOVEMBER 2026", t.kick, ACCENT, 3.2 * t.s)
    y += int(46 * t.s)
    d.text((x, y), "The Voynich Manuscript", font=t.h1, fill=INK)
    y += int(126 * t.s)
    d.text((x, y), "What was done, and what it said", font=t.h2, fill=MUTED)
    y += int(66 * t.s)
    d.line([x, y, W - MARGIN, y], fill=INK, width=max(2, int(2 * t.s)))
    d.line([x, y + int(5 * t.s), W - MARGIN, y + int(5 * t.s)], fill=RULE, width=max(1, int(1.2 * t.s)))

    top = y + int(52 * t.s)
    left = Col(d, t, MARGIN, top, COL_W)
    right = Col(d, t, MARGIN + COL_W + GUTTER, top, COL_W)

    c = left
    c.kicker("The run")
    c.kv([
        ("Model", "`anthropic/claude-fable-5-2` — the whole investigation"),
        ("Session", "10 Nov 2026, 04:37–19:40 UTC. **15 h 03 min** wall clock, including 5 h idle"),
        ("Goal block", "04:40–10:47 UTC — **22,004 s = 6 h 07 min** of autonomy"),
        ("Activity", "**5.4 h** with records; the rest is long compute"),
        ("Throughput", "**403** assistant messages, **11** user turns, 1.5 M tokens"),
    ])
    c.rule()
    c.kicker("What was built")
    c.bullets([
        "ZL3b plus three comparison transliterations, 225 page images, 204 full-resolution Beinecke scans",
        "per-word rectangles and ink measures, 49 papers, four literature surveys, the code of the published claimants (Naibbe, Timm–Schinner, v4j)",
        "seven normalised comparison languages, 38 writers of volunteer gibberish, 71 multilingual texts",
        "Psalm 101 in 48 Latin manuscripts with every space measured, and an 18th-century English letterbook",
        "~40 analysis scripts, an independent code review, every attack validated on known answers first",
    ])

    # verdict panel, height from its own content
    s = t.s
    pad = int(38 * s)
    ix = c.x + pad
    inner = c.w - 2 * pad
    cells = [("80%", "composed on the page; no message"), ("15%", "a notation outside every family tested"), ("<5%", "an ordinary language or classical cipher")]
    cw = (inner - int(24 * s)) / 3
    cell_lines = max(len(wrap(parse(lab), t, cw - int(6 * s))) for _, lab in cells)
    body_lines = len(wrap(parse("The evidence says there is most probably **nothing to decipher**."), t, inner))
    ph = (pad + int(44 * s) + int(70 * s) + body_lines * t.lead + int(16 * s) + int(60 * s) + cell_lines * int(32 * s) + int(12 * s) + pad)
    py = c.y + int(6 * s)
    d.rounded_rectangle([c.x, py, c.x + c.w, py + ph], radius=int(14 * s), fill=DARK)
    iy = py + pad
    tracked(d, ix, iy, "VERDICT", t.kick, GOLD, 3.2 * s)
    iy += int(44 * s)
    d.text((ix, iy), "Not deciphered.", font=t.title, fill=CREAM)
    iy += int(70 * s)
    for ln in wrap(parse("The evidence says there is most probably **nothing to decipher**."), t, inner):
        draw_line(d, ix, iy, ln, t, CREAM)
        iy += t.lead
    iy += int(16 * s)
    for k, (big, lab) in enumerate(cells):
        cx = ix + k * (cw + int(12 * s))
        d.text((cx, iy), big, font=t.big, fill=GOLD)
        for j, ln in enumerate(wrap(parse(lab), t, cw - int(6 * s))):
            draw_line(d, cx, iy + int(60 * s) + j * int(32 * s), ln, t, (214, 201, 178))
    c.y = py + ph

    c = right
    c.kicker("What supports it")
    c.numbered([
        "**The only link between neighbouring words weakens wherever writing was interrupted.** With 1 = average inside a line: **1.4** at the closest gaps, **0.7–0.8** at the widest, **0.3–0.4** across a drawing, **0.1** across a line break, and **0.5** at a pen dip for scribes 2 and 3 against **0.9** at the placebo.",
        "**Human gibberish shows the same link** (+0.059 bits). The Naibbe cipher and the self-citation generator show none or almost none.",
        "**Naibbe-type ciphers break blind:** 92–96% of letters on known answers. Voynichese yields 0.01–0.11 bits where a real cipher gives 0.2–0.5, and a content-free imitation reproduces most of it.",
        "**Glyph-for-letter decodes are as word-like as decodes of a meaningless imitation** — 40–73 points below a real cipher.",
        "**A word carries 0.035 bits about the next** — a ninth of the least ordered language tested.",
        "**Nothing follows the pictures.** Same-plant pages share less vocabulary than chance; the zodiac labels are neither a sequence nor a stock of names.",
    ])
    c.rule()
    c.kicker("Corrections made during the run")
    c.bullets([
        "The gap effect is **about half** what was first reported: mutual information confounded link strength with the mix of glyphs, and real scribes also space words by grammar.",
        "The link is **weakened, not missing**, at a pen dip — strength 0.49, not 0.",
    ])
    c.rule()
    c.kicker("What stays open")
    c.bullets([
        "Pen dips: scribes 2 and 3 only, one check does not confirm it, no control on a real manuscript.",
        "Untested: three or more letters per word, nulls, first-glyph alternation.",
        "The labels remain a distinct register (59% begin with **o**).",
    ])
    return img, max(left.y, right.y)


def render_final(scale, bottom):
    H = int(bottom + 190)
    img, _ = render(scale, H)
    t = Type(scale)
    d = ImageDraw.Draw(img)
    fy = H - 92
    d.line([MARGIN, fy - int(34 * t.s), W - MARGIN, fy - int(34 * t.s)], fill=RULE, width=max(1, int(1.2 * t.s)))
    d.text((MARGIN, fy), "REPORT.md  ·  RESOURCES.md  ·  analysis/out/tables.md  ·  11 figures in analysis/figs/", font=t.mono, fill=MUTED)
    return img, H


def lines_of(s, t, width):
    return wrap(parse(s), t, width)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / "figs" / "summary.png")
    best = None
    for s in [1.00 + 0.02 * k for k in range(14)]:       # 1.00 .. 1.26
        img, bottom = render(s, 3000)
        if bottom <= 2080:
            best = (s, bottom)
        else:
            break
    scale, bottom = best
    img, H = render_final(scale, bottom)
    img.save(out)
    print("scale %.2f  content bottom %.0f  page %dx%d  ->  %s" % (scale, bottom, W, H, out))
