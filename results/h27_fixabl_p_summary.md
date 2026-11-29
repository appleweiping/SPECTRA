# H27_FIXABL_P (claude-sonnet-5-5)

Experiment `H27_FIXABL_P`, backbone `claude-sonnet-5-5`, 35 tasks (35 robust), seeds [0, 1].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 70/70 | 0.514 [0.329, 0.714] | 1.000 | 0.514 | 0.0000 | 0.2326 | 224.9 | 3.8 | 21.5 | 296 |
| spectra_noguard | 70/70 | 0.529 [0.354, 0.720] | 1.000 | 0.529 | 0.0000 | 0.4199 | 219.6 | 3.7 | 20.8 | 393 |
| spectra_randorder | 70/70 | 0.443 [0.257, 0.649] | 1.000 | 0.443 | 0.0000 | 0.3885 | 216.6 | 3.8 | 21.7 | 432 |
| spectra_noforecast | 70/70 | 0.557 [0.379, 0.742] | 1.000 | 0.557 | 0.0000 | 0.3471 | 218.7 | 3.8 | 21.9 | 384 |
| spectra_pvt_fixed3 | 70/70 | 0.286 [0.160, 0.452] | 0.986 | 0.286 | 0.0186 | 0.5389 | 261.1 | 5.5 | 28.3 | 425 |
| spectra_pvt_fullgrid | 70/70 | 0.129 [0.029, 0.243] | 0.486 | 0.129 | 0.3960 | 0.8750 | 257.8 | 1.1 | 7.6 | 224 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_noguard | 70 | 5/24/6 | 1 | 0.965 | ablations (5) | 1 | -0.014 [-0.129, 0.077] | 6/7/57 |
| spectra_randorder | 70 | 5/27/3 | 0.727 | 0.227 | ablations (5) | 0.68 | 0.071 [-0.017, 0.167] | 9/4/57 |
| spectra_noforecast | 70 | 2/29/4 | 0.688 | 0.531 | ablations (5) | 1 | -0.043 [-0.134, 0.038] | 4/7/59 |
| spectra_pvt_fixed3 | 70 | 12/21/2 | 0.0129 | 0.00452 | ablations (5) | 0.0181 | 0.229 [0.081, 0.378] | 20/4/46 |
| spectra_pvt_fullgrid | 70 | 17/17/1 | 0.000145 | 6.1e-05 | ablations (5) | 0.000305 | 0.386 [0.227, 0.561] | 28/1/41 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_noguard | 70 | 5/24/6 | 1 | 0.965 | ablations (5) | 1 | -0.014 [-0.129, 0.077] | 6/7/57 |
| spectra_randorder | 70 | 5/27/3 | 0.727 | 0.227 | ablations (5) | 0.68 | 0.071 [-0.017, 0.167] | 9/4/57 |
| spectra_noforecast | 70 | 2/29/4 | 0.688 | 0.531 | ablations (5) | 1 | -0.043 [-0.134, 0.038] | 4/7/59 |
| spectra_pvt_fixed3 | 70 | 12/21/2 | 0.0129 | 0.00452 | ablations (5) | 0.0181 | 0.229 [0.081, 0.378] | 20/4/46 |
| spectra_pvt_fullgrid | 70 | 17/17/1 | 0.000145 | 6.1e-05 | ablations (5) | 0.000305 | 0.386 [0.227, 0.561] | 28/1/41 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.000 | 1.000 | 0.833 | 0.833 | 1.000 | 0.167 | 0.333 | 1.000 | 0.333 | 0.000 | 0.167 | 0.333 |
| spectra_noguard | 0.000 | 1.000 | 0.667 | 1.000 | 1.000 | 0.000 | 0.333 | 1.000 | 0.167 | 0.500 | 0.167 | 0.333 |
| spectra_randorder | 0.000 | 1.000 | 0.667 | 1.000 | 1.000 | 0.000 | 0.167 | 1.000 | 0.000 | 0.167 | 0.167 | 0.000 |
| spectra_noforecast | 0.250 | 1.000 | 0.833 | 0.833 | 1.000 | 0.500 | 0.333 | 1.000 | 0.167 | 0.333 | 0.000 | 0.333 |
| spectra_pvt_fixed3 | 0.000 | 1.000 | 0.167 | 0.500 | 0.333 | 0.000 | 0.000 | 1.000 | 0.000 | 0.000 | 0.167 | 0.167 |
| spectra_pvt_fullgrid | 0.000 | 0.833 | 0.000 | 0.000 | 0.500 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.167 |
