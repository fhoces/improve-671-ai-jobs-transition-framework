"""Employment of each O*NET occupation: BLS Occupational Employment and Wage Statistics, national, May 2024.
The survey counts by SOC code. A code that holds several O*NET occupations is split equally among them.
The survey merges some SOC codes; the table MERGED gives the code under which it counts them."""
import os
import pandas as pd
from common import IN

MERGED = {"13-1021": "13-1020", "13-1022": "13-1020", "13-1023": "13-1020", "13-2022": "13-2020", "13-2023": "13-2020",
          "21-1011": "21-1018", "21-1014": "21-1018", "25-2055": "25-2052", "25-2056": "25-2052", "25-9042": "25-9045",
          "25-9043": "25-9045", "29-2011": "29-2010", "29-2012": "29-2010", "31-1121": "31-1120", "31-1122": "31-1120",
          "39-7011": "39-7010", "39-7012": "39-7010", "47-4091": "47-4090", "47-4099": "47-4090", "51-2022": "51-2028",
          "51-2023": "51-2028", "51-2092": "51-2090", "53-1042": "53-1047", "53-1043": "53-1047", "53-1044": "53-1047"}


def employment(codes):
    b = pd.read_csv(os.path.join(IN, "oews", "national_M2024_dl.csv"), low_memory=False)
    b = b[b.O_GROUP == "detailed"].set_index("OCC_CODE").TOT_EMP
    b = pd.to_numeric(b.astype(str).str.replace(",", ""), errors="coerce")
    soc = pd.Series([c[:7] for c in codes], index=codes)
    line = soc.map(lambda s: MERGED.get(s, s))
    parts = soc.groupby(line).nunique()                     # SOC codes under one line of the survey: equal parts
    n = soc.groupby(soc).size()                             # O*NET occupations under one SOC code: equal parts
    return (line.map(b) / line.map(parts) / soc.map(n)).fillna(0.0).rename("employment")
