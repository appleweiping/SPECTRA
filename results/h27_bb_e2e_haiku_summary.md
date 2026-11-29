# H27_BB_E2E (claude-haiku-5-5)

Experiment `H27_BB_E2E`, backbone `claude-haiku-5-5`, 59 tasks (35 robust), seeds [0].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 59/59 | 0.271 [0.147, 0.434] | 0.475 | 0.286 | 0.4064 | 1.9457 | 158.8 | 9.7 | 172.8 | 625 |
| direct | 59/59 | 0.339 [0.218, 0.500] | 0.593 | 0.371 | 0.3479 | 1.3326 | 92.8 | 9.4 | 198.5 | 791 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| direct | 59 | 4/47/8 | 0.388 | 0.388 | baselines (1) | 0.388 | -0.068 [-0.194, 0.043] | 4/8/47 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| direct | 35 | 2/28/5 | 0.453 | 0.453 | baselines (1) | 0.453 | -0.086 [-0.229, 0.065] | 2/5/28 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.000 | 1.000 | 0.000 | 0.600 | 0.000 | 0.000 | 0.000 | 0.600 | 0.200 | 0.600 | 0.000 | 0.200 |
| direct | 0.500 | 0.800 | 0.000 | 0.400 | 0.000 | 0.000 | 0.000 | 1.000 | 0.400 | 0.400 | 0.200 | 0.400 |
