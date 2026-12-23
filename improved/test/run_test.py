"""Tests. Usage: python3 test/run_test.py            result in test/RESULT.txt
1. Small cases worked by hand. 2. The chain on the real inputs, recomputed with the csv module only.
3. Deliberate errors: each is put in a copy of the code, and tests 1 and 2 must notice it."""
import csv, collections, math, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN = os.path.join(HERE, "inputs")


def checks(codedir):
    sys.path.insert(0, codedir)
    import numpy as np, pandas as pd
    import common, employment, exposure, net_effect, sort_jobs, figure6_cut, run
    res = []
    ok = lambda name, cond: res.append((name, bool(cond)))

    # 1. by hand
    s = sort_jobs.sort_jobs(pd.Series([49.99, 50, 80, 80, np.nan, 90]), pd.Series(["none", "none", "none", "physical", "none", "relational"]),
                            pd.Series([1, 0, 1, 0, 1, 0.25]), 50)
    ok("sort by hand", s.values.tolist() == [[1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1], [0, 1, 0, 0], [1, 0, 0, 0], [0, .75, 0, .25]])
    t = sort_jobs.totals(s, pd.Series([10., 10, 20, 20, 20, 20]))
    ok("totals by hand", np.allclose(t[["less", "reorg", "auto", "grow"]], [30, 35, 10, 25]))
    f = pd.DataFrame({"O*NET-SOC Code": ["a", "a", "a", "b", "b"], "gpt4": [1., 0, 1, 1, 0], "importance": [2, 1, np.nan, np.nan, np.nan], "frequency": [3, 2, 1, np.nan, np.nan]})
    x = exposure.exposure(f, "gpt4", "importance*frequency")
    ok("exposure by hand", np.allclose([x["a"], x["b"]], [75, 50]))
    d = pd.DataFrame({"soc": ["1", "2", "2", "3"], "employment": [100., 400, 400, 900]}, index=["1.0", "2.0", "2.1", "3.0"])
    w = lambda e: math.sqrt(4 + .02 * math.sqrt(e))
    c = pd.DataFrame({"width": [w(100), w(400), w(400), w(5e6)], "net_effect": [0., 1., -1., 3.]})
    r = net_effect.net_effect(net_effect.assign(c, d, 4, .02), d)
    ok("circles by hand", r.positive.fillna(-1).tolist() == [0, .5, .5, -1] and r.sharing.tolist() == [1, 2, 2, 1])

    # 2. second calculation on the real files
    label, cat, imp = {}, collections.defaultdict(float), collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(IN, "eloundou", "full_labelset.tsv")), delimiter="\t"):
        label.setdefault(r["O*NET-SOC Code"], {})[int(float(r["Task ID"]))] = r["gpt4_exposure"] in ("E1", "E2")
    for r in csv.DictReader(open(os.path.join(IN, "onet", "Task Ratings.txt")), delimiter="\t"):
        k = (r["O*NET-SOC Code"], int(r["Task ID"]))
        if r["Scale ID"] == "FT": cat[k] += float(r["Data Value"]) * int(r["Category"]) / 100
        if r["Scale ID"] == "IM": imp[k].append(float(r["Data Value"]))
    mine = {}
    for o, ts in label.items():
        num = den = 0.0
        for task, e in ts.items():
            k = (o, task)
            if k in cat and k in imp:
                v = cat[k] * sum(imp[k]) / len(imp[k]); den += v; num += v * e
        mine[o] = 100 * num / den if den else 100 * sum(ts.values()) / len(ts)
    x = exposure.exposure(exposure.tasks())
    ok("exposure, second calculation", len(mine) == len(x) and max(abs(mine[o] - x[o]) for o in mine) < 1e-6)
    post = common.posted()
    rows = list(csv.reader(open(os.path.join(IN, "authors", "occupation-archetype-spreadsheet.csv"))))[1:]
    tot = collections.Counter(); file_sum = collections.Counter(); order = ["less", "reorg", "auto", "grow"]
    short = {v: k for k, v in common.NAMES.items()}
    for title, code, group, need, emp, el in rows:
        if not code[0].isdigit(): code = "15-2021.00"
        n = int(emp.replace(",", "")); file_sum[short[group]] += n
        g = "less" if mine.get(code, 0) < 50 else "grow" if float(el) >= .85 else "auto" if need == "none" else "reorg"
        tot[g] += n
    T = sum(tot.values())
    t = sort_jobs.totals(sort_jobs.sort_jobs(x.reindex(post.index), post.necessity, post.elasticity.ge(.85), 50), post.employment)
    ok("version C, second calculation", max(abs(100 * tot[g] / T - t[g]) for g in order) < 1e-6)
    s = common.shares(post.group, post.employment)
    ok("file summed by group, second calculation", max(abs(100 * file_sum[g] / T - s[g]) for g in order) < 1e-6)
    e = employment.employment(post.index)
    ok("employment close to the file", ((e - post.employment).abs() <= 1).sum() >= 910 and abs(e.sum() - T) < 50)
    c = net_effect.circles(); a, b, fit = net_effect.calibrate(c, post.employment)
    c = net_effect.assign(c, post, a, b)
    ok("circles fit the named occupations", fit < .001 and (c.how == "same employment").sum() > 850)
    r = net_effect.net_effect(c, post)
    k = post.index[(r.sharing == 1) & (r.circles == 1)]
    named = {q[0]: q[2] for q in net_effect.NAMED if q[0] in k}
    ok("named circles keep their net effect", len(named) >= 7 and all(r.mean_net[q] == v for q, v in named.items()))
    # second check: version C is never called a match; the cut on Figure 6's own axis; the bounds
    exact = dict(common.PRINTED)
    ok("version C is circular even when it hits the print", run.verdict("C: x", exact) == "circular" and run.verdict("A: x", exact) == "match"
       and run.verdict("A: x", {**exact, "grow": 11}) == "miss")
    d2 = pd.DataFrame({"employment": [100., 200, 400, 300], "necessity": ["none", "none", "physical", "none"]}, index=list("abcd"))
    c2 = pd.DataFrame({"x": [37.4, 37.5, 90, 80, 95], "net_effect": [1., 0, -1, 2, -1], "size": [100., 200, 400, 300, 50], "employment": [100., 200, 400, 300, np.nan]})
    t, lost = figure6_cut.shares_on_figure(c2, d2)
    ok("cut on Figure 6 by hand", np.allclose(t[["less", "reorg", "auto", "grow"]], [10, 40, 20, 30]) and lost == 1)
    d3 = pd.DataFrame({"employment": [100., 100], "necessity": ["none", "physical"]}, index=["a", "b"])
    c3 = pd.DataFrame({"x": [90., 90], "net_effect": [1., -1], "employment": [100., 100]})
    q = figure6_cut.bounds(c3, d3, d3.employment, pd.Series([80., 80], d3.index), pd.Series([False, False], d3.index))
    ok("order of the circles holds for the nearest name only", figure6_cut.order_breaks(c, post, a, b)[0] == 0 and figure6_cut.order_breaks(c, post, a, b, 1)[0] > 100)
    ok("bounds by hand", [q[k] for k in (("auto", "low"), ("auto", "high"), ("reorg", "high"), ("grow", "low"), ("grow", "high"), ("less", "high"))] == [0, 50, 50, 50, 50, 0])
    return res


