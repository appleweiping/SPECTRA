# H27_FIXABL_P (claude-sonnet-5-5)

Experiment `H27_FIXABL_P`, backbone `claude-sonnet-5-5`, 35 tasks (35 robust), seeds [0, 1, 2].

| Method | Cells | Closure [95% CI] | TT | PVT | Mean TT viol. | Mean PVT viol. | Sims | Calls | kTok | Wall s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 105/105 | 0.514 [0.350, 0.701] | 1.000 | 0.514 | 0.0000 | 0.3039 | 227.3 | 3.9 | 22.0 | 310 |
| spectra_pvt_fixed3 | 105/105 | 0.257 [0.143, 0.419] | 0.981 | 0.257 | 0.0136 | 0.5204 | 263.9 | 5.7 | 29.1 | 441 |
| spectra_pvt_classic5 | 105/105 | 0.410 [0.239, 0.613] | 0.886 | 0.410 | 0.0718 | 0.3828 | 247.9 | 3.2 | 18.6 | 441 |
| spectra_pvt_ttgate | 105/105 | 0.238 [0.114, 0.427] | 1.000 | 0.238 | 0.0000 | 0.8179 | 264.9 | 5.0 | 25.9 | 387 |
| spectra_pvt_fullgrid | 105/105 | 0.124 [0.038, 0.232] | 0.467 | 0.124 | 0.3862 | 0.9066 | 256.7 | 1.1 | 7.6 | 212 |

Paired tests against `spectra`, closure on all tasks: per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_pvt_fixed3 | 105 | 15/18/2 | 0.00235 | 0.000443 | ablations (4) | 0.000885 | 0.257 [0.135, 0.388] | 32/5/68 |
| spectra_pvt_classic5 | 105 | 8/25/2 | 0.109 | 0.0312 | ablations (4) | 0.0312 | 0.105 [0.036, 0.179] | 14/3/88 |
| spectra_pvt_ttgate | 105 | 16/18/1 | 0.000275 | 0.000137 | ablations (4) | 0.000412 | 0.276 [0.126, 0.434] | 31/2/72 |
| spectra_pvt_fullgrid | 105 | 18/16/1 | 7.63e-05 | 1.91e-05 | ablations (4) | 7.63e-05 | 0.390 [0.248, 0.552] | 43/2/60 |

Paired tests against `spectra`, PVT success on robust tasks (secondary): per-task rate over seeds, two-sided Wilcoxon signed-rank (zero differences dropped, exact null), Holm within the listed family; CI resamples templates.

| Method | Cells | Task W/T/L | Sign p | Wilcoxon p | Holm family (m) | Holm p | Mean task diff [95% CI] | Cell W/L/T |
|---|---:|---|---:|---:|---|---:|---|---|
| spectra_pvt_fixed3 | 105 | 15/18/2 | 0.00235 | 0.000443 | ablations (4) | 0.000885 | 0.257 [0.135, 0.388] | 32/5/68 |
| spectra_pvt_classic5 | 105 | 8/25/2 | 0.109 | 0.0312 | ablations (4) | 0.0312 | 0.105 [0.036, 0.179] | 14/3/88 |
| spectra_pvt_ttgate | 105 | 16/18/1 | 0.000275 | 0.000137 | ablations (4) | 0.000412 | 0.276 [0.126, 0.434] | 31/2/72 |
| spectra_pvt_fullgrid | 105 | 18/16/1 | 7.63e-05 | 1.91e-05 | ablations (4) | 7.63e-05 | 0.390 [0.248, 0.552] | 43/2/60 |

Per-family closure.

| Method | amp | cmirror | comparator | filter | latch | ldo | opamp | opamp_app | ref | schmitt | tia | vco |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| spectra | 0.000 | 1.000 | 0.556 | 0.889 | 1.000 | 0.222 | 0.333 | 1.000 | 0.333 | 0.111 | 0.111 | 0.444 |
| spectra_pvt_fixed3 | 0.000 | 1.000 | 0.222 | 0.444 | 0.222 | 0.000 | 0.000 | 0.889 | 0.000 | 0.000 | 0.111 | 0.111 |
| spectra_pvt_classic5 | 0.000 | 1.000 | 0.444 | 0.556 | 1.000 | 0.000 | 0.222 | 0.889 | 0.111 | 0.000 | 0.111 | 0.444 |
| spectra_pvt_ttgate | 0.000 | 0.889 | 0.000 | 0.889 | 0.000 | 0.000 | 0.000 | 0.778 | 0.000 | 0.000 | 0.000 | 0.222 |
| spectra_pvt_fullgrid | 0.000 | 0.778 | 0.111 | 0.000 | 0.333 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.222 |
