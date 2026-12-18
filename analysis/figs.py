"""Figures for REPORT.md, drawn from the JSON files in analysis/out/. Missing inputs are skipped."""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import voynich as v


def load(name):
    p = v.OUT / name
    return json.loads(p.read_text()) if p.exists() else None


def save(fig, name):
    fig.tight_layout()
    fig.savefig(v.FIGS / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def pretty(k):
    return (k.replace("SYN-naibbe_nathist", "Naibbe cipher (Latin)").replace("SYN-selfcitation_timm", "self-citation generator")
            .replace("_", " "))


def fig_entropy():
    d = load("a01_basic_stats.json")
    if not d:
        return
    keys = [k for k in d if not k.startswith("VMS-bench") and "-IT" not in k and "-RF" not in k]
    keys.sort(key=lambda k: d[k]["h2"])
    fig, ax = plt.subplots(figsize=(8, 0.3 * len(keys) + 1))
    col = ["#b33" if k.startswith("VMS") else "#d90" if k.startswith("SYN") else "#369" for k in keys]
    ax.barh([pretty(k) for k in keys], [d[k]["h2"] for k in keys], color=col)
    ax.set_xlabel("conditional character entropy h2 (bits/char, space included, 30k words)")
    ax.set_title("Glyph predictability: Voynichese vs. languages and generators")
    save(fig, "fig01_entropy.png")


def fig_word_order():
    a, b = load("a05_word_order.json"), load("a09b_interior.json")
    if not a or not b:
        return
    names = [k for k in b if k in a or k.replace("VMS-all", "VMS-all") in a]
    amap = {"VMS-all": "VMS-all", "VMS-A": "VMS-A (herbal+pharma, scribe1)", "VMS-B": "VMS-B"}
    rows = []
    for k in b:
        ak = amap.get(k, k)
        if ak in a:
            rows.append((k, a[ak]["gain"]["1"], b[k]["I_interior"]))
    rows.sort(key=lambda r: r[2])
    fig, axs = plt.subplots(1, 2, figsize=(11, 0.33 * len(rows) + 1.2), sharey=True)
    col = ["#b33" if r[0].startswith("VMS") else "#d90" if r[0].startswith("SYN") else "#369" for r in rows]
    axs[0].barh([pretty(r[0]) for r in rows], [r[1] for r in rows], color=col)
    axs[0].set_xlabel("held-out word-bigram gain (bits/word)")
    axs[0].set_title("word identity predicts next word")
    axs[1].barh([pretty(r[0]) for r in rows], [r[2] for r in rows], color=col)
    axs[1].set_xlabel("char n-gram order information, interior words (bits/word)")
    axs[1].set_title("glyph-level model reading across spaces")
    save(fig, "fig02_word_order.png")


def fig_edge_controls():
    d = load("a15b_per_writer.json")
    if not d:
        return
    keys = sorted(d, key=lambda k: d[k]["wmean"])
    col = ["#b33" if k.startswith("Voynich") else "#2a2" if k.startswith("HUMAN") else "#d90" if k.startswith("SYN") else "#369" for k in keys]
    fig, axs = plt.subplots(1, 2, figsize=(12, 0.36 * len(keys) + 1.4), sharey=True)
    m = [d[k]["wmean"] for k in keys]
    err = [[d[k]["wmean"] - d[k]["ci"][0] for k in keys], [d[k]["ci"][1] - d[k]["wmean"] for k in keys]]
    axs[0].barh([pretty(k) for k in keys], m, xerr=err, color=col, ecolor="k", capsize=2)
    axs[0].set_xlabel("edge-glyph MI above within-line shuffle (bits)\nmean over 38 units of ~220 adjacent pairs, 95% CI")
    axs[0].set_title("last glyph of a word -> first glyph of the next")
    axs[1].barh([pretty(k) for k in keys], [d[k]["cv_mean"] for k in keys], color=col)
    axs[1].set_xlabel("P(vowel-class start | consonant-class end) - P(... | vowel-class end),\nabove shuffle")
    axs[1].set_title("consonant/vowel-like alternation across the space")
    fig.suptitle("Edge coupling per writer: human gibberish has it, mechanical generators do not;\n"
                 "Voynich scribes 2 and 3 are at the top, with an unusually regular class alternation", y=1.04)
    save(fig, "fig03_edge_controls.png")


def fig_intrusion():
    d = load("a19_intrusion.json")
    if not d:
        return
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    for ax, key, lab in ((axs[0], "mi_excess", "edge-glyph MI above shuffle (bits)"), (axs[1], "cvdiff", "class-alternation difference")):
        xs = np.arange(3)
        o = [d[k]["ordinary_mean"][key] for k in ("A", "B", "AB")]
        e = [d[k]["ordinary_sd"][key] for k in ("A", "B", "AB")]
        i = [d[k]["intrusion"][key] for k in ("A", "B", "AB")]
        ax.bar(xs - 0.2, o, 0.4, yerr=e, label="ordinary space (same n, mean ± sd)", color="#369", capsize=3)
        ax.bar(xs + 0.2, i, 0.4, label="across a drawing", color="#b33")
        ax.set_xticks(xs)
        ax.set_xticklabels([f"A (n={d['A']['intrusion']['n']})", f"B (n={d['B']['intrusion']['n']})", "pooled"])
        ax.set_ylabel(lab)
        ax.axhline(0, color="k", lw=0.5)
    axs[0].legend(fontsize=8)
    fig.suptitle("Natural experiment: words separated by a drawing lose their coupling", y=1.03)
    save(fig, "fig08_intrusion.png")


def fig_gap():
    d, e = load("a16d_gap_bootstrap.json"), load("a16e_ink_gap.json")
    if not d:
        return
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    for nm, c in (("B", "#b33"), ("A", "#369"), ("scribe2", "#e88"), ("scribe3", "#a55")):
        r = d[nm]
        axs[0].plot(r["mids"], r["mi"], "o-", color=c, label=f"{nm} (n={r['n']})", lw=2 if nm in "AB" else 1)
    axs[0].axhline(0, color="k", lw=0.5)
    axs[0].set_xlabel("gap between word boxes / page median box height (quintile medians)")
    axs[0].set_ylabel("edge-glyph MI (bits), shuffle-corrected")
    axs[0].set_title("Voynichese Project word rectangles")
    axs[0].legend()
    if e:
        for nm, c in (("B_min3", "#b33"), ("A_min3", "#369")):
            r = e[nm]
            axs[1].plot([(x["lo"] + x["hi"]) / 2 if i not in (0, 4) else (x["hi"] - 0.15 if i == 0 else x["lo"] + 0.3) for i, x in enumerate(r)],
                        [x["mi"] for x in r], "s-", color=c, label=nm[0], lw=2)
        axs[1].axhline(0, color="k", lw=0.5)
        axs[1].set_xlabel("ink-to-ink gap / x-height (quintiles), Beinecke scans")
        axs[1].set_title("independent measurement: ink extents")
        axs[1].legend()
    fig.suptitle("The dependency between adjacent words decays with the physical distance between them", y=1.02)
    save(fig, "fig04_gap_coupling.png")


def fig_attack():
    cal, vms, sur = load("b4_multilang.json"), load("b4_multilang_vms.json"), load("b9_edge_surrogate.json")
    if not cal or not vms:
        return
    rows = []   # (label, [(gain, kind)])
    for k, r in cal.items():
        if not k.endswith("_T6"):
            continue
        cl = k[len("cipher_"):-len("_T6")]
        pts = [(x["gain"], "right" if n == cl else "wrong") for n, x in r.items()]
        acc = r[cl].get("letter_accuracy")
        rows.append((f"cipher of {cl.replace('_', ' ')} ({100 * acc:.0f}% letters)", pts))
    rows.sort(key=lambda r: max(g for g, kind in r[1] if kind == "right"))
    extra = []
    if sur:
        for nm in "AB":
            if f"surrogate_{nm}" in sur:
                extra.append((f"content-free imitation of Voynich {nm}", [(x["gain"], "sur") for x in sur[f"surrogate_{nm}"].values()]))
    for nm in ("Voynich_A", "Voynich_B"):
        extra.append((nm.replace("_", " ") + " (20 language models)", [(x["gain"], "vms") for x in vms[nm].values()]))
    rows = sorted(extra, key=lambda r: max(g for g, _ in r[1])) + rows
    col = {"right": "#2a2", "wrong": "#d90", "vms": "#b33", "sur": "#888"}
    fig, ax = plt.subplots(figsize=(10, 0.5 * len(rows) + 1.5))
    for i, (lab, pts) in enumerate(rows):
        for g, kind in pts:
            ax.plot(g, i, "o", color=col[kind], ms=9 if kind == "right" else 6, alpha=0.85)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows])
    for kind, lab in (("right", "known cipher, right language model"), ("wrong", "known cipher, wrong language model"),
                      ("vms", "Voynichese"), ("sur", "imitation with edge coupling only")):
        ax.plot([], [], "o", color=col[kind], label=lab)
    ax.legend(loc="lower right", fontsize=8)
    ax.axvline(0, color="k", lw=0.5)
    ax.set_xlabel("gain of the best blind decipherment over the line-shuffled text (bits/token), letter-bigram model")
    ax.set_title("Blind attack on 'one or two letters per word' homophonic ciphers (22.5k words, 6 homophones)")
    save(fig, "fig05_blind_attack.png")


