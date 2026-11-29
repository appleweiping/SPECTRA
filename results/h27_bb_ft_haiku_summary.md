# H27_BB_FT (claude-haiku-5-5)

Experiment `H27_BB_FT`, backbone `claude-haiku-5-5`, 59 tasks (35 robust), seeds [0].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 59/59 | 0.525 [0.360, 0.707] | 0.864 | 0.429 | 0.0606 | 0.3443 | 228.3 | 5.8 | 69.4 | 436 |
| anaflow | 59/59 | 0.542 [0.403, 0.676] | 0.881 | 0.429 | 0.0400 | 0.2985 | 202.4 | 3.6 | 26.0 | 370 |
| autosizer | 59/59 | 0.407 [0.254, 0.579] | 0.814 | 0.286 | 0.1048 | 0.3955 | 236.5 | 3.5 | 23.8 | 421 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| anaflow | 59 | 8/42/9 | 1 | 1 | baselines (2) | 1 | -0.017 [-0.119, 0.119] | 8/9/42 |
| autosizer | 59 | 10/46/3 | 0.0923 | 0.0923 | baselines (2) | 0.185 | 0.119 [-0.000, 0.258] | 10/3/46 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| anaflow | 35 | 7/21/7 | 1 | 1 | baselines (2) | 1 | 0.000 [-0.151, 0.162] | 7/7/21 |
| autosizer | 35 | 7/26/2 | 0.18 | 0.18 | baselines (2) | 0.359 | 0.143 [-0.029, 0.324] | 7/2/26 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.500 | 1.000 | 0.400 | 0.200 | 0.800 | 0.000 | 0.400 | 1.000 | 0.000 | 0.800 | 0.400 | 0.800 |
| anaflow | 0.500 | 0.800 | 0.600 | 0.600 | 0.800 | 0.200 | 0.200 | 0.800 | 0.200 | 0.800 | 0.600 | 0.400 |
| autosizer | 0.500 | 0.800 | 0.000 | 0.200 | 1.000 | 0.000 | 0.200 | 0.600 | 0.200 | 0.400 | 0.400 | 0.600 |
