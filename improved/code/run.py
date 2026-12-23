"""Whole chain: inputs -> exposure, employment, net effect -> the sort -> the four shares, and the checks.
Usage: python3 code/run.py        writes out/checks.txt, out/shares.tsv, out/occupations.tsv, out/exposure_choice.tsv"""
import os
import numpy as np
import pandas as pd
from common import GROUPS, IN, OUT, PRINTED, PRINTED_FIG5, posted, shares
import employment as emp_mod
import exposure as exp_mod
import net_effect as net
import figure6_cut as fig6
from sort_jobs import sort_jobs, totals

CUT = 50.0          # percent of theoretical exposure. Borrowed: the European companion prints it, the US report does not
TOL = 4.0           # percent: the census's match rule
WORDS = {"match": "MATCH", "miss": "MISS", "circular": "CIRCULAR, not a match: the cut was found by looking at the groups it is compared with"}


def close(t):
    return all(abs(100 * (t[g] / PRINTED[g] - 1)) <= TOL for g in GROUPS)


def verdict(version, t):
    """Version C took its cut from the authors' groups. It is compared with the result it was taken from, so it is never a match."""
    if version.startswith("C"): return "circular"
    return "match" if close(t) else "miss"


def main():
    lines = []
    say = lambda *a: lines.append(" ".join(str(x) for x in a))
    d = posted()
    say("CHECKS. Report: The AI Jobs Transition Framework (OpenAI, April 2026). Shares in percent of employment.\n")

    say("1. The authors' own groups, added up (their result, not a recomputation)")
    s = shares(d.group, d.employment)
    for g in GROUPS: say(f"   {g:6s} file {s[g]:6.2f}   printed {PRINTED[g]}   gap {100 * (s[g] / PRINTED[g] - 1):+.1f} percent")

    e = emp_mod.employment(d.index)
    same = (e - d.employment).abs() <= 1
    say("\n2. Employment from the BLS survey, May 2024, against the authors' file")
    say(f"   same number (within 1 worker) for {same.sum()} of {len(d)} occupations; total {e.sum():,.0f} against {d.employment.sum():,.0f}")
    say("   different: " + ", ".join(d.title[~same]))

    f = exp_mod.tasks()
    fig4 = pd.read_csv(os.path.join(IN, "figures", "figure4.csv"), dtype={"major": str}).set_index("major").theoretical_exposure
    ch = exp_mod.choose(f, e, fig4)
    ch.round(3).to_csv(os.path.join(OUT, "exposure_choice.tsv"), sep="\t", index=False)
    label, weight = ch.iloc[0][["label", "weight"]]
    x = exp_mod.exposure(f, label, weight).reindex(d.index)
    say(f"\n3. Exposure: labels '{label}', task time '{weight}', the closest of {len(ch)} to Figure 4")
    for l in exp_mod.LABELS:
        q = ch[ch.label == l].mean_abs_gap
        say(f"   labels {l:7s} mean gap over 22 major groups {q.min():.2f} to {q.max():.2f} points")
    m = exp_mod.by_major(x, e).reindex(fig4.index)
    say(f"   correlation with the 22 bars {np.corrcoef(m, fig4)[0, 1]:.3f}; largest gap {(m - fig4).abs().max():.1f} points (major group {(m - fig4).abs().idxmax()})")
    say("   Figure 5, exposure by the authors' groups:")
    for g, v in PRINTED_FIG5.items():
        k = d.group.eq(g)
        say(f"   {g:6s} ours {np.average(x[k], weights=e[k]):5.1f}   printed {v}")

    c = net.circles()
    a, b, fit = net.calibrate(c, d.employment)
    c = net.assign(c, d, a, b)
    r = net.net_effect(c, d)
    one = r[(r.sharing == 1) & (r.circles == 1)]
    say(f"\n4. Circles of Figure 6: width^2 = {a:.4f} + {b:.6f} sqrt(employment); largest residual on the {len(net.NAMED)} named circles {fit:.4f}")
    say("   " + "; ".join(f"{k}: {v}" for k, v in c.how.value_counts().items()) + f"; of {len(c)} circles")
    pos = c.dropna(subset=["employment"]).merge(d.reset_index()[["employment", "code"]].drop_duplicates("employment", keep=False), on="employment")
    pos = pos[~pos.employment.duplicated(keep=False)].sort_values("order")
    inv = sum((np.diff(z.code.rank()) < 0).sum() for _, z in pos.groupby("colour"))
    say(f"   {len(pos)} circles belong to one occupation only; within a colour they follow the order of the codes, with {inv} exceptions")
    br, st = fig6.order_breaks(c, d, a, b, 1)
    say(f"   named by the second nearest employment number instead, the order breaks {br} times in {st} steps")
    pg = pos.code.map(d.group)
    say(f"   the colours of the figure are not the groups of the file: {(pg == pos.colour).sum()} of these {len(pos)} occupations have the same one")
    has = r.positive.notna()
    say(f"   occupations with a net effect: {has.sum()} of {len(d)}, {100 * e[has].sum() / e.sum():.1f} percent of employment; the others use the elasticity (at least 1)")

    unit = d.elasticity.ge(1.0)
    versions = {"A: net effect of Figure 6 above zero (main)": r.positive.where(has, unit.astype(float)),
                "B: posted elasticity at least 1 (unit elastic)": unit,
                "C: posted elasticity at least 0.85 (circular: cut taken from the authors' groups)": d.elasticity.ge(0.85)}
    say(f"\n5. The four shares from our sort, exposure cut {CUT:.0f} percent. Match: every share within {TOL:.0f} percent of the print")
    table = []
    ours = {}
    for name, grow in versions.items():
        w = sort_jobs(x, d.necessity, grow, CUT); t = totals(w, e); ours[name[0]] = w
        gaps = {g: 100 * (t[g] / PRINTED[g] - 1) for g in GROUPS}
        agree = sum(w[g][d.group.eq(g)].sum() for g in GROUPS) / len(d)
        ae = sum((w[g] * e)[d.group.eq(g)].sum() for g in GROUPS) / e.sum()
        say("   " + name); say("      " + "   ".join(f"{g} {t[g]:.2f} against {PRINTED[g]} ({gaps[g]:+.1f})" for g in GROUPS))
        say(f"      {WORDS[verdict(name, t)]}; same group as the authors' file: {100 * agree:.1f} percent of occupations, {100 * ae:.1f} percent of employment")
        table.append({"version": name, "cut": CUT, "label": label, "weight": weight, **t.round(2), "agree_occupations": round(100 * agree, 1), "verdict": verdict(name, t)})

    say("   Largest occupations on another side of the exposure cut than in the file (they partly offset):")
    side = d[x.fillna(0).ge(CUT) != d.group.ne("less")].sort_values("employment", ascending=False).head(4)
    for c1, q in side.iterrows(): say(f"      {q.title}: {100 * q.employment / d.employment.sum():.2f} percent of jobs, exposure {x[c1]:.1f}, file: {q.group}")
    say("\n6. What moves the result")
    for cut in (37.5, 55.0):
        for name, grow in versions.items():
            t = totals(sort_jobs(x, d.necessity, grow, cut), e); table.append({"version": name, "cut": cut, "label": label, "weight": weight, **t.round(2), "verdict": verdict(name, t)})
    for wt in exp_mod.WEIGHTS:
        xx = exp_mod.exposure(f, label, wt).reindex(d.index)
        for name, grow in versions.items():
            t = totals(sort_jobs(xx, d.necessity, grow, CUT), e)
            if wt != weight: table.append({"version": name, "cut": CUT, "label": label, "weight": wt, **t.round(2), "verdict": verdict(name, t)})
    t, lost = fig6.shares_on_figure(c, d)
    name = "D: Figure 6 alone, cut of 15 of 40 hours on its own axis"
    table.append({"version": name, "cut": fig6.HOURS, "label": "read off Figure 6", "weight": "", **t.round(2), "verdict": verdict(name, t)})
    T = pd.DataFrame(table); T.to_csv(os.path.join(OUT, "shares.tsv"), sep="\t", index=False)
    z = T[(T.cut == CUT)]
    for v in "ABC":
        q = z[z.version.str.startswith(v)]
        say(f"   version {v}, the {len(q)} task weights: " + "   ".join(f"{g} {q[g].min():.1f} to {q[g].max():.1f}" for g in GROUPS) + ("; circular, not counted" if v == "C" else f"; {q.verdict.eq('match').sum()} of {len(q)} match"))
    q = T[T.cut == 37.5]; say(f"   our exposure cut at 37.5 percent: less {q.less.iloc[0]:.1f} against 46 (the US report prints 15 of 40 hours, but for another measure: see 8)")
    hi, low = x.fillna(0).ge(CUT), d.group.ne("less")
    say(f"   exposure cut alone: {100 * (hi == low).mean():.1f} percent of occupations fall on the same side as in the authors' file")

    say("\n7. The cut on elasticity in the authors' file (occupations they place above the exposure cut)")
    k = d[d.group.ne("less")]
    g1 = k.elasticity.ge(0.85) == k.group.eq("grow")
    say(f"   lowest elasticity in the grow group {k.elasticity[k.group.eq('grow')].min()}; a cut there sorts {g1.sum()} of {len(k)} as they do; a cut at 1 sorts {(k.elasticity.ge(1) == k.group.eq('grow')).sum()}")
    n = k[k.group.ne("grow")]; g2 = n.necessity.ne("none") == n.group.eq("reorg")
    say(f"   human necessity then sorts {g2.sum()} of {len(n)} as they do; exceptions: " + ", ".join(n.title[~g2]))

    say("\n8. The cut the US report draws, on its own axis (Figure 6: 15 of 40 hours of strongly AI-applicable task time)")
    say("   " + "   ".join(f"{g} {t[g]:.2f} against {PRINTED[g]} ({100 * (t[g] / PRINTED[g] - 1):+.1f})" for g in GROUPS))
    say(f"      {WORDS[verdict(name, t)]}; position, net effect and employment read off the circles, human necessity from the posted file; {lost} circles left out")
    say("   Occupations that share an employment number: lowest and highest share over every way to hand out their circles")
    say("      (section 5 averages the circles instead, which can fall just outside where a number has more circles than occupations)")
    for axis, what in (("exposure", "version A"), ("figure", "version D, every occupation of the file")):
        q = fig6.bounds(c, d, e, x, unit, axis, CUT)
        say(f"      {what}: " + "   ".join(f"{g} {q[g, 'low']:.2f} to {q[g, 'high']:.2f}" for g in GROUPS))

    o = d.assign(bls_employment=e.round(0), exposure=x.round(2), net_effect_figure6=r.mean_net.round(2), circles=r.circles, sharing=r.sharing)
    for v, w in ours.items(): o["ours_" + v] = w.idxmax(axis=1)
    o.drop(columns="soc").to_csv(os.path.join(OUT, "occupations.tsv"), sep="\t")
    open(os.path.join(OUT, "checks.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