def fig_pc1():
    d = load("a04_sections_scribes.json")
    if not d or "pc1" not in d:
        return
    loci = v.load()
    meta = {}
    for l in loci:
        meta.setdefault(l.page, (l.section, l.hand))
    names = list(d["pc1"])
    secs = sorted({meta[n][0] for n in names})
    cmap = dict(zip(secs, plt.cm.tab10.colors))
    fig, ax = plt.subplots(figsize=(12, 3.6))
    for i, n in enumerate(names):
        ax.bar(i, d["pc1"][n], color=cmap[meta[n][0]])
    for s in secs:
        ax.bar(0, 0, color=cmap[s], label=s)
    ax.legend(ncol=7, fontsize=8, loc="upper left")
    step = 8
    ax.set_xticks(range(0, len(names), step))
    ax.set_xticklabels(names[::step], rotation=60, fontsize=7)
    ax.set_ylabel("PC1 of glyph-bigram profile ('B-ness')")
    ax.set_title("Currier A/B is a continuum along the manuscript; pages in present binding order")
    save(fig, "fig06_pc1_continuum.png")


def fig_bifolio():
    d = load("a06_bifolio.json")
    if not d:
        return
    groups = [k for k in d if k.startswith("(")]
    cats = ["same-folio", "same-bifolio", "same-quire", "other-quire"]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    w = 0.2
    for j, c in enumerate(cats):
        ax.bar([i + j * w for i in range(len(groups))], [d[g].get(c, [0, np.nan])[1] for g in groups], w, label=c)
    ax.set_xticks([i + 1.5 * w for i in range(len(groups))])
    ax.set_xticklabels([g.replace("('", "").replace("')", "").replace("', '", "\n") for g in groups], fontsize=8)
    ax.set_ylabel("Hellinger distance between page profiles")
    ax.set_title("Conjugate leaves of a bifolio are as alike as recto/verso of one leaf")
    ax.legend(fontsize=8)
    save(fig, "fig07_bifolio.png")


