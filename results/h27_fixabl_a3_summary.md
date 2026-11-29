# H27_FIXABL_A (claude-sonnet-5-5)

Experiment `H27_FIXABL_A`, backbone `claude-sonnet-5-5`, 59 tasks (35 robust), seeds [0, 1, 2].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 177/177 | 0.610 [0.486, 0.754] | 0.898 | 0.514 | 0.0343 | 0.3039 | 197.1 | 3.8 | 21.5 | 276 |
| spectra_nointent | 177/177 | 0.576 [0.430, 0.720] | 0.864 | 0.514 | 0.0358 | 0.3229 | 211.5 | 4.2 | 13.2 | 380 |
| spectra_nodiag | 177/177 | 0.599 [0.460, 0.756] | 0.898 | 0.486 | 0.0269 | 0.3534 | 201.3 | 4.0 | 19.1 | 403 |
| spectra_noknow | 177/177 | 0.621 [0.497, 0.766] | 0.904 | 0.524 | 0.0361 | 0.3552 | 192.5 | 3.7 | 20.3 | 402 |
| spectra_norefine | 177/177 | 0.588 [0.471, 0.709] | 0.904 | 0.438 | 0.0477 | 0.3677 | 187.5 | 7.0 | 36.5 | 392 |
| spectra_nopolish | 177/177 | 0.571 [0.427, 0.732] | 0.864 | 0.467 | 0.0622 | 0.4141 | 198.2 | 3.9 | 24.3 | 391 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_nointent | 177 | 15/36/8 | 0.21 | 0.578 | ablations (5) | 1 | 0.034 [-0.097, 0.173] | 26/20/131 |
| spectra_nodiag | 177 | 8/44/7 | 1 | 0.817 | ablations (5) | 1 | 0.011 [-0.035, 0.057] | 16/14/147 |
| spectra_noknow | 177 | 5/47/7 | 0.774 | 0.796 | ablations (5) | 1 | -0.011 [-0.045, 0.023] | 12/14/151 |
| spectra_norefine | 177 | 11/39/9 | 0.824 | 0.619 | ablations (5) | 1 | 0.023 [-0.073, 0.109] | 18/14/145 |
| spectra_nopolish | 177 | 12/38/9 | 0.664 | 0.343 | ablations (5) | 1 | 0.040 [-0.031, 0.119] | 20/13/144 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_nointent | 105 | 8/22/5 | 0.581 | 0.895 | ablations (5) | 1 | 0.000 [-0.188, 0.180] | 13/13/79 |
| spectra_nodiag | 105 | 6/25/4 | 0.754 | 0.59 | ablations (5) | 1 | 0.029 [-0.032, 0.086] | 10/7/88 |
| spectra_noknow | 105 | 2/30/3 | 1 | 1 | ablations (5) | 1 | -0.010 [-0.043, 0.020] | 7/8/90 |
| spectra_norefine | 105 | 10/20/5 | 0.302 | 0.212 | ablations (5) | 1 | 0.076 [-0.035, 0.182] | 16/8/81 |
| spectra_nopolish | 105 | 8/21/6 | 0.791 | 0.477 | ablations (5) | 1 | 0.048 [-0.043, 0.149] | 13/8/84 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.500 | 1.000 | 0.733 | 0.600 | 1.000 | 0.333 | 0.400 | 1.000 | 0.333 | 0.467 | 0.267 | 0.667 |
| spectra_nointent | 0.250 | 0.933 | 0.467 | 0.467 | 1.000 | 0.267 | 0.133 | 0.933 | 0.467 | 0.933 | 0.667 | 0.333 |
| spectra_nodiag | 0.500 | 1.000 | 0.800 | 0.667 | 1.000 | 0.333 | 0.533 | 0.933 | 0.200 | 0.467 | 0.133 | 0.600 |
| spectra_noknow | 0.500 | 1.000 | 0.800 | 0.667 | 1.000 | 0.267 | 0.333 | 1.000 | 0.333 | 0.467 | 0.400 | 0.667 |
| spectra_norefine | 0.500 | 1.000 | 0.733 | 0.467 | 0.800 | 0.200 | 0.333 | 1.000 | 0.333 | 0.400 | 0.667 | 0.600 |
| spectra_nopolish | 0.500 | 1.000 | 0.800 | 0.467 | 1.000 | 0.200 | 0.200 | 1.000 | 0.200 | 0.467 | 0.400 | 0.600 |
