# Improvement of "The AI Jobs Transition Framework: Mapping AI's Near-Term Impact on Jobs" (Richmond)

OpenAI, April 2026, corrected on 30 April 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
report by the census project, that computes the exposure of each occupation and sorts the occupations into the report's four groups. Two of
the four shares of jobs come within 4 percent of the published ones and two do not. Everything is in `improved/`. It holds none of the
author's materials and no input data.

## Where to get the original materials

- **The report**: https://cdn.openai.com/pdf/the-ai-jobs-transition-framework_report.pdf. The author published no code. Section 2 of our report
  lists the places searched.
- **The author's file** (group, human necessity, employment and elasticity of 923 occupations): linked from
  https://openai.com/signals/data-download/, at https://cdn.openai.com/signals/ai-job-transition-framework-data-download.zip. Its licence is in
  doubt, so it is not copied here (section 7 of our report).
- **The European companion**, read for the order of the sort: https://cdn.openai.com/pdf/the-ai-jobs-transition-framework-for-the-eu.pdf.
- **Exposure labels** (Eloundou and others, MIT licence): https://github.com/openai/GPTs-are-GPTs, file `data/full_labelset.tsv`.
- **O*NET 27.2** (CC BY 4.0): https://www.onetcenter.org/dl_files/database/db_27_2_text.zip.
- **Employment**: Bureau of Labor Statistics, national workbook of May 2024, https://www.bls.gov/oes/tables.htm (by hand).

All addresses and checksums are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3.11 with numpy, pandas, scipy and PyMuPDF. From `improved/`, with the BLS file in place (see `improved/README.md`):

    python3 code/get_inputs.py      # downloads the other inputs, about 60 MB
    python3 code/read_report.py     # reads Figures 4 and 6 of the report
    python3 code/run.py             # the chain and the checks
    python3 test/run_test.py        # tests, about a minute
