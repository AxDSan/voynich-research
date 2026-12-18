"""Print the markdown tables used in REPORT.md straight from analysis/out/*.json, so that every
number in the report can be regenerated.  Usage: python tables.py > out/tables.md"""
import json
import re

import voynich as v


def load(name):
    p = v.OUT / name
    return json.loads(p.read_text()) if p.exists() else None


def h(title):
    print(f"\n### {title}\n")


def nice(k):
    return (k.replace("SYN-naibbe_nathist", "Naibbe cipher of Latin (Greshko's ciphertext)")
            .replace("SYN-selfcitation_timm", "self-citation generator (Timm & Schinner jar)").replace("_", " "))


def t_basic():
    d = load("a01_basic_stats.json")
    if not d:
        return
    h("T1. Character and word statistics (first 30,000 paragraph words of each text)")
    print("| text | h2 (bits/char) | mean word length | type/token | hapax share of types | unigram word entropy | immediate repeats | adjacent edit-1 |")
    print("|---|---|---|---|---|---|---|---|")
    for k, r in d.items():
        if k.startswith("VMS-bench") or k.endswith("-IT") or k.endswith("-RF"):
            continue
        print(f"| {nice(k)} | {r['h2']:.2f} | {r['wlen_mean']:.2f} | {r['ttr']:.3f} | {r['hapax']:.2f} | {r['Hw']:.2f} | {100*r['rep1']:.2f}% | {100*r['near1']:.2f}% |")


def t_order():
    a, b = load("a05_word_order.json"), load("a09b_interior.json")
    if not a or not b:
        return
    h("T2. Information in word order (same page/line template for every text)")
    print("| text | held-out word-bigram gain (bits/word) | glyph-level order information, interior words (bits/word) |")
    print("|---|---|---|")
    amap = {"VMS-all": "VMS-all", "VMS-A": "VMS-A (herbal+pharma, scribe1)", "VMS-B": "VMS-B"}
    for k, r in b.items():
        ak = amap.get(k, k)
        g = a.get(ak, {}).get("gain", {}).get("1")
        print(f"| {nice(k)} | {g:.3f} | {r['I_interior']:.3f} |" if g is not None else f"| {nice(k)} | n/a | {r['I_interior']:.3f} |")


def t_writer():
    d = load("a15b_per_writer.json")
    if not d:
        return
    h("T3. Edge-glyph coupling per writer (38 units of ~220 adjacent word pairs each)")
    print("| text | MI(last glyph; next first glyph) above within-line shuffle, bits [95% CI] | units positive | class-alternation excess |")
    print("|---|---|---|---|")
    for k, r in sorted(d.items(), key=lambda kv: -kv[1]["wmean"]):
        print(f"| {nice(k)} | {r['wmean']:+.3f} [{r['ci'][0]:+.3f}, {r['ci'][1]:+.3f}] | {100*r['frac_pos']:.0f}% | {r['cv_mean']:+.3f} |")


def t_gap():
    d, e, f = load("a16d_gap_bootstrap.json"), load("a16e_ink_gap.json"), load("a16f_split_words.json")
    if d:
        h("T4a. Edge coupling by physical gap, word rectangles (certain spaces, both words >= 3 glyphs; quintiles of gap / box height)")
        print("| subset | n pairs | quintile medians of gap | edge MI by quintile (bits) | slope 95% CI (bits per box height, page bootstrap) |")
        print("|---|---|---|---|---|")
        for k in ("A", "B", "scribe1", "scribe2", "scribe3"):
            r = d[k]
            print(f"| {k} | {r['n']} | {', '.join(f'{x:.2f}' for x in r['mids'])} | {', '.join(f'{x:.3f}' for x in r['mi'])} | [{r['slope_ci'][0]:.2f}, {r['slope_ci'][1]:.2f}] |")
    if e:
        h("T4b. Same with ink-to-ink gaps measured on the Beinecke scans (gap / x-height)")
        print("| subset | quintile ranges | edge MI by quintile (bits) |")
        print("|---|---|---|")
        for k in ("A_min3", "B_min3"):
            r = e[k]
            print(f"| {k[0]} (words >= 3 glyphs) | {', '.join(f'{x['lo']:.2f} to {x['hi']:.2f}' for x in r)} | {', '.join(f'{x['mi']:.3f}' for x in r)} |")
    if f:
        h("T4c. Excluding pairs whose concatenation is an attested word ('split words')")
        print("| language | share of joinable pairs by gap quintile | edge MI, non-joinable pairs with both words >= 3 glyphs |")
        print("|---|---|---|")
        for k in "AB":
            r = f[k]
            print(f"| {k} | {', '.join(f'{100*x['joinable']:.1f}%' for x in r)} | {', '.join(f'{x['mi_nonjoin3']:.3f}' for x in r)} |")


