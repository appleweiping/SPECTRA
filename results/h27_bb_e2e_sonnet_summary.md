# H27_E2E (claude-sonnet-5-5)

Experiment `H27_E2E`, backbone `claude-sonnet-5-5`, 59 tasks (35 robust), seeds [0].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 59/59 | 0.322 [0.208, 0.475] | 0.610 | 0.314 | 0.2617 | 0.8813 | 337.6 | 8.1 | 67.2 | 478 |
| direct | 59/59 | 0.441 [0.286, 0.597] | 0.712 | 0.486 | 0.2216 | 0.3876 | 115.0 | 8.4 | 59.9 | 408 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| direct | 59 | 5/42/12 | 0.143 | 0.143 | baselines (1) | 0.143 | -0.119 [-0.269, 0.053] | 5/12/42 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| direct | 35 | 3/23/9 | 0.146 | 0.146 | baselines (1) | 0.146 | -0.171 [-0.359, 0.069] | 3/9/23 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.250 | 0.800 | 0.200 | 0.800 | 0.000 | 0.000 | 0.400 | 0.200 | 0.400 | 0.200 | 0.000 | 0.600 |
| direct | 0.250 | 0.600 | 0.400 | 1.000 | 0.400 | 0.000 | 0.200 | 0.200 | 0.600 | 1.000 | 0.400 | 0.200 |
