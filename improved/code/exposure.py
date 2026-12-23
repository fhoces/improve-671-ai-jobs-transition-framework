"""Theoretical exposure of each occupation: the share of its task time spent on tasks a language model can affect.
Task labels: Eloundou and others (2023), E1 = directly, E2 = with additional tools, E0 = no exposure.
Task time: O*NET 27.2 ratings of importance and frequency.
The label set and the weight are not named in the report. They are chosen on Figure 4 (22 major groups) and on nothing else."""
import os
import numpy as np
import pandas as pd
from common import IN

K = ["O*NET-SOC Code", "Task ID"]
DAYS = {1: 1, 2: 4, 3: 24, 4: 104, 5: 260, 6: 780, 7: 2080}   # times a year for the seven frequency categories
LABELS = ["gpt4", "human", "either"]
WEIGHTS = ["equal", "importance", "relevance", "frequency", "times", "importance*frequency", "importance*times", "importance*times*relevance"]


def tasks():
    f = pd.read_csv(os.path.join(IN, "eloundou", "full_labelset.tsv"), sep="\t")
    f["Task ID"] = f["Task ID"].astype(int)
    r = pd.read_csv(os.path.join(IN, "onet", "Task Ratings.txt"), sep="\t")
    q = r[r["Scale ID"] == "FT"].copy()
    q["Category"] = q["Category"].astype(int)
    q["frequency"] = q["Data Value"] / 100 * q["Category"]
    q["times"] = q["Data Value"] / 100 * q["Category"].map(DAYS)
    w = q.groupby(K)[["frequency", "times"]].sum()
    w["importance"] = r[r["Scale ID"] == "IM"].groupby(K)["Data Value"].mean()
    w["relevance"] = r[r["Scale ID"] == "RT"].groupby(K)["Data Value"].mean()
    f = f.merge(w.reset_index(), on=K, how="left")
    f["gpt4"] = f.gpt4_exposure.ne("E0").astype(float)
    f["human"] = f.human_exposure_agg.ne("E0").astype(float)
    f["either"] = f[["gpt4", "human"]].max(axis=1)
    f["equal"] = 1.0
    return f


def exposure(f, label="gpt4", weight="importance*frequency"):
    w = np.prod([f[c] for c in weight.split("*")], axis=0)
    w = pd.Series(w, f.index)
    code = f["O*NET-SOC Code"]
    rated = w.notna().groupby(code).transform("any")
    w = w.where(rated, 1.0).fillna(0.0)          # no rating for any task: equal weights; else an unrated task weighs nothing
    return ((f[label] * w).groupby(code).sum() / w.groupby(code).sum() * 100).rename("exposure")


def by_major(x, emp):
    m = x.index.str[:2]
    return (x * emp.reindex(x.index)).groupby(m).sum() / emp.reindex(x.index).groupby(m).sum()


def choose(f, emp, fig4):
    """Mean absolute gap to the 22 bars of Figure 4 for each label set and weight."""
    rows = []
    for l in LABELS:
        for w in WEIGHTS:
            gap = by_major(exposure(f, l, w), emp).reindex(fig4.index) - fig4
            rows.append((l, w, gap.abs().mean(), gap.mean(), gap.abs().max()))
    return pd.DataFrame(rows, columns=["label", "weight", "mean_abs_gap", "mean_gap", "largest_gap"]).sort_values("mean_abs_gap")
