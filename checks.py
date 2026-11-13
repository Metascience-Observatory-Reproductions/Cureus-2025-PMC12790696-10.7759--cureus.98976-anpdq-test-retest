"""Consistency checks on Table 7 and the statistics that the paper reports from it.
Needs numpy and scipy only; no random-number generator is used here."""
import csv
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.stats import f as Fdist

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'table7_test_retest.csv', encoding='utf-8')))
n = len(rows)
t1 = np.array([float(r['Test 1']) for r in rows])
t2 = np.array([float(r['Test 2']) for r in rows])
d = np.array([float(r['Difference']) for r in rows])
r_ex = np.array([float(r['Pearson r (excluded)']) for r in rows])
icc_ex = np.array([float(r['ICC (excluded)']) for r in rows])
X = np.c_[t1, t2]
print(f'Table 7: {n} patients (P01-P{n:02d})\n')

# 1 -----------------------------------------------------------------------------------------
print('1. Difference = Test 2 - Test 1?')
exact = int((np.round(t2 - t1, 2) == d).sum())
off = [(r['Patient ID'], round(float(r['Test 2']) - float(r['Test 1']) - float(r['Difference']), 2)) for r in rows
       if round(float(r['Test 2']) - float(r['Test 1']), 2) != float(r['Difference'])]
print(f'   printed Test 2 - printed Test 1 equals the printed Difference in {exact} of {n} rows;')
print(f'   the other {n - exact} differ by one unit of the last digit: {off}')
print('   (replay.py: Test 2 = unrounded Test 1 + unrounded Difference gives all 26)')

# 2 -----------------------------------------------------------------------------------------
print('\n2. Summary statistics recomputed from Table 7 (paper value in brackets)')
sl = stats.linregress(t1, t2)
r = sl.rvalue
zr = np.arctanh(r)
lo, hi = np.tanh(zr - 1.96 / np.sqrt(n - 3)), np.tanh(zr + 1.96 / np.sqrt(n - 3))
res = t2 - (sl.intercept + sl.slope * t1)
print(f'   Pearson r = {r:.4f} [Table 4: 0.9811]; 95% CI (Fisher) = ({lo:.4f}, {hi:.4f}) [0.9577, 0.9916]')
print(f'   r^2 = {r * r:.4f} [0.9629]; standard error of slope = {sl.stderr:.4f} [0.0394]')
print(f'   p-value = {sl.pvalue:.3g} [1.24e-18]')
print(f'   regression: Y = {sl.slope:.3f}x + {sl.intercept:.3f} [Y = 0.980x + 0.620]')
print(f'   residual SD: ddof=2 {res.std(ddof=2):.3f}, ddof=0 {res.std(ddof=0):.3f} [2.668]; '
      f'mean absolute error {np.abs(res).mean():.3f} [2.115]')

# 3 -----------------------------------------------------------------------------------------
print('\n3. Bland-Altman and Table 8 (z = 1.96 intervals)')
m, s = d.mean(), d.std(ddof=1)
loa_u, loa_l = m + 1.96 * s, m - 1.96 * s
se_m = s / np.sqrt(n)
se_l = s * np.sqrt(3 / n)
print(f'   mean difference = {m:.3f} [-0.849]; 95% CI = ({m - 1.96 * se_m:.3f}, {m + 1.96 * se_m:.3f}) [-1.90, 0.203]')
print(f'   SD of differences = {s:.3f} [2.736]')
print(f'   limits of agreement = {loa_u:.3f} [4.513] and {loa_l:.3f} [-6.211]; '
      f'CIs ({loa_u - 1.96 * se_l:.3f}, {loa_u + 1.96 * se_l:.3f}) [2.691, 6.334], '
      f'({loa_l - 1.96 * se_l:.3f}, {loa_l + 1.96 * se_l:.3f}) [-8.032, -4.389]')
print(f'   range of agreement = {loa_u - loa_l:.3f} [10.724]; '
      f'within the limits = {100 * np.mean((d >= loa_l) & (d <= loa_u)):.1f}% [96.2%]')
print(f'   SEM = SD(diff)/sqrt(2) = {s / np.sqrt(2):.2f} [1.93]; MDC = 1.96*SEM*sqrt(2) = {1.96 * s:.2f} [5.36]')
cv1, cv2 = t1.std(ddof=1) / t1.mean() * 100, t2.std(ddof=1) / t2.mean() * 100
print(f'   CV of Test 1 = {cv1:.2f}%, of Test 2 = {cv2:.2f}%, their mean = {(cv1 + cv2) / 2:.2f}% [19.47]')
print(f'   paired t-test of the differences: p = {stats.ttest_1samp(d, 0).pvalue:.3f} [0.126]')

