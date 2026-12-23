"""The sort, in the order the authors state it (European companion, page 10 and Appendix 2; report, page 15):
1. exposure below the cut: less immediate change;
2. otherwise, enough demand response (net employment effect above zero): grow with AI;
3. otherwise, a human is necessary: will reorganize; if not: higher automation risk.
`grow` may be a share between 0 and 1 where occupations cannot be told apart. The result is then a weight per group."""
import pandas as pd
from common import GROUPS


def sort_jobs(exposure, necessity, grow, cut=50.0):
    high = exposure.fillna(0).ge(cut).astype(float)
    grow = grow.astype(float)
    human = necessity.ne("none").astype(float)
    return pd.DataFrame({"less": 1 - high, "reorg": high * (1 - grow) * human, "auto": high * (1 - grow) * (1 - human),
                         "grow": high * grow})[GROUPS]


def totals(w, emp):
    return w.mul(emp, axis=0).sum() / emp.sum() * 100