def t_intrusion():
    d, b = load("a19_intrusion.json"), load("a19b_intrusion_initials.json")
    if not d:
        return
    h("T5. Word pairs separated by a drawing")
    print("| language | n pairs across a drawing | edge MI across drawing | edge MI, ordinary spaces, same n (mean ± sd of 40 subsamples) | class-alternation difference across drawing | same, ordinary |")
    print("|---|---|---|---|---|---|")
    for k in ("A", "B", "AB"):
        i, o, s = d[k]["intrusion"], d[k]["ordinary_mean"], d[k]["ordinary_sd"]
        print(f"| {k if k != 'AB' else 'pooled'} | {i['n']} | {i['mi_excess']:+.3f} | {o['mi_excess']:+.3f} ± {s['mi_excess']:.3f} | {i['cvdiff']:+.3f} | {o['cvdiff']:+.3f} ± {s['cvdiff']:.3f} |")


def t_attack():
    b1, b2, b4c, b4v, b8c, b8v = (load(n) for n in ("b1_naibbe_blind.json", "b2_power.json", "b4_multilang.json",
                                                    "b4_multilang_vms.json", "b8_trigram_cal.json", "b8_trigram_vms.json"))
    if b1:
        h("T6a. Blind attack, known answers (letter bigram model)")
        print("| ciphertext | language model | letters recovered | gain over line-shuffled text (bits/token) |")
        print("|---|---|---|---|")
        for k, r in b1.items():
            if k.startswith("Voynich") or k.startswith("Self"):
                continue
            name, lm = k.split(" vs ")
            acc = f"{100*r['letter_accuracy']:.1f}%" if "letter_accuracy" in r else "n/a"
            print(f"| {name} | {lm} | {acc} | {r['gain']:+.3f} |")
        for k, r in (b2 or {}).items():
            name, lm = k.split(" vs ")
            print(f"| {name} | {lm} | {100*r['letter_accuracy']:.1f}% | {r['gain']:+.3f} |")
    if b4c:
        h("T6b. Known-answer ciphers in seven languages (Naibbe-XL, Voynich-B affix strings, 22.5k words, bigram model)")
        print("| plaintext language | T=6: gain, right model (letters) | T=12: gain, right model (letters) | T=6: gains under the seven wrong models |")
        print("|---|---|---|---|")
        for k in b4c:
            m = re.match(r"cipher_(.+)_T6", k)
            if not m:
                continue
            cl = m.group(1)
            r6, r12 = b4c[k], b4c.get(f"cipher_{cl}_T12", {})
            wrong = sorted(x["gain"] for n, x in r6.items() if n != cl)
            right12 = r12.get(cl)
            print(f"| {cl} | {r6[cl]['gain']:+.3f} ({100*r6[cl]['letter_accuracy']:.0f}%) | "
                  + (f"{right12['gain']:+.3f} ({100*right12['letter_accuracy']:.0f}%)" if right12 else "n/a")
                  + f" | {wrong[0]:+.3f} to {wrong[-1]:+.3f} |")
    if b4v:
        h("T6c. Voynichese under 20 language models (bigram)")
        print("| language model | Voynich A gain | Voynich B gain |")
        print("|---|---|---|")
        for n in b4v["Voynich_B"]:
            print(f"| {n} | {b4v['Voynich_A'][n]['gain']:+.3f} | {b4v['Voynich_B'][n]['gain']:+.3f} |")
    if b8c or b8v:
        h("T6d. Trigram-model attack")
        print("| text | model | letters recovered | gain (bits/token) |")
        print("|---|---|---|---|")
        for src in (b8c or {}, b8v or {}):
            for k, r in src.items():
                name, lm = k.split(" vs ")
                acc = f"{100*r['letter_accuracy']:.1f}%" if "letter_accuracy" in r else "n/a"
                print(f"| {name} | {lm} | {acc} | {r['gain']:+.3f} |")
    for fn in ("b8b_abjad.json", "b8b_surrogate.json"):
        for k, r in (load(fn) or {}).items():
            name, lm = k.split(" vs ")
            acc = f"{100*r['letter_accuracy']:.1f}%" if "letter_accuracy" in r else "n/a"
            print(f"| {name} | {lm} | {acc} | {r['gain']:+.3f} |")
    b9 = load("b9_edge_surrogate.json")
    if b9:
        h("T6e. Content-free edge-coupled imitation against the real text (bigram model, equal restart budgets)")
        models = list(b9["surrogate_B"])
        print("| text | " + " | ".join(models) + " |")
        print("|---|" + "---|" * len(models))
        for k, r in b9.items():
            if isinstance(r, dict) and all(isinstance(x, dict) for x in r.values()):
                print(f"| {k} | " + " | ".join(f"{r[m]['gain']:+.3f}" if m in r else "n/a" for m in models) + " |")


