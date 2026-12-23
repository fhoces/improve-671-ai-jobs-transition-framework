"""The cut the US report itself draws, on the axis it is drawn on (added in the second check).
Figure 6 marks 15 of 40 hours (37.5 percent) of "strongly AI-applicable" task time. That is another measure than the exposure
of exposure.py, so the cut is applied here to the positions of the circles. Employment comes from the size of the circles.
Second use: bounds. Occupations that share one employment number cannot be told apart in the figure. `bounds` gives the lowest and
the highest share of each group over every way to hand their circles out."""
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from common import GROUPS

HOURS = 100 * 15 / 40


def shares_on_figure(c, d, cut=HOURS):
    """c: circles from net_effect.assign, d: the authors' file. Circles above the cut with no occupation are left out of the total."""
    human = d.necessity.ne("none").astype(float).groupby(d.employment).mean()
    h = c.employment.map(human)
    high, grow = c.x >= cut, c.net_effect > 0
    known = h.notna() | ~high | grow
    w, h = c["size"].where(known, 0.0), h.fillna(0)
    t = pd.Series({"less": w[~high].sum(), "reorg": (w * h)[high & ~grow].sum(), "auto": (w * (1 - h))[high & ~grow].sum(),
                   "grow": w[high & grow].sum()})
    return (t / w.sum() * 100)[GROUPS], int((~known).sum())


def order_breaks(c, d, a, b, nearest=0):
    """Name each circle by the nearest (0) or second nearest (1) employment number. Keep the circles that belong to one occupation.
    Within a colour the figure draws them in the order of the codes: returns how many steps go backwards, and the steps."""
    code = d.reset_index().drop_duplicates("employment", keep=False).set_index("employment").code
    values = np.array(sorted(d.employment.unique()), float)
    size = ((c.width ** 2 - a).clip(lower=0) / b) ** 2
    q = c.assign(code=[code.get(values[np.abs(values - s).argsort(kind="stable")[nearest]]) for s in size]).dropna(subset=["code"])
    q = q[~q.code.duplicated(keep=False)].sort_values("order")
    steps = [np.diff(z.code.rank()) for _, z in q.groupby("colour")]
    return int(sum((s < 0).sum() for s in steps)), int(sum(len(s) for s in steps))


def bounds(c, d, e, x, spare, axis="exposure", cut=50.0):
    """axis 'exposure': our exposure x against `cut`; axis 'figure': the circle's own position against HOURS.
    spare: the rule for grow where an occupation has no circle."""
    human = d.necessity.ne("none")
    out = {}
    for g in GROUPS:
        for name, sign in (("low", 1), ("high", -1)):
            total = 0.0
            for v, oc in d.groupby("employment"):
                ci = c[c.employment == v]
                cost = np.zeros((len(oc), max(len(oc), len(ci))))
                for i, code in enumerate(oc.index):
                    for j in range(cost.shape[1]):
                        on = j < len(ci)
                        grow = ci.net_effect.iloc[j] > 0 if on else bool(spare[code])
                        high = ci.x.iloc[j] >= HOURS if on and axis == "figure" else np.nan_to_num(x[code]) >= cut
                        cost[i, j] = g == ("less" if not high else "grow" if grow else "reorg" if human[code] else "auto")
                r, k = linear_sum_assignment(sign * cost)
                total += cost[r, k].sum() * e[oc.index].mean()
            out[g, name] = 100 * total / e.sum()
    return out