def fig_pen_dips():
    d = load("e2b_pen_dips_ink_core.json")
    if not d or "profile" not in d:
        return
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    off = np.arange(-6, 7)
    ax[0].plot(off, d["events"]["profile"]["dip"], "o-", color="#b33", label="around an upward step (dip)")
    ax[0].plot(off, d["events"]["profile"]["drop"], "s--", color="#888", label="around a downward step, mirrored")
    ax[0].axvline(-0.5, color="k", lw=0.5)
    ax[0].axhline(0, color="k", lw=0.5)
    ax[0].set_xlabel("word position relative to the step")
    ax[0].set_ylabel("ink contrast residual")
    ax[0].set_title("Ink: slow fade before a dip, jump at it", fontsize=10)
    ax[0].legend(fontsize=8)
    off = np.arange(-4, 5)
    for nm, col, lab in (("dip", "#b33", "pairs around a pen dip"), ("drop", "#888", "pairs around a downward step (placebo)")):
        m = [x[0] for x in d["profile"][nm]]
        se = [x[1] for x in d["profile"][nm]]
        ax[1].errorbar(off, m, yerr=se, fmt="o-" if nm == "dip" else "s--", color=col, capsize=2, label=lab)
    ax[1].axhline(d["robustness"]["B, 2 SD (main)"]["pmi_all"], color="#2a2", lw=1, label="all pairs")
    ax[1].axhline(d["robustness"]["B, 2 SD (main)"]["pmi_independent"], color="k", lw=1, ls=":", label="no link at all")
    ax[1].set_xlabel("pair position relative to the step (0 = straddles it)")
    ax[1].set_ylabel("link between neighbours (mean PMI, bits)")
    ax[1].set_title("Currier B: the link drops at the dip and only there", fontsize=10)
    ax[1].legend(fontsize=8)
    rows = [(k, r) for k, r in d["robustness"].items()]
    y = np.arange(len(rows))[::-1]
    for (k, r), yy in zip(rows, y):
        ax[2].errorbar(r["dip"][0], yy + 0.12, xerr=[[r["dip"][0] - r["dip"][1]], [r["dip"][2] - r["dip"][0]]], fmt="o", color="#b33", capsize=2)
        ax[2].errorbar(r["drop"][0], yy - 0.12, xerr=[[r["drop"][0] - r["drop"][1]], [r["drop"][2] - r["drop"][0]]], fmt="s", color="#888", capsize=2)
    ax[2].set_yticks(y)
    ax[2].set_yticklabels([f"{k} (n={r['n_dip']})" for k, r in rows], fontsize=8)
    ax[2].axvline(0, color="k", lw=0.5)
    ax[2].set_xlabel("change of the link at the step, gap held fixed (bits, 95% CI)\nred: dips, grey: downward steps")
    ax[2].set_title("Variants", fontsize=10)
    save(fig, "fig09_pen_dips.png")


