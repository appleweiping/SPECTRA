# H27_FIX (claude-sonnet-5-5)

Experiment `H27_FIX`, backbone `claude-sonnet-5-5`, 59 tasks (35 robust), seeds [0].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 59/59 | 0.593 [0.452, 0.754] | 0.898 | 0.486 | 0.0462 | 0.3197 | 200.1 | 3.9 | 21.8 | 276 |
| anaflow | 59/59 | 0.508 [0.352, 0.678] | 0.881 | 0.371 | 0.0784 | 0.3242 | 200.5 | 3.7 | 19.9 | 363 |
| autosizer | 59/59 | 0.441 [0.281, 0.607] | 0.847 | 0.286 | 0.0820 | 0.2761 | 244.0 | 3.5 | 18.1 | 432 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| anaflow | 59 | 9/46/4 | 0.267 | 0.267 | baselines (2) | 0.267 | 0.085 [-0.046, 0.222] | 9/4/46 |
| autosizer | 59 | 13/42/4 | 0.049 | 0.049 | baselines (2) | 0.0981 | 0.153 [0.000, 0.316] | 13/4/42 |

Paired tests against `spectra`, PVT success on robust tasks (co-primary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| anaflow | 35 | 7/25/3 | 0.344 | 0.344 | baselines (2) | 0.344 | 0.114 [-0.086, 0.310] | 7/3/25 |
| autosizer | 35 | 9/24/2 | 0.0654 | 0.0654 | baselines (2) | 0.131 | 0.200 [0.027, 0.387] | 9/2/24 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.500 | 1.000 | 0.800 | 0.400 | 1.000 | 0.200 | 0.600 | 1.000 | 0.400 | 0.400 | 0.200 | 0.600 |
| anaflow | 0.250 | 1.000 | 0.400 | 0.400 | 1.000 | 0.200 | 0.600 | 0.600 | 0.000 | 0.800 | 0.400 | 0.400 |
| autosizer | 0.500 | 1.000 | 0.400 | 0.000 | 1.000 | 0.200 | 0.200 | 0.600 | 0.000 | 0.400 | 0.600 | 0.400 |
