"""Regenerate Table 7 of Yuvaraj et al., Cureus 2025 (doi:10.7759/cureus.98976) from NumPy's
legacy seeded generator and compare every cell with the published value.

    np.random.seed(42)
    test1      = np.random.normal(75, 15, 26)     # column "Test 1"
    difference = np.random.normal(0, 3, 26)       # column "Difference"
    test2      = test1 + difference               # column "Test 2" (derived)
    pearson_r_excluded[i] = Pearson r of (test1, test2) with patient i left out

Writes compare.csv (published, generated, diff for each column) and exits non-zero unless every
claimed cell is reproduced at the precision it is printed with. "ICC (excluded)" is listed in
compare.csv for reference only: no recipe for it was found (see README.md, "Not explained").
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 26

rows = list(csv.DictReader(open(HERE / 'table7_test_retest.csv', encoding='utf-8')))
assert len(rows) == N

# ---- the generator: one seed, drawn in table order ------------------------------------
rs = np.random.RandomState(42)                 # == np.random.seed(42)
z = rs.standard_normal(2 * N)                  # np.random.normal(loc, scale, n) = loc + scale * standard normal
test1 = 75 + 15 * z[:N]                        # stream positions 0-25:  normal(mean 75, sd 15)
diff = 0 + 3 * z[N:]                           # stream positions 26-51: normal(mean 0, sd 3)
test2 = test1 + diff                           # derived, from the UNROUNDED draws
r_excl = np.array([np.corrcoef(np.delete(test1, i), np.delete(test2, i))[0, 1] for i in range(N)])

# column -> (generated values, decimals the paper prints, claimed?)
COLS = {
    'Test 1': (test1, 2, True),
    'Difference': (diff, 2, True),
    'Test 2': (test2, 2, True),
    'Pearson r (excluded)': (r_excl, 3, True),
}


def reproduces(published, generated, decimals):
    """The printed number is the generated one rounded to the printed decimals."""
    return abs(round(generated, decimals) - float(published)) < 10.0 ** -(decimals + 4)


out, tally = [], {}
for i, r in enumerate(rows):
    rec = {'row': i + 2, 'Patient ID': r['Patient ID']}
    for col, (gen, dec, claimed) in COLS.items():
        pub = r[col]
        g = float(gen[i])
        d = float(pub) - g
        rec[f'{col}_published'] = pub
        rec[f'{col}_generated'] = repr(g)
        rec[f'{col}_diff'] = '0' if d == 0 else f'{d:.2e}'
        k = tally.setdefault(col, [0, 0])
        k[0] += reproduces(pub, g, dec)
        k[1] += 1
    rec['ICC (excluded)_published'] = r['ICC (excluded)']
    out.append(rec)

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

ok = n = 0
for col, (k_ok, k_n) in tally.items():
    print(f'{col}: {k_ok} of {k_n} cells reproduced')
    ok += k_ok
    n += k_n
print(f'\n{ok} of {n} cells reproduced (Test 1 and Difference drawn directly; Test 2 and Pearson r (excluded) derived).')
sys.exit(0 if ok == n else 1)
