# H27_BB_FT (claude-opus-5-5)

Experiment `H27_BB_FT`, backbone `claude-opus-5-5`, 59 tasks (35 robust), seeds [0].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 59/59 | 0.644 [0.508, 0.778] | 0.915 | 0.543 | 0.0476 | 0.1978 | 185.2 | 4.2 | 26.8 | 362 |
| anaflow | 59/59 | 0.627 [0.500, 0.760] | 0.949 | 0.457 | 0.0355 | 0.2893 | 172.9 | 3.0 | 16.3 | 420 |
| autosizer | 59/59 | 0.593 [0.444, 0.739] | 0.881 | 0.486 | 0.0830 | 0.2615 | 209.7 | 2.9 | 15.2 | 484 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| anaflow | 59 | 8/44/7 | 1 | 1 | baselines (2) | 1 | 0.017 [-0.115, 0.147] | 8/7/44 |
| autosizer | 59 | 11/40/8 | 0.648 | 0.648 | baselines (2) | 1 | 0.051 [-0.119, 0.214] | 11/8/40 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| anaflow | 35 | 6/26/3 | 0.508 | 0.508 | baselines (2) | 1 | 0.086 [-0.061, 0.216] | 6/3/26 |
| autosizer | 35 | 8/21/6 | 0.791 | 0.791 | baselines (2) | 1 | 0.057 [-0.194, 0.279] | 8/6/21 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.500 | 1.000 | 0.800 | 0.400 | 1.000 | 0.600 | 0.200 | 1.000 | 0.400 | 0.800 | 0.400 | 0.600 |
| anaflow | 0.500 | 1.000 | 0.800 | 0.600 | 1.000 | 0.200 | 0.600 | 0.800 | 0.400 | 0.600 | 0.600 | 0.400 |
| autosizer | 0.500 | 1.000 | 0.600 | 0.400 | 1.000 | 0.200 | 0.600 | 0.400 | 0.200 | 0.600 | 1.000 | 0.600 |