def fig_medieval():
    d = load("e1_medieval_baseline.json")
    if not d:
        return
    fig, ax = plt.subplots(figsize=(8, 4.6))
    series = [("Voynich B", d["voynich"]["B"], "#b33", "o-"), ("Voynich A", d["voynich"]["A"], "#e88", "o-"),
              ("English letterbook, 18th c. (20 pages)", d["gw"]["GW English, PMI cross-fitted on GW itself"], "#27a", "s--"),
              ("same, pairs with punctuation removed", d["gw"]["GW English, PMI cross-fitted on GW itself, no punctuation"], "#7ad", "s:"),
              ("Latin Psalm 101, 48 manuscripts", d["ps101"]["pmi"], "#2a2", "^--"),
              ("same, pairs after a preposition removed", d["ps101"]["pmi_no_prep"], "#8c8", "^:")]
    for lab, r, col, fmt in series:
        q = np.arange(1, 6)
        ax.errorbar(q, r["quintiles"], yerr=[np.array(r["quintiles"]) - np.array(r["q_lo"]), np.array(r["q_hi"]) - np.array(r["quintiles"])], fmt=fmt, color=col, capsize=2, label=lab)
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xticks(range(1, 6))
    ax.set_xticklabels(["closest fifth", "2", "3", "4", "widest fifth"])
    ax.set_xlabel("gap between the two words")
    ax.set_ylabel("link between last and next first letter (mean PMI, bits)")
    ax.set_title("Link between neighbouring words by gap width: Voynich against real handwriting")
    ax.legend(fontsize=8)
    save(fig, "fig10_medieval_baseline.png")


def fig_strength():
    d = load("e6_link_strength.json")
    if not d:
        return
    keys = [k for k in ("Currier A", "Currier B") if k in d]
    fig, ax = plt.subplots(2, len(keys), figsize=(6.5 * len(keys), 8), squeeze=False)
    short = lambda s: s.replace("gap fifth ", "gap ").replace(" (closest)", "\n(closest)").replace(" (widest)", "\n(widest)").replace("uncertain space", "uncertain\nspace") \
        .replace("across a drawing", "across a\ndrawing").replace("across a line break", "line\nbreak").replace("at a pen dip", "pen dip").replace("at a downward ink step", "downward\nink step")
    for j, k in enumerate(keys):
        labs = list(d[k])
        xx = np.arange(len(labs))
        ax[0, j].bar(xx - 0.2, [d[k][l]["mi"] for l in labs], 0.4, color="#888", label="measured mutual information")
        ax[0, j].bar(xx + 0.2, [d[k][l]["mi_constant_association"] for l in labs], 0.4, color="#e9a", label="implied by one association table\n(only the glyph mix differs)")
        ax[0, j].set_xticks(xx)
        ax[0, j].set_xticklabels([short(l) for l in labs], fontsize=7)
        ax[0, j].set_ylabel("bits")
        ax[0, j].set_title(f"{k}: what the glyph mix alone explains", fontsize=10)
        ax[0, j].legend(fontsize=8)
        s = np.array([d[k][l]["strength"] for l in labs])
        lo = np.array([d[k][l]["ci"][0] for l in labs])
        hi = np.array([d[k][l]["ci"][1] for l in labs])
        col = ["#b33" if ("dip" in l or "drawing" in l or "line" in l) else "#888" if "downward" in l else "#27a" for l in labs]
        for i in range(len(labs)):
            ax[1, j].errorbar(xx[i], s[i], yerr=[[s[i] - lo[i]], [hi[i] - s[i]]], fmt="o", color=col[i], capsize=3)
        ax[1, j].axhline(1, color="k", lw=0.5, ls=":")
        ax[1, j].axhline(0, color="k", lw=0.5)
        ax[1, j].set_xticks(xx)
        ax[1, j].set_xticklabels([short(l) for l in labs], fontsize=7)
        ax[1, j].set_ylabel("strength of the link (1 = average within a line, 0 = none)")
        ax[1, j].set_title(f"{k}: strength of the link, glyph mix held out (95% CI)", fontsize=10)
    save(fig, "fig11_link_strength.png")


if __name__ == "__main__":
    v.FIGS.mkdir(exist_ok=True)
    for f in (fig_entropy, fig_word_order, fig_edge_controls, fig_gap, fig_attack, fig_pc1, fig_bifolio, fig_intrusion, fig_pen_dips, fig_medieval, fig_strength):
        try:
            f()
        except Exception as e:  # noqa: BLE001
            print("FAILED", f.__name__, repr(e))
    sys.exit(0)
