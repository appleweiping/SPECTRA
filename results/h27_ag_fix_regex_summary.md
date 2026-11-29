# AG_FIX (claude-sonnet-5-5)

Experiment `AG_FIX`, backbone `claude-sonnet-5-5`, 31 tasks (15 robust), seeds [0, 1, 2].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 93/93 | 0.333 [0.198, 0.473] | 0.699 | 0.156 | 0.0427 | 1.7116 | 243.9 | 7.9 | 87.4 | 603 |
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
| analogcoder | 93 | 11/13/7 | 0.481 | 0.778 | baselines (9) | 0.778 | 0.032 [-0.115, 0.183] | 16/13/64 |
| ado_llm | 92 | 4/12/15 | 0.0192 | 0.00764 | baselines (9) | 0.0458 | -0.215 [-0.365, -0.062] | 7/27/58 |
| anaflow | 93 | 6/12/13 | 0.167 | 0.0401 | baselines (9) | 0.16 | -0.161 [-0.344, 0.031] | 12/27/54 |
| artisan | 92 | 3/15/13 | 0.0213 | 0.00925 | baselines (9) | 0.0462 | -0.151 [-0.258, -0.035] | 4/18/70 |
| autosizer | 93 | 0/14/17 | 1.53e-05 | 1.53e-05 | baselines (9) | 0.000137 | -0.312 [-0.409, -0.219] | 0/29/64 |
| atlas | 93 | 17/14/0 | 1.53e-05 | 1.53e-05 | baselines (9) | 0.000137 | 0.269 [0.167, 0.375] | 27/2/64 |
| glova | 93 | 5/14/12 | 0.143 | 0.101 | baselines (9) | 0.252 | -0.108 [-0.219, 0.021] | 10/20/63 |
| classical_tpe | 93 | 7/20/4 | 0.549 | 0.084 | baselines (9) | 0.252 | 0.097 [-0.021, 0.237] | 17/8/68 |
| classical_cmaes | 93 | 13/16/2 | 0.00739 | 0.00409 | baselines (9) | 0.0286 | 0.161 [0.054, 0.271] | 18/3/72 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| analogcoder | 45 | 4/8/3 | 1 | 1 | baselines (9) | 1 | 0.000 [-0.178, 0.178] | 6/6/33 |
| ado_llm | 45 | 3/5/7 | 0.344 | 0.283 | baselines (9) | 1 | -0.133 [-0.311, 0.067] | 5/11/29 |
| anaflow | 45 | 3/8/4 | 1 | 0.766 | baselines (9) | 1 | -0.044 [-0.200, 0.089] | 6/8/31 |
| artisan | 45 | 2/9/4 | 0.688 | 0.688 | baselines (9) | 1 | -0.044 [-0.156, 0.067] | 3/5/37 |
| autosizer | 45 | 0/9/6 | 0.0312 | 0.0312 | baselines (9) | 0.281 | -0.222 [-0.378, -0.089] | 0/10/35 |
| atlas | 45 | 5/10/0 | 0.0625 | 0.0625 | baselines (9) | 0.5 | 0.111 [0.044, 0.200] | 7/2/36 |
| glova | 45 | 3/8/4 | 1 | 1 | baselines (9) | 1 | -0.022 [-0.133, 0.089] | 4/5/36 |
| classical_tpe | 45 | 2/12/1 | 1 | 0.75 | baselines (9) | 1 | 0.044 [-0.044, 0.156] | 4/2/39 |
| classical_cmaes | 45 | 5/9/1 | 0.219 | 0.188 | baselines (9) | 1 | 0.111 [0.000, 0.222] | 7/2/36 |

Per-family closure.

| Method | analoggym_amp |
|---|---:|
| spectra | 0.333 |
| analogcoder | 0.301 |
| ado_llm | 0.554 |
| anaflow | 0.495 |
| artisan | 0.489 |
| autosizer | 0.645 |
| atlas | 0.065 |
| glova | 0.441 |
| classical_tpe | 0.237 |
| classical_cmaes | 0.172 |
