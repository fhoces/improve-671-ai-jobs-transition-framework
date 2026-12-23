# Improvement report: The AI Jobs Transition Framework

| | |
|---|---|
| Study | The AI Jobs Transition Framework: Mapping AI's Near-Term Impact on Jobs |
| Authors | Alex Martin Richmond (OpenAI), 2026 |
| Version used | April 2026 edition, corrected on 30 April 2026, https://cdn.openai.com/pdf/the-ai-jobs-transition-framework_report.pdf |
| Census score before | 4 of 7: code not published; the author posts the group of each occupation |
| Census score after | 5 of 7: the chain runs and one or more shares miss; marks "our code", "inputs as printed" |
| Date | 23 December 2026 |
| Done by | Opus 5.6, under the census project's improvement protocol |
| Cost | 5.58 dollars at API list prices: 3.76 for the searches, the code and its checks and 1.82 for the second check and this repository |

## 1. Summary
The author published the group of 923 occupations, but not the exposure score behind it or the code that sorts. This repository computes the score from public data, sorts the occupations by the stated steps and compares the groups with the posted ones. The share of jobs with less immediate change comes out at 46.3 percent (46 printed) and the share that will reorganize at 23.3 (24 printed); the shares at automation risk (20.2, 18 printed) and growing with AI (10.3, 12 printed) miss. The new score means that the chain runs and does not give the published result.

## 2. What the authors published
- The report, and a file with the group, the human necessity, the 2024 employment and the elasticity of each occupation. Its README says the exposure scores are left out.
- A European companion of June 2026, which states the order of the sort and applies a cut of 50 percent on exposure.
- Searched on 23 December 2026 for more: OpenAI's data and research pages (nothing new, no technical appendix), GitHub (no repository of the author; two readers' projects that download the file, not opened), DataCite for Harvard Dataverse, openICPSR, Zenodo and Dryad (none), Zenodo (none), Hugging Face (none). OSF was not asked: it refuses scripts.

## 3. What was improved
- Exposure (`code/exposure.py`): the share of each occupation's task time on tasks a language model can affect, from the public task labels of Eloundou and others and the O*NET ratings.
- Employment (`code/employment.py`): the BLS survey of May 2024, split equally among the O*NET occupations of one code.
- Net employment effect (`code/net_effect.py`): the report draws it for each occupation in Figure 6, without names. The size of a circle gives an employment number, and so the occupation or the few occupations with that number.
- The sort (`code/sort_jobs.py`) and the comparison (`code/run.py`).
- The cut that the US report draws, applied on the axis it is drawn on (`code/figure6_cut.py`).
- Human necessity and elasticity are taken from the author's file. They are answers of a language model, and the prompts are not printed.

## 4. How it was checked
All numbers are in `out/checks.txt`. Pages are those of the PDF.

**The plan of this work was written after the data had been explored.** The results of versions A, B and C below were known when the main version was chosen. The choice was not fixed in advance. The same holds for version D, added later. Version A was made the main one because it follows the rule the author states: a net effect above zero, in words in the European companion and as a line in Figure 6 of the US report. It misses.

- The posted groups, added up: 47.3, 23.2, 17.7 and 11.9 percent, against 46, 24, 18 and 12 printed. All within 4 percent. This is the author's own result and adds nothing to the score.
- Employment: the same number as the posted file for 915 of 923 occupations.
- Exposure against the 22 occupation groups of Figure 4: correlation 0.992, mean gap 2.8 points. Largest gap 9.5 points (building and grounds).
- Exposure against Figure 5: 92.5, 89.9, 70.1 and 23.2, against 92.8, 91.0, 76.7 and 17.8 printed. **The last two miss.**
- Figure 6 (page 21): 892 of 898 circles find an employment number of the posted file, 16 of them by a code split differently. 628 circles belong to one occupation only. Within each colour these 628 follow the order of the occupation codes with no exception. Naming each circle by the second nearest number instead breaks the order 145 times in 289 steps, so the check can fail.
- Exposure at or above 50 percent puts 92.1 percent of occupations on the same side as the posted file.
- The four shares, by the rule used for "grow with AI":