ERRORS = [("sort_jobs.py", ".ge(cut)", ".gt(cut)"), ("sort_jobs.py", 'necessity.ne("none")', 'necessity.eq("none")'),
          ("sort_jobs.py", ".fillna(0).ge", ".fillna(100).ge"), ("sort_jobs.py", '"grow": high * grow', '"grow": grow'),
          ("sort_jobs.py", "w.mul(emp, axis=0).sum() / emp.sum()", "w.mean()"),
          ("exposure.py", 'f.gpt4_exposure.ne("E0")', 'f.gpt4_exposure.eq("E1")'), ("exposure.py", "np.prod(", "np.sum("),
          ("exposure.py", "w.where(rated, 1.0).fillna(0.0)", "w.fillna(1.0)"), ("exposure.py", 'q["Data Value"] / 100 * q["Category"]\n', 'q["Data Value"] / 100\n'),
          ("employment.py", " / soc.map(n)", ""), ("employment.py", " / line.map(parts)", ""), ("employment.py", 'MERGED.get(s, s)', "s"),
          ("net_effect.py", "(y > 0)", "(y >= 0)"), ("net_effect.py", "/ b) ** 2", "/ b)"), ("net_effect.py", "np.square(w), 1)", "w, 1)"),
          ("common.py", '"reorg": "Jobs that will reorganize"', '"auto": "Jobs that will reorganize"'), ("common.py", '= "15-2021.00"', '= "15-2099.00"'),
          ("run.py", 'if version.startswith("C"): return "circular"', "pass"), ("figure6_cut.py", "c.x >= cut", "c.x > cut"),
          ("figure6_cut.py", "c.net_effect > 0", "c.net_effect >= 0"), ("figure6_cut.py", "sign * cost", "cost")]


if __name__ == "__main__":
    if len(sys.argv) > 1:                       # a copy with a deliberate error
        try: sys.exit(0 if all(v for _, v in checks(sys.argv[1])) else 1)
        except Exception: sys.exit(1)
    res = checks(os.path.join(HERE, "code"))
    lines = [f"{'passed' if v else 'FAILED'}  {n}" for n, v in res]
    for i, (name, old, new) in enumerate(ERRORS, 1):
        with tempfile.TemporaryDirectory() as t:
            shutil.copytree(os.path.join(HERE, "code"), os.path.join(t, "code"), ignore=shutil.ignore_patterns("__pycache__"))
            os.symlink(IN, os.path.join(t, "inputs"))
            p = os.path.join(t, "code", name); src = open(p).read()
            assert src.count(old) >= 1, (name, old)
            open(p, "w").write(src.replace(old, new))
            q = subprocess.run([sys.executable, os.path.abspath(__file__), os.path.join(t, "code")], capture_output=True)
            lines.append(f"{'passed' if q.returncode else 'FAILED'}  deliberate error {i} noticed: {name}: {old.strip()} -> {new.strip() or '(removed)'}")
    out = "\n".join(lines) + f"\n{sum(l.startswith('passed') for l in lines)} passed, {sum(l.startswith('FAILED') for l in lines)} failed\n"
    open(os.path.join(HERE, "test", "RESULT.txt"), "w").write(out); print(out)