def t_variants():
    b5, b6, b7 = load("b5_variants.json"), load("b6_chained.json"), load("b7_per_scribe.json")
    if b5:
        h("T7a. Attack variants on Voynichese (bigram model): token order within word, line direction, vowelless models, joined uncertain spaces")
        ctl = {k: x for k, x in b5.items() if k.startswith("control")}
        for k, x in ctl.items():
            print(f"- {k}: gain with matching model {x['gain_matching_model']:+.3f}"
                  + (f"; with swapped token order {x['gain_swapped_tokens']:+.3f}" if x.get("gain_swapped_tokens") is not None else ""))
        vals = {k: x for k, x in b5.items() if k.startswith("Voynich")}
        for nm in ("Voynich_A", "Voynich_B"):
            sub = {k: x for k, x in vals.items() if k.startswith(nm)}
            if sub:
                best = max(sub.items(), key=lambda kv: kv[1])
                print(f"- {nm}: {len(sub)} variant x language combinations; gains {min(sub.values()):+.3f} to {max(sub.values()):+.3f}; maximum at `{best[0]}`")
    if b6:
        h("T7b. Chained (state-dependent) model")
        for k, x in b6.items():
            if isinstance(x, dict):
                print(f"- {k}: gain {x['gain']:+.3f}, letters {100*x['letter_accuracy']:.1f}%")
            else:
                print(f"- {k}: gain {x:+.3f}")
        for k, x in (load("b6b_chained_surrogate.json") or {}).items():
            print(f"- {k}: gain {x:+.3f}")
    if b7:
        h("T7c. Per scribe and section (bigram model)")
        print("| subset | " + " | ".join(next(iter(b7.values())).keys()) + " |")
        print("|---|" + "---|" * len(next(iter(b7.values()))))
        for k, r in b7.items():
            print(f"| {k} | " + " | ".join(f"{x['gain']:+.3f}" for x in r.values()) + " |")


def t_glyph():
    d = load("c1_glyph_substitution.json")
    if not d:
        return
    h("T8. Glyph-level homophonic substitution: share of decoded words (>= 3 letters) found in the language's vocabulary")
    print("| language | simple substitution (known answer) | homophonic 1-3 variants (known answer) | Voynich A | Markov surrogate of A | Voynich B | Markov surrogate of B |")
    print("|---|---|---|---|---|---|---|")
    for lang, r in d.items():
        cells = [r.get(k, {}).get("dict_hit") for k in ("cipher_simple", "cipher_homophonic", "voynich_A", "surrogate_A", "voynich_B", "surrogate_B")]
        print(f"| {lang} | " + " | ".join(f"{100*c:.1f}%" if c is not None else "n/a" for c in cells) + " |")
    spread = {}
    for fn in ("c1b_surrogate_spread_latin_pliny.json", "c1b_surrogate_spread_arabic.json"):
        spread.update(load(fn) or {})
    if spread:
        h("T8b. Dictionary-hit rate of four further Markov surrogates of Voynich B")
        for lang, hits in spread.items():
            print(f"- {lang}: " + ", ".join(f"{100*x:.1f}%" for x in hits) + f" (Voynich B {100*d[lang]['voynich_B']['dict_hit']:.1f}%)")


