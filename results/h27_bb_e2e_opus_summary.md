# H27_BB_E2E (claude-opus-5-5)

Experiment `H27_BB_E2E`, backbone `claude-opus-5-5`, 59 tasks (35 robust), seeds [0].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 59/59 | 0.729 [0.574, 0.875] | 0.864 | 0.714 | 0.0463 | 0.4777 | 206.5 | 5.1 | 56.2 | 418 |
| direct | 59/59 | 0.729 [0.569, 0.867] | 0.881 | 0.714 | 0.0446 | 0.9495 | 85.9 | 5.3 | 69.8 | 716 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| direct | 59 | 5/49/5 | 1 | 1 | baselines (1) | 1 | 0.000 [-0.102, 0.109] | 5/5/49 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| direct | 35 | 2/31/2 | 1 | 1 | baselines (1) | 1 | 0.000 [-0.086, 0.081] | 2/2/31 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.500 | 1.000 | 1.000 | 1.000 | 0.600 | 0.200 | 0.200 | 0.600 | 0.600 | 1.000 | 1.000 | 1.000 |
| direct | 0.500 | 1.000 | 1.000 | 1.000 | 0.600 | 0.400 | 0.000 | 0.800 | 1.000 | 1.000 | 1.000 | 0.400 |
