"""Shared paths, readers and names."""
import os
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, OUT = os.path.join(HERE, "inputs"), os.path.join(HERE, "out")
GROUPS = ["less", "reorg", "auto", "grow"]
NAMES = {"less": "Jobs with less immediate change", "reorg": "Jobs that will reorganize",
         "auto": "Jobs at higher automation risk", "grow": "Jobs that grow with AI"}
PRINTED = {"less": 46, "reorg": 24, "auto": 18, "grow": 12}           # report, page 4 and Figure 3
PRINTED_FIG5 = {"grow": 92.8, "auto": 91.0, "reorg": 76.7, "less": 17.8}  # report, Figure 5, theoretical exposure


def posted(path=None):
    """The authors' file. One line holds the group in the place of the occupation code: Mathematicians, 15-2021.00."""
    d = pd.read_csv(path or os.path.join(IN, "authors", "occupation-archetype-spreadsheet.csv"), thousands=",")
    d.columns = ["title", "code", "group", "necessity", "employment", "elasticity"]
    wrong = ~d.code.str.match(r"^\d\d-\d{4}\.\d\d$")
    assert list(d.title[wrong]) in ([], ["Mathematicians"])
    d.loc[wrong, "code"] = "15-2021.00"
    d["group"] = d.group.map({v: k for k, v in NAMES.items()})
    assert d.group.notna().all() and d.code.is_unique
    d["soc"] = d.code.str[:7]
    return d.sort_values("code").set_index("code")


def shares(group, weight):
    s = weight.groupby(group).sum() / weight.sum() * 100
    return s.reindex(GROUPS).fillna(0)