# 4 -----------------------------------------------------------------------------------------
print('\n4. Intraclass correlation (Table 5 reports "ICC (3,1)" = 0.9800)')
gm = X.mean()
ssr = 2 * ((X.mean(1) - gm) ** 2).sum()
ssc = n * ((X.mean(0) - gm) ** 2).sum()
sse = ((X - gm) ** 2).sum() - ssr - ssc
msr, msc, mse, msw = ssr / (n - 1), ssc, sse / (n - 1), (ssc + sse) / n
icc1 = (msr - msw) / (msr + msw)
icc2 = (msr - mse) / (msr + mse + 2 * (msc - mse) / n)
icc3 = (msr - mse) / (msr + mse)
print(f'   ICC(1,1) = {icc1:.4f}, ICC(2,1) = {icc2:.4f}, ICC(3,1) = {icc3:.4f}')
print('   the printed 0.9800 equals ICC(1,1) and ICC(2,1), not ICC(3,1) (which is also the value of r here)')
for conf, pap in ((0.90, '0.9615, 0.9896'), (0.95, '0.9562, 0.9909'), (0.99, '0.9435, 0.9930')):
    a = 1 - conf
    Fo = msr / msw
    fl = Fo / Fdist.ppf(1 - a / 2, n - 1, n)
    fu = Fo * Fdist.ppf(1 - a / 2, n, n - 1)
    print(f'   {int(conf * 100)}% CI, F-distribution on ICC(1,1): ({(fl - 1) / (fl + 1):.4f}, {(fu - 1) / (fu + 1):.4f}) [{pap}]')

# 5 -----------------------------------------------------------------------------------------
print('\n5. "Pearson r (excluded)" = Pearson r of Test 1 and Test 2 with that patient left out')
loo = np.array([np.corrcoef(np.delete(t1, i), np.delete(t2, i))[0, 1] for i in range(n)])
print(f'   from the printed scores: {int((np.round(loo, 3) == r_ex).sum())} of {n} equal the printed value')

# 6 -----------------------------------------------------------------------------------------
print('\n6. "ICC (excluded)" is not the leave-one-patient-out ICC')
def icc_of(x):
    k = 2
    nn = len(x)
    g = x.mean()
    sr = k * ((x.mean(1) - g) ** 2).sum()
    sc = nn * ((x.mean(0) - g) ** 2).sum()
    se = ((x - g) ** 2).sum() - sr - sc
    return ((sr / (nn - 1)) - se / ((nn - 1) * (k - 1))) / ((sr / (nn - 1)) + (k - 1) * se / ((nn - 1) * (k - 1)))
loo_icc = np.array([icc_of(np.delete(X, i, 0)) for i in range(n)])
print(f'   leave-one-out ICC(3,1) ranges {loo_icc.min():.3f}-{loo_icc.max():.3f}; '
      f'the printed column ranges {icc_ex.min():.2f}-{icc_ex.max():.2f}')
print(f'   printed values: {int((icc_ex >= 0.995).sum())} of {n} are 1.00, {int((icc_ex < 0.8).sum())} are below 0.80')
print(f'   correlation of the printed ICC with |Difference|: {np.corrcoef(icc_ex, np.abs(d))[0, 1]:.2f}')

# 7 -----------------------------------------------------------------------------------------
print('\n7. Shape of the scores')
print(f'   Test 1: mean {t1.mean():.2f}, SD {t1.std(ddof=1):.2f}, range {t1.min()}-{t1.max()}; '
      f'Test 2: mean {t2.mean():.2f}, SD {t2.std(ddof=1):.2f}, range {t2.min()}-{t2.max()}')
print(f'   all {2 * n} scores carry up to two decimals; {int(((t1 * 100) % 100 != 0).sum() + ((t2 * 100) % 100 != 0).sum())} '
      f'of them are not whole numbers (Table 10 writes an ANPDQ score as "82/164")')
dup = [(float(v), [r['Patient ID'] for r in rows if float(r['Test 1']) == v]) for v in sorted(set(t1)) if list(t1).count(v) > 1]
print(f'   repeated Test 1 values: {dup}')
