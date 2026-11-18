# Reproducing data in "Development and Validation of a Psychometric Tool for Disability Assessment in Auditory Neuropathy Spectrum Disorder" with a random number generator

**Summary**

- Table 7 ("Test-retest scores") lists test and retest questionnaire scores for 26 patients. Its
  columns "Test 1" and "Difference" (52 cells) equal, to the printed two decimals, consecutive
  draws of NumPy's legacy generator after `np.random.seed(42)`: `normal(75, 15, 26)` and then
  `normal(0, 3, 26)`.
- Two more columns follow from the same draws: "Test 2" (26 cells) is the unrounded sum of the two
  generated columns, and "Pearson r (excluded)" (26 cells) is the leave-one-patient-out correlation of
  generated Test 1 and Test 2. In all, 104 of 104 cells reproduce; the column "ICC (excluded)" does not.
- The paper presents the table as test-retest data from "a subsample of 26 patients" and does not
  say anything about simulation, random numbers or a seed.
- The paper's test-retest results (Pearson r, ICC, Bland-Altman limits, SEM, MDC; Tables 4, 5, 6 and 8)
  can be recomputed from these 26 pairs, so they rest on the reproduced values.

## Paper

Yuvaraj P., Rajasekaran A. K., Abubacker R., Kallahalli C., Ghori Z., Ajith Kumar U. "Development
and Validation of a Psychometric Tool for Disability Assessment in Auditory Neuropathy Spectrum
Disorder." *Cureus* 2025; 17(12): e98976.
[doi:10.7759/cureus.98976](https://doi.org/10.7759/cureus.98976) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12790696).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

Table 7 has the caption "Test-retest scores, Pearson correlation (r), and intraclass correlation
coefficient (ICC)" and six columns: Patient ID (P01-P26), Test 1, Test 2, Difference, "Pearson r
(excluded)" and "ICC (excluded)". `table7_test_retest.csv` transcribes it from the article XML.

What the paper says about it (Materials and methods): "Test-retest reliability was assessed in a
subsample of 26 participants using Pearson's correlation coefficient, intraclass correlation
coefficient (ICC), and Bland-Altman plots." Results, Test-retest reliability: "The test-retest
reliability was assessed over a two-week interval in a subsample of 26 patients." Discussion: "The
test-retest interval of 15-20 days used in this study is consistent with recommended guidelines". The
article has no data availability statement. The only mention of simulation ("Prior simulation studies
support the validity of factor solutions under such conditions") cites other work on sample size. The
statistics are said to have been run in "IBM SPSS Statistics for Windows, Version 22.0".

## Finding

```python
import numpy as np
np.random.seed(42)
test1      = np.random.normal(75, 15, 26)   # "Test 1",     stream positions 0-25
difference = np.random.normal(0, 3, 26)     # "Difference", stream positions 26-51
test2      = test1 + difference             # "Test 2"      (unrounded values added)
# "Pearson r (excluded)"[i] = np.corrcoef(test1, test2) with patient i removed
```

- **Ranges.** Scores are normal with mean 75 and SD 15; differences are normal with mean 0 and SD 3.
  Printed values are the draws rounded to two decimals (three for r).
- **One program, in order.** The two blocks follow each other in the stream (positions 0-25, then
  26-51) after a single seed, and are in table order, P01 to P26.
- **Derived columns use unrounded values.** Test 2 from the rounded columns matches in only 18 of 26
  rows (check 1); from the unrounded draws it matches in all 26.
- **Not stated in the paper.** It does not say the scores were simulated. The scale of "Test 1" is not
  given either (see check 7).

Run `python replay.py` (NumPy only). It writes `compare.csv`, exits non-zero on any mismatch, and prints:

    104 of 104 cells reproduced (Test 1 and Difference drawn directly; Test 2 and Pearson r (excluded) derived).

## Published vs generated values

Generated values are rounded as printed. All 26 rows are in `compare.csv`, with unrounded values and
differences.

<table>
<tr><th rowspan="2">Patient ID</th><th colspan="2">Test 1</th><th colspan="2">Difference</th><th colspan="2">Test 2</th><th colspan="2">Pearson r (excluded)</th><th rowspan="2">ICC (excluded), published</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>P01</td><td>82.45</td><td>82.45</td><td>-3.45</td><td>-3.45</td><td>79</td><td>79.00</td><td>0.982</td><td>0.982</td><td>0.92</td></tr>
<tr><td>P02</td><td>72.93</td><td>72.93</td><td>1.13</td><td>1.13</td><td>74.05</td><td>74.05</td><td>0.982</td><td>0.982</td><td>0.70</td></tr>
<tr><td>P03</td><td>84.72</td><td>84.72</td><td>-1.8</td><td>-1.80</td><td>82.91</td><td>82.91</td><td>0.981</td><td>0.981</td><td>0.99</td></tr>
<tr><td>P04</td><td>97.85</td><td>97.85</td><td>-0.88</td><td>-0.88</td><td>96.97</td><td>96.97</td><td>0.978</td><td>0.978</td><td>1.00</td></tr>
<tr><td>P05</td><td>71.49</td><td>71.49</td><td>-1.81</td><td>-1.81</td><td>69.68</td><td>69.68</td><td>0.981</td><td>0.981</td><td>0.64</td></tr>
<tr><td colspan="10">... 17 more rows in <code>compare.csv</code> ...</td></tr>
<tr><td>P24</td><td>53.63</td><td>53.63</td><td>-5.29</td><td>-5.29</td><td>48.34</td><td>48.34</td><td>0.982</td><td>0.982</td><td>0.97</td></tr>
<tr><td>P25</td><td>66.83</td><td>66.83</td><td>0.97</td><td>0.97</td><td>67.81</td><td>67.81</td><td>0.981</td><td>0.981</td><td>0.98</td></tr>
<tr><td>P26</td><td>76.66</td><td>76.66</td><td>-1.16</td><td>-1.16</td><td>75.51</td><td>75.51</td><td>0.981</td><td>0.981</td><td>0.96</td></tr>
</table>

## Supporting observations (`python checks.py`, needs scipy)

1. **Test 2 minus Test 1 is not exactly the printed Difference.** In 8 of 26 rows the printed
   difference of the printed scores is off by 0.01; the pattern is what rounding of unrounded sums
   gives.
2. **The paper's reliability statistics follow from Table 7.** Recomputed from the 26 pairs: Pearson
   r = 0.9811, Fisher CI (0.9578, 0.9916), slope SE 0.0394 (Table 4); mean difference -0.849,
   SD 2.736, limits of agreement 4.514 and -6.211, 96.2% within limits, SEM 1.93, MDC 5.36,
   paired-test p = 0.126 (Tables 6 and 8). The coefficient of variation 19.47% is the mean of the CVs
   of Test 1 (19.37%) and Test 2 (19.57%).
3. **"Pearson r (excluded)" is leave-one-out.** 26 of 26 equal the correlation of the printed
   scores without that patient.
4. **Small mismatches in the paper's own statistics.** Table 4 prints the intercept as 0.620 (0.617
   from Table 7), r² as 0.9629 (0.9811² = 0.9626), p as 1.24e-18 (1.23e-18) and the mean absolute error
   as 2.115 (2.114). The residual SD 2.668 matches only with divisor n (2.667), not n-2 (2.776).
5. **The ICC label.** Table 5 calls 0.9800 "ICC (3,1)". From Table 7, ICC(1,1) and ICC(2,1) are 0.9800
   and ICC(3,1) is 0.9811. Its F-based CIs are close to ICC(1,1)'s but differ in the third decimal
   (95%: 0.9565-0.9910 against the printed 0.9562-0.9909).
6. **"ICC (excluded)" is not a leave-one-out ICC.** Leave-one-out ICC(3,1) lies between 0.978 and
   0.985 for every patient; the printed column runs from 0.14 to 1.00 (7 values are 1.00, 7 are below
   0.80).
7. **Scores are not whole numbers.** 51 of the 52 scores have decimals (range 46.30-98.69), while the
   paper rates items on "a 5-point Likert-type scale" and gives an ANPDQ score as "82/164" in Table 10.
   The paper does not explain how a questionnaire total gets decimals.
8. **Screens.** `rngdetect screen --deep` on Table 7's "Test 2", "Pearson r (excluded)" and "ICC
   (excluded)" columns, and on Table 1's item means and SDs, found no direct match (`screen/`). Table 2
   (PCA loadings) and Table 3 (alphas) were not screened here.

## Not explained

- **"ICC (excluded)"** (26 cells): no recipe found. `rngdetect screen --deep` finds no indexed generator
  for the column (`screen/`), and the values do not follow from leave-one-out ICCs (check 6). They could
  come from a computation not tried here, or have been entered separately.
- **The statistics that are not from Table 7.** The bootstrap ICC mean 0.9783 and interval depend on
  a random resampling and were not reproduced (10,000 resamples, no seed given).
- **Why the values are in the paper.** A reproduced column shows equality with a generator's output,
  not how it got there.

## Open checks

- Figures 4-6 are described as built from the 26 pairs; they were not compared with the table.
- No earlier version (thesis, preprint) was searched for beyond the article itself.
- The 26-patient subsample's source records are not available to us.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- NumPy's legacy `RandomState` draws normal variates in pairs (polar method) from 32-bit words. The
  52 values here are 26 pairs, so the "Difference" block starts at an even stream position (26), with
  no words consumed beforehand.
- `normal(loc, scale)` is `loc + scale * z` for the standard-normal draws `z`; `replay.py` uses
  `standard_normal(52)` and slices it.
- Rounding: a printed cell reproduces when `round(generated, 2)` equals it (three decimals for r).
  Trailing zeros are dropped in some cells ("79", "-1.8", "46.3").

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 7, column 'Test 1' | `np.random.seed(42)`, then `np.random.normal(75, 15, 26)` | — | 0–25 | 26 of 26 |
| F1B2 | Table 7, column 'Difference' | `np.random.seed(42)`, then `np.random.normal(0, 3, 52)` | — | 26–51 | 26 of 26 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `table7_test_retest.csv` | Table 7 as published |
| `replay.py` | regenerates the cells with NumPy and compares them; writes `compare.csv` |
| `compare.csv` | published, generated and difference for each column |
| `checks.py` | statistics recomputed from Table 7 and other checks |
| `screen/` | `rngdetect screen` inputs and outputs for the other columns |
| `requirements.txt` | numpy, scipy |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (funding statement). "This study was funded by Department of Health Research, Indian Council for Medical Research (vide file number: R.11012/12/2021-GIA/HR)."
