# The AI Jobs Transition Framework: code for the four job groups

Code written from the report of Alex Martin Richmond (OpenAI, April 2026) and its European companion. The author published a file with the group of each occupation, and no code. What was done, how it was checked and where it falls short: [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

Python 3.11 with numpy, pandas, scipy and PyMuPDF.

| Script | What it does |
|---|---|
| `code/get_inputs.py` | downloads the public inputs and checks their sha256 |
| `code/read_report.py` | reads the bars of Figure 4 and the circles of Figure 6 from the report's PDF |
| `code/exposure.py` | exposure of each occupation from task labels and O*NET |
| `code/employment.py` | employment of each occupation from the BLS survey |
| `code/net_effect.py` | finds which occupation each circle of Figure 6 is |
| `code/sort_jobs.py` | the sort into four groups |
| `code/figure6_cut.py` | the cut the US report draws, on its own axis, and the lowest and highest shares |
| `code/run.py` | the whole chain and the checks |

## Run

    python3 code/get_inputs.py
    python3 code/read_report.py
    python3 code/run.py
    python3 test/run_test.py

One file is put in place by hand, because the BLS site refuses scripts. From https://www.bls.gov/oes/tables.htm take the national workbook of May 2024 and save its sheet as `inputs/oews/national_M2024_dl.csv`. The code reads the columns OCC_CODE, O_GROUP and TOT_EMP.

Results: `out/checks.txt` first, then `out/shares.tsv` (every version) and `out/exposure_choice.tsv`. `code/run.py` also writes `out/occupations.tsv` (each occupation, the author's group beside ours) on your computer. It is not in the repository, because it repeats the author's file. Choices: `out/choices.tsv`.

## Data and licences

No input is copied here. `inputs/SOURCES.tsv` lists each address and licence. The licence of the author's file is in doubt: see section 7 of the report.
