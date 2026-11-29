# AG_FIX (claude-sonnet-5-5)

Experiment `AG_FIX`, backbone `claude-sonnet-5-5`, 31 tasks (15 robust), seeds [0, 1, 2].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 93/93 | 0.484 [0.312, 0.655] | 0.828 | 0.289 | 0.0295 | 1.5882 | 207.3 | 4.2 | 49.1 | 908 |
| analogcoder | 93/93 | 0.301 [0.167, 0.441] | 0.538 | 0.156 | 0.6620 | 2.4639 | 21.1 | 10.1 | 136.3 | 215 |
| ado_llm | 92/93 | 0.554 [0.438, 0.656] | 0.891 | 0.289 | 0.0418 | 1.3473 | 183.9 | 4.9 | 69.3 | 567 |
| anaflow | 93/93 | 0.495 [0.376, 0.604] | 0.839 | 0.200 | 0.2697 | 1.6352 | 201.9 | 4.3 | 59.3 | 669 |
| artisan | 92/93 | 0.489 [0.366, 0.602] | 0.870 | 0.200 | 0.0127 | 0.7017 | 212.5 | 1.5 | 17.7 | 582 |
| autosizer | 93/93 | 0.645 [0.533, 0.760] | 0.946 | 0.378 | 0.0817 | 1.0375 | 172.7 | 2.4 | 33.0 | 486 |
| atlas | 93/93 | 0.065 [0.000, 0.144] | 0.333 | 0.044 | 0.1706 | 1.7404 | 289.7 | 0.0 | 0.0 | 793 |
| glova | 93/93 | 0.441 [0.322, 0.562] | 0.796 | 0.178 | 0.1033 | 1.1952 | 218.0 | 1.0 | 10.3 | 632 |
| classical_tpe | 93/93 | 0.237 [0.138, 0.344] | 0.559 | 0.111 | 0.4169 | 1.4869 | 259.4 | 0.0 | 0.0 | 601 |
| classical_cmaes | 93/93 | 0.172 [0.086, 0.260] | 0.484 | 0.044 | 0.1441 | 1.3998 | 279.3 | 0.0 | 0.0 | 751 |

**INCOMPLETE rows (cells < expected): ado_llm, artisan.**

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| analogcoder | 93 | 12/17/2 | 0.0129 | 0.015 | baselines (9) | 0.0901 | 0.183 [0.054, 0.311] | 22/5/66 |
| ado_llm | 92 | 4/17/10 | 0.18 | 0.364 | baselines (9) | 1 | -0.075 [-0.229, 0.075] | 10/17/65 |
| anaflow | 93 | 8/15/8 | 1 | 0.9 | baselines (9) | 1 | -0.011 [-0.194, 0.156] | 15/16/62 |
| artisan | 92 | 5/22/4 | 1 | 1 | baselines (9) | 1 | 0.005 [-0.100, 0.113] | 10/10/72 |
| autosizer | 93 | 3/17/11 | 0.0574 | 0.0165 | baselines (9) | 0.0901 | -0.161 [-0.292, -0.043] | 4/19/70 |
| atlas | 93 | 19/12/0 | 3.81e-06 | 3.81e-06 | baselines (9) | 3.43e-05 | 0.419 [0.280, 0.559] | 39/0/54 |
| glova | 93 | 9/16/6 | 0.607 | 0.649 | baselines (9) | 1 | 0.043 [-0.104, 0.184] | 17/13/63 |
| classical_tpe | 93 | 15/12/4 | 0.0192 | 0.00519 | baselines (9) | 0.0363 | 0.247 [0.089, 0.406] | 29/6/58 |
| classical_cmaes | 93 | 16/13/2 | 0.00131 | 0.000221 | baselines (9) | 0.00177 | 0.312 [0.161, 0.460] | 31/2/60 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| analogcoder | 45 | 5/9/1 | 0.219 | 0.281 | baselines (9) | 1 | 0.133 [-0.044, 0.311] | 8/2/35 |
| ado_llm | 45 | 3/7/5 | 0.727 | 1 | baselines (9) | 1 | 0.000 [-0.200, 0.200] | 7/7/31 |
| anaflow | 45 | 5/8/2 | 0.453 | 0.469 | baselines (9) | 1 | 0.089 [-0.089, 0.244] | 9/5/31 |
| artisan | 45 | 3/12/0 | 0.25 | 0.25 | baselines (9) | 1 | 0.089 [0.000, 0.200] | 5/1/39 |
| autosizer | 45 | 3/7/5 | 0.727 | 0.344 | baselines (9) | 1 | -0.089 [-0.244, 0.067] | 3/7/35 |
| atlas | 45 | 6/9/0 | 0.0312 | 0.0312 | baselines (9) | 0.281 | 0.244 [0.067, 0.444] | 11/0/34 |
| glova | 45 | 4/10/1 | 0.375 | 0.312 | baselines (9) | 1 | 0.111 [-0.022, 0.267] | 8/3/34 |
| classical_tpe | 45 | 6/8/1 | 0.125 | 0.0938 | baselines (9) | 0.656 | 0.178 [0.022, 0.356] | 9/1/35 |
| classical_cmaes | 45 | 6/8/1 | 0.125 | 0.0625 | baselines (9) | 0.5 | 0.244 [0.067, 0.444] | 12/1/32 |

Per-family closure.

| Method | analoggym_amp |
|---|---:|
| spectra | 0.484 |
| analogcoder | 0.301 |
| ado_llm | 0.554 |
| anaflow | 0.495 |
| artisan | 0.489 |
| autosizer | 0.645 |
| atlas | 0.065 |
| glova | 0.441 |
| classical_tpe | 0.237 |
| classical_cmaes | 0.172 |
