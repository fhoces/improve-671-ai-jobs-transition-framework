"""The net employment effect of each occupation, as the authors drew it in Figure 6.
The circles carry no names, except eleven. Their width follows employment: width^2 = a + b * sqrt(employment).
a and b are fitted on the eleven named circles; every other circle is then given to the occupations with that employment.
Occupations with the same employment (one SOC code split among several) cannot be told apart: each gets the average of their circles."""
import os
import numpy as np
import pandas as pd
from common import IN

# the circles named in the figure: occupation code, horizontal position, net effect
NAMED = [("37-2011.00", 2.5, 2.5), ("53-3032.00", 27.587, 1.0), ("31-1122.00", 26.0, -0.5), ("35-3023.00", 25.926, -1.0),
         ("35-3031.00", 31.4, -1.0), ("15-1252.00", 96.0, 4.0), ("41-4012.00", 57.0, 1.0), ("41-2011.00", 73.1, -1.0),
         ("43-4051.00", 100.0, 0.0), ("43-3031.00", 90.8, -2.0), ("43-9021.00", 100.0, -5.0)]


def circles():
    return pd.read_csv(os.path.join(IN, "figures", "figure6.csv"))


def calibrate(c, emp):
    e, w = [], []
    for code, x, y in NAMED:
        hit = c[(c.x.sub(x).abs() < 0.02) & (c.net_effect == y)]
        e.append(emp[code]); w.append(hit.width.iloc[np.abs(hit.width ** 2 - 4.3 - 0.0213 * emp[code] ** .5).argmin()])
    b, a = np.polyfit(np.sqrt(e), np.square(w), 1)
    fit = np.abs(np.square(w) - a - b * np.sqrt(e)).max()
    return a, b, fit


def assign(c, d, a, b, tol=0.004):
    """d: the authors' file (code, soc, employment). Returns the circles with the employment number they stand for."""
    c = c.copy()
    c["size"] = ((c.width ** 2 - a).clip(lower=0) / b) ** 2
    values = np.array(sorted(d.employment.unique()), float)
    soc = d.groupby("soc").employment.agg(["first", "size"])
    n = d.groupby("employment").size()
    out = []
    for s in c["size"]:
        v = values[np.abs(values - s).argmin()]
        if abs(v - s) <= max(tol * s, 1):
            out.append((v, "same employment")); continue
        # the figure split a code among one to three occupations more, or fewer, than the file
        cand = [(abs(np.log(r["first"] * r["size"] / (r["size"] + k) / s)), r["first"]) for _, r in soc.iterrows()
                for k in (-3, -2, -1, 1, 2, 3) if r["first"] > 0 and r["size"] + k > 0 and r["size"] > 1]
        cand = sorted(cand)
        out.append((cand[0][1], "code split differently") if cand[0][0] <= tol else (np.nan, "no match"))
    c["employment"], c["how"] = zip(*out)
    return c


def net_effect(c, d):
    """Per occupation: share of its circles with a net effect above zero, and how many occupations share the circles."""
    g = c.dropna(subset=["employment"]).groupby("employment").net_effect
    t = pd.DataFrame({"positive": g.apply(lambda y: (y > 0).mean()), "mean_net": g.mean(), "circles": g.size()})
    r = d[["employment"]].join(t, on="employment")
    r["sharing"] = r.groupby("employment").employment.transform("size")
    return r.drop(columns="employment")