def t_followup():
    d = load("e1_medieval_baseline.json")
    if d:
        h("T9. Edge coupling by gap in real handwriting and in Voynichese (mean PMI of last letter x next first letter, bits)")
        print("| text | pairs | all pairs [95%] | closest fifth | 2 | 3 | 4 | widest fifth | slope per fifth [95%] |")
        print("|---|---|---|---|---|---|---|---|---|")
        rows = [("Latin Psalm 101, 48 manuscripts (table: Vulgate NT)", d["ps101"]["pmi"]), ("  manuscripts dated 1375 or later", d["ps101"].get("pmi_late")),
                ("  without pairs after a preposition", d["ps101"]["pmi_no_prep"])]
        rows += [(k, r) for k, r in d["gw"].items() if isinstance(r, dict) and "quintiles" in r]
        rows += [(f"Voynich {k} (table cross-fitted by page)", r) for k, r in d["voynich"].items()]
        for name, r in rows:
            if r:
                print(f"| {name} | {r['n']} | {r['mean']:+.3f} [{r['mean_ci'][0]:+.3f}, {r['mean_ci'][1]:+.3f}] | " + " | ".join(f"{x:+.3f}" for x in r["quintiles"])
                      + f" | {r['slope']:+.4f} [{r['slope_ci'][0]:+.4f}, {r['slope_ci'][1]:+.4f}] |")
        print(f"\nPsalm 101: share of the variance of the within-manuscript space rank that belongs to the text position: {d['ps101']['icc_position']:.3f}. "
              "Mean space rank after a word of each class (0.5 = average): " + ", ".join(f"{c} {m:.2f} (n={n})" for c, (m, n) in d["ps101"]["rank_by_class"].items()) + ".")
        print("GW: share of pairs with punctuation between, by gap fifth: " + ", ".join(f"{100 * s:.0f}%" for s in d["gw"]["punct_share_by_quintile"]) + ".")
    d = load("e1b_psalter_dips.json")
    if d:
        h("T9b. Psalm 101 manuscripts: abrupt steps of ink contrast (no word-level charge cycle in these book hands)")
        print(f"- positions {d['n_positions']}; upward steps {d['dips']}, downward steps {d['drops']}")
        for k, r in d["context"].items():
            print(f"- {k}: n={r['dip']['n']}, upward {100 * r['dip']['rate']:.1f}% [{100 * r['dip']['lo']:.1f}, {100 * r['dip']['hi']:.1f}], downward {100 * r['drop']['rate']:.1f}%")
        print("- upward steps by space fifth (narrow to wide): " + ", ".join(f"{100 * x:.1f}%" for x in d["by_space_quintile"]["dip"]))
    d = load("e2b_pen_dips_ink_core.json")
    if d:
        h("T10. Pen dips (ink contrast per word on the Beinecke scans)")
        c = d["charge"]
        print(f"- paragraph tokens {d['n_tokens']}, with a contrast residual {d['n_measured']}; glyph composition R2 {d['r2_composition']:.3f}")
        print(f"- within-line increments {c['n']}: skewness {c['skew']:+.3f} [{c['skew_ci'][0]:+.3f}, {c['skew_ci'][1]:+.3f}]; upward/downward jumps beyond 2, 3, 4 SD: "
              + ", ".join(f"{a}/{b}" for a, b in c["tails"].values()))
        e = d["events"]
        print(f"- events at 2 SD: {e['n_dip']} dips, {e['n_drop']} drops among {e['positions']} positions")
        print("- share of positions that start a dip / a drop: " + "; ".join(f"{k}: {100 * r['dip']:.1f}% / {100 * r['drop']:.1f}% (n={r['n']})" for k, r in d["location"].items()))
        print("\n| variant | dips | change of mean PMI at dips, gap held fixed [95%] | drops | change at drops [95%] | mean PMI, all pairs | if no link |")
        print("|---|---|---|---|---|---|---|")
        for k, r in d["robustness"].items():
            print(f"| {k} | {r['n_dip']} | {r['dip'][0]:+.3f} [{r['dip'][1]:+.3f}, {r['dip'][2]:+.3f}] | {r['n_drop']} | {r['drop'][0]:+.3f} [{r['drop'][1]:+.3f}, {r['drop'][2]:+.3f}] | {r['pmi_all']:+.3f} | {r['pmi_independent']:+.3f} |")
        print("\n- Currier B, mean PMI of the pair ending 4 words before ... 4 words after a dip: " + " ".join(f"{x[0]:+.3f}" for x in d["profile"]["dip"]))
        print("- same around a drop: " + " ".join(f"{x[0]:+.3f}" for x in d["profile"]["drop"]))
        for lang in ("A", "B"):
            r = d["coupling"][lang]
            print(f"- [{lang}] shuffle-corrected MI of the {r['n_dip']} dip pairs {r['dip']['mi_event']:+.3f}; gap-matched samples of other pairs {r['dip']['mi_matched']:+.3f} ± {r['dip']['mi_matched_sd']:.3f}; "
                  f"drop pairs {r['drop']['mi_event']:+.3f} vs {r['drop']['mi_matched']:+.3f} ± {r['drop']['mi_matched_sd']:.3f}")
        print("- B dips by ink level just before (driest third first): " + "; ".join(f"level {x['pre']:+.3f}: PMI {x['pmi']:+.3f} (n={x['n']})" for x in d["pre_level"]))
        print("- B by gap fifth, dip pairs / other pairs: " + "; ".join(f"{x['dip']:+.3f} / {x['other']:+.3f} (n={x['n']})" for x in d["by_gap"]))
        print("- B, next word begins with q after a y-final word / after any other: " + "; ".join(f"{k}: {100 * a:.1f}% / {100 * b:.1f}%" for k, (a, b) in d["q_after_y"].items()))
    d = load("e3_decay_law.json")
    if d:
        h("T11. Does the association itself change with the gap? (held-out pages, bits per pair over 'no link'; every model has its own first-glyph distribution per gap fifth)")
        print("| subset | pairs | constant association | exponential decay | logistic step | mixture | free table per gap fifth | decay minus constant [95%] | decay length g0 (box heights) [95%] |")
        print("|---|---|---|---|---|---|---|---|---|")
        f = lambda x: f"{x[0]:+.3f} [{x[1]:+.3f}, {x[2]:+.3f}]"
        for k, r in d.items():
            ho = r["heldout"]
            print(f"| {k} | {r['n']} | {ho['M1'][0]:+.3f} | {ho['M2'][0]:+.3f} | {ho['M2s'][0]:+.3f} | {ho['M4'][0]:+.3f} | {ho['M3'][0]:+.3f} | {f(ho['M2-M1'])} | {r['g0']:.2f} [{r['g0_ci'][0]:.2f}, {r['g0_ci'][1]:.2f}] |")
    d = load("e6_link_strength.json")
    if d:
        h("T11b. Strength of the link by physical context, glyph mix held out (1 = average within a line, 0 = none)")
        print("| subset | context | pairs | strength [95%] | two-class rule, log odds ratio [95%] | measured MI (bits) | MI implied by one association for all contexts |")
        print("|---|---|---|---|---|---|---|")
        for k, r in d.items():
            for lab, e in r.items():
                print(f"| {k} | {lab} | {e['n']} | {e['strength']:+.2f} [{e['ci'][0]:+.2f}, {e['ci'][1]:+.2f}] | {e['class_log_or']:+.2f} [{e['class_ci'][0]:+.2f}, {e['class_ci'][1]:+.2f}] | {e['mi']:+.3f} | {e['mi_constant_association']:+.3f} |")
    d = load("e4_zodiac_rings.json")
    if d:
        h("T12. Zodiac labels: tests for an ordinal or calendar system")
        rep = d["repetition"]
        print(f"- {rep['n']} labels, {rep['distinct']} distinct, {rep['once']} occur once, {len(rep['on_several_pages'])} label types on more than one page")
        print("\n| label set | nearest label on another page: similarity / exact | same position across signs, best rotation: z (full pages; half pages) | neighbours in a ring: z | lag 5, 7: z |")
        print("|---|---|---|---|---|")
        for k, r in d.items():
            if not isinstance(r, dict) or "T0" not in r:
                continue
            t1 = "; ".join(f"{r[x]['best_alignment']['z']:+.1f}" if r.get(x) else "n/a" for x in ("T1_full_pages", "T1_half_pages"))
            lg = r["lags"]
            print(f"| {k} | {r['T0']['nn_similarity']:.3f} / {100 * r['T0']['exact_share']:.1f}% | {t1} | {lg['1']['z']:+.1f} | "
                  + ", ".join(f"{lg[x]['z']:+.1f}" if x in lg else "n/a" for x in ("5", "7")) + " |")
    d = load("e5_edge_alternation.json")
    if d:
        h("T13. How far into the next word the link reaches (shuffle-corrected mutual information with the previous word's last glyph x, bits)")
        print("| subset | pairs | first glyph | second glyph | second glyph given the first | prefix qo/q/o/none | first glyph of the stem | stem start given prefix |")
        print("|---|---|---|---|---|---|---|---|")
        for k, r in d.items():
            if "first_glyph" in r:
                print(f"| {k.replace('|', ', ')} | {r['n']} | " + " | ".join(f"{r[c][0]:+.3f}" for c in ("first_glyph", "second_glyph", "second_given_first", "prefix", "stem_start", "stem_start_given_prefix")) + " |")


if __name__ == "__main__":
    print("# Tables regenerated from analysis/out/*.json")
    for f in (t_basic, t_order, t_writer, t_gap, t_intrusion, t_attack, t_variants, t_glyph, t_followup):
        f()