| Version | Less change (46) | Reorganize (24) | Automation risk (18) | Grow (12) | Same group as posted | Verdict |
|---|---|---|---|---|---|---|
| A. Net effect of Figure 6 above zero (main) | 46.3 | 23.3 | 20.2 | 10.3 | 79.1 percent | miss |
| B. Posted elasticity at least 1 | 46.3 | 26.8 | 20.4 | 6.5 | 82.7 percent | miss |
| C. Posted elasticity at least 0.85 | 46.3 | 23.3 | 17.9 | 12.4 | 90.8 percent | circular, not a match |
| D. Figure 6 alone, cut of 15 of 40 hours on its own axis | 45.6 | 23.4 | 19.5 | 11.6 | not computed | miss |

- **Version A misses two of the four shares, and it sets the score.** A match needs all four within 4 percent.
- **Version C is circular.** Its cut, 0.85, was found by looking at the groups the author posted, and the result is then compared with those same groups. Its closeness is not a match and is not evidence that the chain is right. It only suggests what rule the author may have used.
- Version D uses the cut that the US report draws. It misses one share, automation risk, by 8 percent. So the result also misses with the cut printed in the US report, and not only with the borrowed one.
- Occupations with the same employment cannot be told apart in Figure 6. Over every way to hand out their circles, version A gives 9.8 to 10.4 for grow and 20.0 to 20.3 for automation risk. Both miss in every case.
- The agreement on the first share rests partly on two occupations that offset. Our sort puts retail salespersons (2.5 percent of jobs) above the exposure cut and cashiers (2.1 percent) below it. The posted file does the reverse.
- Tests: 35 passed, 0 failed, of which 21 are deliberate errors put in the code and noticed.
- A second agent ran everything again and got the same files. It added version D, the lowest and highest shares and their tests, and corrected the label of version C, which the first output called a match.

## 5. What it does not do
- It does not produce the human necessity or the elasticity of an occupation.
- It does not use ChatGPT data. The observed exposure in the report rests on private records.
- It does not say whether the groups are right about the future of any job.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. Those that matter most:

- The cut of 50 percent on exposure is borrowed from the European companion (pages 10 and 17). The US report prints no cut for this measure. The companion says 50 percent best preserves the US split between low and high exposure once occupations are mapped to the European list, and it calls 15 hours the US reference. The US report draws that reference, 15 of 40 hours or 37.5 percent, on the axis of Figure 6, which is another measure. With 37.5 percent on our measure the share with less change is 41.6, a miss. On the axis of Figure 6 it is 45.6 (version D).
- The rule for "grow with AI", as in the table above.
- The task labels and the task time weights were chosen on Figure 4, which does not involve the groups. The eight weights give 45.4 to 47.6 percent for the share with less change.
- The colours of Figure 6 are not the groups of the posted file: 410 of 628 occupations have the same one. The report corrected Figures 3 and 5 and Table 1 on 30 April 2026 and does not name Figure 6, so the figure may show the groups before the correction. Versions A and D use its net effects, and D its positions. The colours are not used.

One line of the posted file is broken: Mathematicians has the name of its group in the place of its code. The code repairs it.

## 7. How to get the data
All inputs are public. `code/get_inputs.py` downloads the report, the author's file, the task labels (MIT) and O*NET 27.2 (CC BY 4.0). The BLS workbook of May 2024 is public domain and is downloaded by hand. The repository holds no input file.

The licence of the author's file is in doubt. OpenAI's data page (openai.com/signals/data-download/, read on 23 December 2026) says "All Signals data is licensed for use under the Creative Commons CC BY 4.0 license". That sentence stands beside the Signals usage data. The zip of this study is linked lower on the page, under "Report data and methodology", with no licence, and its README states none. So the file is not copied here, and neither is the table that repeats its columns. `code/run.py` writes that table, `out/occupations.tsv`, from the copy you download.

## 8. How to run it
Python 3.11 with numpy, pandas, scipy and PyMuPDF. From the folder `improved/`:

    python3 code/get_inputs.py
    python3 code/read_report.py
    python3 code/run.py
    python3 test/run_test.py

The BLS file is put in place by hand before the third command: see `improved/README.md`. The chain takes a few seconds, the tests about a minute.

## 9. Files
Everything is in `improved/`:

- `code/`: the scripts. `test/`: the tests and their result.
- `inputs/SOURCES.tsv`: addresses, licences and sha256 of the inputs.
- `out/`: checks, shares by version, the 24 exposure variants, choices. `out/occupations.tsv` appears when the code runs and is not in the repository.
- No file, table or text of the author is copied.
