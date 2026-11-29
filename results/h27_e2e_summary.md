# H27_E2E (claude-sonnet-5-5)

Experiment `H27_E2E`, backbone `claude-sonnet-5-5`, 59 tasks (35 robust), seeds [0, 1, 2].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 177/177 | 0.379 [0.283, 0.497] | 0.684 | 0.371 | 0.2409 | 0.8341 | 328.1 | 7.5 | 63.7 | 458 |
| direct | 177/177 | 0.508 [0.383, 0.642] | 0.734 | 0.533 | 0.1720 | 0.4827 | 107.1 | 8.1 | 56.4 | 392 |
| genbo | 177/177 | 0.480 [0.339, 0.625] | 0.706 | 0.552 | 0.1732 | 0.3441 | 152.7 | 7.6 | 44.5 | 470 |
| amsgen | 177/177 | 0.435 [0.270, 0.582] | 0.763 | 0.381 | 0.1886 | 0.4928 | 354.5 | 1.8 | 6.8 | 452 |
| spectra_min | 177/177 | 0.096 [0.039, 0.171] | 0.333 | 0.133 | 0.7429 | 1.2816 | 254.6 | 1.3 | 14.5 | 295 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| direct | 177 | 8/30/21 | 0.0241 | 0.00498 | baselines (3) | 0.015 | -0.130 [-0.233, -0.021] | 12/35/130 |
| genbo | 177 | 6/37/16 | 0.0525 | 0.0489 | baselines (3) | 0.0978 | -0.102 [-0.238, 0.046] | 17/35/125 |
| amsgen | 177 | 21/15/23 | 0.88 | 0.464 | baselines (3) | 0.464 | -0.056 [-0.237, 0.163] | 36/46/95 |
| spectra_min | 177 | 30/26/3 | 1.4e-06 | 9.05e-07 | spectra_min (1) | 9.05e-07 | 0.282 [0.184, 0.391] | 55/5/117 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| direct | 105 | 5/17/13 | 0.0963 | 0.0209 | baselines (3) | 0.0418 | -0.162 [-0.314, -0.010] | 8/25/72 |
| genbo | 105 | 3/21/11 | 0.0574 | 0.0117 | baselines (3) | 0.0352 | -0.181 [-0.353, 0.000] | 8/27/70 |
| amsgen | 105 | 15/8/12 | 0.701 | 0.907 | baselines (3) | 0.907 | -0.010 [-0.239, 0.257] | 23/24/58 |
| spectra_min | 105 | 18/15/2 | 0.000402 | 0.000175 | spectra_min (1) | 0.000175 | 0.238 [0.126, 0.370] | 28/3/74 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.250 | 0.800 | 0.333 | 0.800 | 0.200 | 0.067 | 0.200 | 0.333 | 0.467 | 0.400 | 0.200 | 0.467 |
| direct | 0.167 | 0.800 | 0.467 | 0.933 | 0.400 | 0.133 | 0.133 | 0.467 | 0.533 | 1.000 | 0.533 | 0.467 |
| genbo | 0.250 | 0.733 | 0.333 | 0.467 | 0.800 | 0.067 | 0.067 | 0.467 | 0.467 | 1.000 | 0.400 | 0.667 |
| amsgen | 0.333 | 0.467 | 0.600 | 0.200 | 1.000 | 0.267 | 0.067 | 0.333 | 0.267 | 0.800 | 0.733 | 0.133 |
| spectra_min | 0.000 | 0.600 | 0.000 | 0.200 | 0.000 | 0.067 | 0.000 | 0.067 | 0.067 | 0.000 | 0.133 | 0.000 |
