# H27_E2EABL (claude-sonnet-5-5)

Experiment `H27_E2EABL`, backbone `claude-sonnet-5-5`, 59 tasks (35 robust), seeds [0].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 59/59 | 0.322 [0.208, 0.475] | 0.610 | 0.314 | 0.2617 | 0.8813 | 337.6 | 8.1 | 67.2 | 478 |
| spectra_nointent | 59/59 | 0.508 [0.377, 0.653] | 0.729 | 0.543 | 0.1475 | 0.5971 | 289.4 | 6.5 | 50.7 | 421 |
| spectra_nodiag | 59/59 | 0.424 [0.310, 0.577] | 0.729 | 0.371 | 0.1509 | 0.8688 | 300.2 | 7.5 | 60.0 | 457 |
| spectra_norefine | 59/59 | 0.424 [0.276, 0.593] | 0.729 | 0.371 | 0.2767 | 0.9041 | 63.5 | 9.2 | 87.0 | 387 |
| spectra_noknow | 59/59 | 0.407 [0.250, 0.574] | 0.712 | 0.400 | 0.1568 | 1.0301 | 322.9 | 7.7 | 63.8 | 465 |
| spectra_pvt_adaptive | 59/59 | 0.373 [0.247, 0.508] | 0.729 | 0.371 | 0.2041 | 0.9720 | 345.6 | 6.4 | 57.4 | 441 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_nointent | 59 | 3/42/14 | 0.0127 | 0.0127 | ablations (5) | 0.0636 | -0.186 [-0.333, -0.022] | 3/14/42 |
| spectra_nodiag | 59 | 6/41/12 | 0.238 | 0.238 | ablations (5) | 0.84 | -0.102 [-0.227, 0.036] | 6/12/41 |
| spectra_norefine | 59 | 5/43/11 | 0.21 | 0.21 | ablations (5) | 0.84 | -0.102 [-0.255, 0.060] | 5/11/43 |
| spectra_noknow | 59 | 6/42/11 | 0.332 | 0.332 | ablations (5) | 0.84 | -0.085 [-0.242, 0.094] | 6/11/42 |
| spectra_pvt_adaptive | 59 | 8/40/11 | 0.648 | 0.648 | ablations (5) | 0.84 | -0.051 [-0.196, 0.119] | 8/11/40 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_nointent | 35 | 2/23/10 | 0.0386 | 0.0386 | ablations (5) | 0.193 | -0.229 [-0.415, 0.000] | 2/10/23 |
| spectra_nodiag | 35 | 4/25/6 | 0.754 | 0.754 | ablations (5) | 1 | -0.057 [-0.229, 0.129] | 4/6/25 |
| spectra_norefine | 35 | 3/27/5 | 0.727 | 0.727 | ablations (5) | 1 | -0.057 [-0.256, 0.151] | 3/5/27 |
| spectra_noknow | 35 | 3/26/6 | 0.508 | 0.508 | ablations (5) | 1 | -0.086 [-0.258, 0.121] | 3/6/26 |
| spectra_pvt_adaptive | 35 | 5/23/7 | 0.774 | 0.774 | ablations (5) | 1 | -0.057 [-0.233, 0.143] | 5/7/23 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.250 | 0.800 | 0.200 | 0.800 | 0.000 | 0.000 | 0.400 | 0.200 | 0.400 | 0.200 | 0.000 | 0.600 |
| spectra_nointent | 0.250 | 1.000 | 0.400 | 0.800 | 0.400 | 0.400 | 0.200 | 0.600 | 0.400 | 1.000 | 0.400 | 0.200 |
| spectra_nodiag | 0.000 | 1.000 | 0.400 | 0.600 | 0.400 | 0.200 | 0.000 | 1.000 | 0.400 | 0.200 | 0.200 | 0.600 |
| spectra_norefine | 0.250 | 0.600 | 0.400 | 0.600 | 0.200 | 0.000 | 0.200 | 0.400 | 0.400 | 1.000 | 0.400 | 0.600 |
| spectra_noknow | 0.250 | 1.000 | 0.400 | 0.400 | 0.000 | 0.000 | 0.200 | 0.600 | 0.600 | 0.800 | 0.600 | 0.000 |
| spectra_pvt_adaptive | 0.250 | 0.600 | 0.200 | 0.800 | 0.600 | 0.200 | 0.000 | 0.600 | 0.400 | 0.600 | 0.000 | 0.200 |
