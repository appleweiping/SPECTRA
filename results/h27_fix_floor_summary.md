# H27_FIX (claude-sonnet-5-5)

Experiment `H27_FIX`, backbone `claude-sonnet-5-5`, 59 tasks (35 robust), seeds [0, 1, 2].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 177/177 | 0.610 [0.486, 0.754] | 0.898 | 0.514 | 0.0343 | 0.3039 | 197.1 | 3.8 | 21.5 | 276 |
| classical_random | 177/177 | 0.073 [0.028, 0.136] | 0.446 | 0.076 | 0.3131 | 0.6451 | 285.0 | 0.0 | 0.0 | 282 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| classical_random | 177 | 41/18/0 | 9.09e-13 | 9.09e-13 | baselines (1) | 9.09e-13 | 0.537 [0.417, 0.673] | 96/1/80 |

Paired tests against `spectra`, PVT success on robust tasks (co-primary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| classical_random | 105 | 20/15/0 | 1.91e-06 | 1.91e-06 | baselines (1) | 1.91e-06 | 0.438 [0.293, 0.609] | 46/0/59 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.500 | 1.000 | 0.733 | 0.600 | 1.000 | 0.333 | 0.400 | 1.000 | 0.333 | 0.467 | 0.267 | 0.667 |
| classical_random | 0.250 | 0.000 | 0.067 | 0.200 | 0.133 | 0.067 | 0.067 | 0.000 | 0.133 | 0.000 | 0.000 | 0.000 |
