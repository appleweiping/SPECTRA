# H27_FIXABL_A (claude-sonnet-5-5)

Experiment `H27_FIXABL_A`, backbone `claude-sonnet-5-5`, 59 tasks (35 robust), seeds [0, 1].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 118/118 | 0.636 [0.509, 0.779] | 0.924 | 0.514 | 0.0265 | 0.2326 | 193.4 | 3.7 | 20.7 | 263 |
| spectra_nointent | 118/118 | 0.568 [0.418, 0.718] | 0.856 | 0.514 | 0.0499 | 0.3679 | 213.6 | 4.3 | 13.4 | 387 |
| spectra_nodiag | 118/118 | 0.593 [0.454, 0.754] | 0.898 | 0.471 | 0.0168 | 0.4074 | 205.7 | 4.1 | 19.3 | 409 |
| spectra_noknow | 118/118 | 0.636 [0.513, 0.777] | 0.907 | 0.543 | 0.0308 | 0.3593 | 187.0 | 3.5 | 19.3 | 406 |
| spectra_norefine | 118/118 | 0.585 [0.467, 0.708] | 0.915 | 0.414 | 0.0443 | 0.3582 | 186.4 | 6.9 | 36.4 | 398 |
| spectra_nopolish | 118/118 | 0.568 [0.425, 0.729] | 0.856 | 0.486 | 0.0660 | 0.4401 | 199.5 | 3.9 | 24.0 | 384 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_nointent | 118 | 16/35/8 | 0.152 | 0.319 | ablations (5) | 1 | 0.068 [-0.080, 0.217] | 21/13/84 |
| spectra_nodiag | 118 | 10/45/4 | 0.18 | 0.337 | ablations (5) | 1 | 0.042 [-0.035, 0.108] | 12/7/99 |
| spectra_noknow | 118 | 5/48/6 | 1 | 1 | ablations (5) | 1 | 0.000 [-0.060, 0.050] | 9/9/100 |
| spectra_norefine | 118 | 11/42/6 | 0.332 | 0.266 | ablations (5) | 1 | 0.051 [-0.045, 0.143] | 14/8/96 |
| spectra_nopolish | 118 | 11/43/5 | 0.21 | 0.176 | ablations (5) | 0.88 | 0.068 [-0.011, 0.153] | 15/7/96 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_nointent | 70 | 8/21/6 | 0.791 | 0.9 | ablations (5) | 1 | 0.000 [-0.227, 0.220] | 10/10/50 |
| spectra_nodiag | 70 | 7/25/3 | 0.344 | 0.59 | ablations (5) | 1 | 0.043 [-0.065, 0.135] | 7/4/59 |
| spectra_noknow | 70 | 2/28/5 | 0.453 | 0.766 | ablations (5) | 1 | -0.029 [-0.100, 0.037] | 4/6/60 |
| spectra_norefine | 70 | 10/21/4 | 0.18 | 0.145 | ablations (5) | 0.723 | 0.100 [-0.029, 0.218] | 12/5/53 |
| spectra_nopolish | 70 | 6/24/5 | 1 | 0.745 | ablations (5) | 1 | 0.029 [-0.076, 0.138] | 8/6/56 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.500 | 1.000 | 0.900 | 0.600 | 1.000 | 0.300 | 0.500 | 1.000 | 0.400 | 0.400 | 0.400 | 0.600 |
| spectra_nointent | 0.250 | 0.900 | 0.500 | 0.500 | 1.000 | 0.300 | 0.100 | 0.900 | 0.400 | 1.000 | 0.600 | 0.300 |
| spectra_nodiag | 0.500 | 1.000 | 0.700 | 0.700 | 1.000 | 0.200 | 0.500 | 0.900 | 0.200 | 0.500 | 0.200 | 0.700 |
| spectra_noknow | 0.500 | 1.000 | 0.800 | 0.800 | 1.000 | 0.300 | 0.400 | 1.000 | 0.300 | 0.500 | 0.400 | 0.600 |
| spectra_norefine | 0.500 | 1.000 | 0.700 | 0.500 | 0.800 | 0.200 | 0.400 | 1.000 | 0.300 | 0.400 | 0.700 | 0.500 |
| spectra_nopolish | 0.500 | 1.000 | 0.800 | 0.400 | 1.000 | 0.200 | 0.200 | 1.000 | 0.200 | 0.500 | 0.400 | 0.600 |
