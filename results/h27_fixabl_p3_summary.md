# H27_FIXABL_P (claude-sonnet-5-5)

Experiment `H27_FIXABL_P`, backbone `claude-sonnet-5-5`, 35 tasks (35 robust), seeds [0, 1, 2].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 105/105 | 0.514 [0.350, 0.701] | 1.000 | 0.514 | 0.0000 | 0.3039 | 227.3 | 3.9 | 22.0 | 310 |
| spectra_noguard | 105/105 | 0.505 [0.342, 0.690] | 1.000 | 0.505 | 0.0000 | 0.3705 | 223.0 | 3.8 | 21.1 | 395 |
| spectra_randorder | 105/105 | 0.438 [0.248, 0.648] | 1.000 | 0.438 | 0.0000 | 0.3633 | 223.1 | 4.0 | 22.4 | 431 |
| spectra_noforecast | 105/105 | 0.533 [0.360, 0.720] | 1.000 | 0.533 | 0.0000 | 0.3754 | 222.2 | 3.8 | 21.9 | 381 |
| spectra_pvt_fixed3 | 105/105 | 0.257 [0.143, 0.419] | 0.981 | 0.257 | 0.0136 | 0.5204 | 263.9 | 5.7 | 29.1 | 441 |
| spectra_pvt_fullgrid | 105/105 | 0.124 [0.038, 0.232] | 0.467 | 0.124 | 0.3862 | 0.9066 | 256.7 | 1.1 | 7.6 | 212 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_noguard | 105 | 6/25/4 | 0.754 | 1 | ablations (5) | 1 | 0.010 [-0.054, 0.076] | 10/9/86 |
| spectra_randorder | 105 | 7/24/4 | 0.549 | 0.184 | ablations (5) | 0.551 | 0.076 [-0.000, 0.162] | 14/6/85 |
| spectra_noforecast | 105 | 3/27/5 | 0.727 | 0.789 | ablations (5) | 1 | -0.019 [-0.081, 0.043] | 6/8/91 |
| spectra_pvt_fixed3 | 105 | 15/18/2 | 0.00235 | 0.000443 | ablations (5) | 0.00177 | 0.257 [0.135, 0.388] | 32/5/68 |
| spectra_pvt_fullgrid | 105 | 18/16/1 | 7.63e-05 | 1.91e-05 | ablations (5) | 9.54e-05 | 0.390 [0.248, 0.552] | 43/2/60 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_noguard | 105 | 6/25/4 | 0.754 | 1 | ablations (5) | 1 | 0.010 [-0.054, 0.076] | 10/9/86 |
| spectra_randorder | 105 | 7/24/4 | 0.549 | 0.184 | ablations (5) | 0.551 | 0.076 [-0.000, 0.162] | 14/6/85 |
| spectra_noforecast | 105 | 3/27/5 | 0.727 | 0.789 | ablations (5) | 1 | -0.019 [-0.081, 0.043] | 6/8/91 |
| spectra_pvt_fixed3 | 105 | 15/18/2 | 0.00235 | 0.000443 | ablations (5) | 0.00177 | 0.257 [0.135, 0.388] | 32/5/68 |
| spectra_pvt_fullgrid | 105 | 18/16/1 | 7.63e-05 | 1.91e-05 | ablations (5) | 9.54e-05 | 0.390 [0.248, 0.552] | 43/2/60 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.000 | 1.000 | 0.556 | 0.889 | 1.000 | 0.222 | 0.333 | 1.000 | 0.333 | 0.111 | 0.111 | 0.444 |
| spectra_noguard | 0.000 | 1.000 | 0.556 | 1.000 | 1.000 | 0.000 | 0.222 | 1.000 | 0.222 | 0.333 | 0.222 | 0.333 |
| spectra_randorder | 0.000 | 1.000 | 0.667 | 1.000 | 1.000 | 0.000 | 0.111 | 1.000 | 0.000 | 0.111 | 0.111 | 0.111 |
| spectra_noforecast | 0.167 | 1.000 | 0.667 | 0.889 | 1.000 | 0.444 | 0.333 | 1.000 | 0.111 | 0.222 | 0.000 | 0.444 |
| spectra_pvt_fixed3 | 0.000 | 1.000 | 0.222 | 0.444 | 0.222 | 0.000 | 0.000 | 0.889 | 0.000 | 0.000 | 0.111 | 0.111 |
| spectra_pvt_fullgrid | 0.000 | 0.778 | 0.111 | 0.000 | 0.333 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.222 |
